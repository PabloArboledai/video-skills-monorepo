#!/usr/bin/env python3
"""pipeline-monitor.py — monitoreo tiempo real del pipeline en HP One.

Seerr -> Radarr/Sonarr -> descarga (qBittorrent) -> importar -> puente
HP One->Lenovo -> CiverPlay. Solo lectura: no busca, no descarga, no
configura indexers ni toca configuraciones manuales.

Tiempos por paso/película: marcas reales de cada fuente (Seerr
createdAt, Radarr/Sonarr added + history grabbed/imported, primera vez
observado en cola/manifiesto del puente, Seerr media.status=available).
ETA medido, nunca inventado:
  ETA descarga = bytes restantes / velocidad medida por muestras
                 propias (delta descargado / delta t), con la ETA del
                 cliente mostrada aparte y etiquetada por fuente.
  ETA total    = ETA descarga + medianas históricas reales de
                 importar+puente+CiverPlay. Si falta histórico de un
                 paso, ETA total = null y se dice qué falta.

Sin depender de la VM: corre en HP One, cron watchdog */2 + @reboot.
Estado persistente en ~/civerplay-pipeline-monitor/ (nada en /tmp).
Credenciales solo por ruta (config.xml / settings.json), nunca impresas.

Uso:
  pipeline-monitor.py servir [--puerto 18794] [--intervalo 20]
  pipeline-monitor.py una-vez          # un sondeo, imprime JSON
  pipeline-monitor.py --selftest       # pruebas ETA/medianas/etapas
API: /salud  /api/pipeline  /api/pipeline/historico  /api/docs  / (dashboard)
"""
import argparse, json, os, re, statistics, sys, threading, time
import urllib.request, urllib.error
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HOME = os.path.expanduser("~")
BASE = os.environ.get("PIPELINE_MONITOR_BASE",
                      os.path.join(HOME, "civerplay-pipeline-monitor"))
ESTADO = os.path.join(BASE, "estado.json")
EVENTOS = os.path.join(BASE, "eventos.jsonl")
ULTIMO = os.path.join(BASE, "ultimo.json")
PASOS = ["solicitado", "en_arr", "descargando", "descargado",
         "importado", "puente", "en_civerplay"]
ETIQUETA = {"solicitado": "Solicitado (Seerr)", "en_arr": "En Radarr/Sonarr",
            "descargando": "Descargando", "descargado": "Descargado",
            "importado": "Importado", "puente": "Puente a Lenovo",
            "en_civerplay": "En CiverPlay"}


def ahora():
    return datetime.now(timezone.utc).timestamp()


def iso(ts):
    if not ts:
        return None
    return datetime.fromtimestamp(ts, timezone.utc).isoformat(timespec="seconds")


def parse_iso(s):
    if not s:
        return None
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()
    except Exception:
        return None


# ---------- ETA medido (funciones puras, probadas en --selftest) ----------
def velocidad_medida(muestras):
    """muestras: [(ts, bytes_descargados)] -> B/s o None si no alcanza."""
    if len(muestras) < 2:
        return None
    t0, b0 = muestras[0]
    t1, b1 = muestras[-1]
    if t1 - t0 < 10 or b1 <= b0:
        return None
    return (b1 - b0) / (t1 - t0)


def eta_descarga(sizeleft, muestras):
    v = velocidad_medida(muestras)
    if v is None or sizeleft is None:
        return None, v
    return sizeleft / v, v


def medianas_pasos(titulos):
    """Mediana real (s) por tramo. Excluye tramos contaminados: si el fin
    es '1a vez observado' y el inicio ya existía antes de monitorear ese
    título, la duración sería la edad del título, no del paso."""
    tramos = {}
    for t in titulos.values():
        marcas = t.get("marcas") or {}
        fuentes = t.get("fuente_marca") or {}
        visto = t.get("visto_desde") or 0
        for a, b in zip(PASOS, PASOS[1:]):
            if not (marcas.get(a) and marcas.get(b) and marcas[b] >= marcas[a]):
                continue
            fin_observado = "1a vez observado" in (fuentes.get(b) or "")
            inicio_observado = "1a vez observado" in (fuentes.get(a) or "")
            if fin_observado and not inicio_observado and marcas[a] <= visto + 30:
                continue
            if fin_observado and inicio_observado and marcas[a] <= visto + 30:
                continue
            tramos.setdefault(f"{a}->{b}", []).append(marcas[b] - marcas[a])
    return {k: {"mediana_s": round(statistics.median(v), 1), "n": len(v),
                "min_s": round(min(v), 1), "max_s": round(max(v), 1)}
            for k, v in tramos.items()}


def eta_total(eta_desc_s, paso_actual, medianas):
    """ETA total solo con histórico real; si falta un tramo, null + faltantes."""
    if eta_desc_s is None:
        return None, ["velocidad de descarga aún sin medir"]
    idx = PASOS.index(paso_actual)
    total, faltan = eta_desc_s, []
    for a, b in zip(PASOS[idx + 1:], PASOS[idx + 2:]):
        m = medianas.get(f"{a}->{b}")
        if m:
            total += m["mediana_s"]
        else:
            faltan.append(f"{a}->{b}")
    if faltan:
        return None, faltan
    return round(total, 1), []


# ---------- fuentes (solo lectura, claves por ruta) ----------
def clave_arr(app):
    for p in (f"{HOME}/civerplay-arr/config/{app}/config.xml",
              f"{HOME}/civerplay-arr/config/{app.capitalize()}/config.xml"):
        try:
            m = re.search(r"<ApiKey>([^<]+)</ApiKey>", open(p, errors="ignore").read())
            if m:
                return m.group(1).strip()
        except OSError:
            pass
    return None


def clave_seerr():
    for p in (f"{HOME}/jellyseerr/config/settings.json",
              f"{HOME}/civerplay-seerr/config/settings.json"):
        try:
            cfg = json.load(open(p))
            k = (cfg.get("main") or {}).get("apiKey")
            if k:
                return k
        except Exception:
            pass
    return None


def get_json(url, headers=None, timeout=8):
    t0 = time.time()
    req = urllib.request.Request(url, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            cuerpo = r.read()
            try:
                datos = json.loads(cuerpo or b"null")
            except Exception:
                datos = cuerpo[:200].decode("utf-8", "replace")
            return r.status, datos, round((time.time() - t0) * 1000)
    except urllib.error.HTTPError as e:
        return e.code, None, round((time.time() - t0) * 1000)
    except Exception as e:
        return 0, {"error": str(e)[:200]}, round((time.time() - t0) * 1000)


class Monitor:
    def __init__(self):
        self.lock = threading.Lock()
        self.estado = self._cargar()
        self.ultimo = {"generado": None, "fuentes": {}, "titulos": []}

    def _cargar(self):
        try:
            estado = json.load(open(ESTADO))
        except Exception:
            return {"titulos": {}, "muestras": {}}
        for t in estado.get("titulos", {}).values():
            # títulos de antes de visto_desde: sus tramos ya cerrados con
            # marca observada no entran a medianas (edad, no duración)
            t.setdefault("visto_desde", ahora())
        return estado

    def _guardar(self):
        os.makedirs(BASE, exist_ok=True)
        for ruta, datos in ((ESTADO, self.estado), (ULTIMO, self.ultimo)):
            tmp = ruta + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(datos, f, ensure_ascii=False, indent=1)
            os.replace(tmp, ruta)

    def _evento(self, clave, paso, ts, fuente):
        os.makedirs(BASE, exist_ok=True)
        with open(EVENTOS, "a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": iso(ts), "titulo": clave, "paso": paso,
                                "fuente": fuente}, ensure_ascii=False) + "\n")

    def _marcar(self, tit, paso, ts, fuente):
        """Primera marca gana; las fuentes con hora propia mandan."""
        if not ts:
            return
        prev = tit["marcas"].get(paso)
        if prev is None or ts < prev:
            tit["marcas"][paso] = ts
            tit["fuente_marca"][paso] = fuente
            if prev is None:
                self._evento(tit["clave"], paso, ts, fuente)

    def _titulo(self, clave, titulo, tipo):
        t = self.estado["titulos"].get(clave)
        if not t:
            t = {"clave": clave, "titulo": titulo, "tipo": tipo,
                 "marcas": {}, "fuente_marca": {}, "visto_desde": ahora()}
            self.estado["titulos"][clave] = t
        if titulo:
            t["titulo"] = titulo
        return t

    _qbit_cookie = None
    _qbit_ultimo_login = 0

    def _qbit_torrents(self):
        import http.cookiejar, urllib.parse
        def pedir():
            h = {"Cookie": self._qbit_cookie} if self._qbit_cookie else {}
            return get_json("http://127.0.0.1:8080/api/v2/torrents/info", h)
        c, torr, ms = pedir()
        if c == 403 and ahora() - self._qbit_ultimo_login > 300:
            self._qbit_ultimo_login = ahora()
            clave = None
            try:
                for linea in open(f"{HOME}/.config/plataformas-hp/credenciales.txt"):
                    if linea.startswith("contrasena="):
                        clave = linea.strip().split("=", 1)[1]
            except OSError:
                pass
            if clave:
                datos = urllib.parse.urlencode(
                    {"username": "Admin", "password": clave}).encode()
                req = urllib.request.Request(
                    "http://127.0.0.1:8080/api/v2/auth/login", data=datos,
                    headers={"Referer": "http://127.0.0.1:8080"})
                try:
                    with urllib.request.urlopen(req, timeout=8) as r:
                        cookie = r.headers.get("Set-Cookie", "")
                    self._qbit_cookie = cookie.split(";")[0] or None
                except Exception:
                    self._qbit_cookie = None
                if self._qbit_cookie:
                    c, torr, ms = pedir()
        return c, torr, ms

    def sondear(self):
        t_ini = ahora()
        fuentes = {}
        vistos_cola = {}

        # --- Seerr: solicitudes + estado en CiverPlay (media.status 5) ---
        k = clave_seerr()
        if k:
            c, b, ms = get_json("http://127.0.0.1:5055/api/v1/request"
                                "?take=100&skip=0&sort=added", {"X-Api-Key": k})
            fuentes["seerr"] = {"http": c, "ms": ms}
            if isinstance(b, dict):
                for r in b.get("results", []):
                    media = r.get("media") or {}
                    tipo = r.get("type") or "movie"
                    ext = media.get("tmdbId") if tipo == "movie" else media.get("tvdbId")
                    if not ext:
                        continue
                    clave = f"{tipo}:{ext}"
                    t = self._titulo(clave, None, tipo)
                    self._marcar(t, "solicitado", parse_iso(r.get("createdAt")),
                                 "seerr.createdAt")
                    t["seerr"] = {"request_id": r.get("id"), "status": r.get("status"),
                                  "media_status": media.get("status")}
                    if media.get("status") == 5:
                        self._marcar(t, "en_civerplay", t_ini,
                                     "seerr media.status=5 (1a vez observado)")
        else:
            fuentes["seerr"] = {"http": 0, "error": "sin clave por ruta"}

        # --- Radarr / Sonarr: biblioteca, cola, historial ---
        for app, port, tipo, lista_ep, id_campo in (
                ("radarr", 7878, "movie", "movie", "tmdbId"),
                ("sonarr", 8989, "tv", "series", "tvdbId")):
            kk = clave_arr(app)
            h = {"X-Api-Key": kk or ""}
            c, items, ms = get_json(f"http://127.0.0.1:{port}/api/v3/{lista_ep}", h)
            fuentes[app] = {"http": c, "ms": ms,
                            "total": len(items) if isinstance(items, list) else None}
            por_id = {}
            if isinstance(items, list):
                for it in items:
                    ext = it.get(id_campo)
                    if not ext:
                        continue
                    clave = f"{tipo}:{ext}"
                    t = self._titulo(clave, it.get("title"), tipo)
                    por_id[it.get("id")] = clave
                    self._marcar(t, "en_arr", parse_iso(it.get("added")),
                                 f"{app}.added")
                    t[app] = {"id": it.get("id"), "monitored": it.get("monitored"),
                              "has_file": it.get("hasFile"),
                              "path": it.get("path")}
                    eps = (it.get("statistics") or {}).get("episodeFileCount") or 0
                    if it.get("hasFile") or eps:
                        self._marcar(t, "importado", t_ini,
                                     f"{app}.hasFile (1a vez observado)")
            c, cola, ms = get_json(f"http://127.0.0.1:{port}/api/v3/queue"
                                   "?pageSize=100&includeMovie=true"
                                   "&includeSeries=true", h)
            fuentes[app + "_cola"] = {"http": c, "ms": ms,
                                      "total": (cola or {}).get("totalRecords")
                                      if isinstance(cola, dict) else None}
            if isinstance(cola, dict):
                for q in cola.get("records", []):
                    arr_id = q.get("movieId") or q.get("seriesId")
                    clave = por_id.get(arr_id)
                    if not clave:
                        continue
                    t = self.estado["titulos"][clave]
                    size, left = q.get("size") or 0, q.get("sizeleft")
                    vistos_cola[clave] = q
                    self._marcar(t, "descargando", t_ini,
                                 f"{app}.queue (1a vez observado)")
                    if (q.get("trackedDownloadState") in ("imported", "importPending")
                            or (left == 0 and size)):
                        self._marcar(t, "descargado", t_ini,
                                     f"{app}.queue estado={q.get('trackedDownloadState')}")
                    muestras = self.estado["muestras"].setdefault(clave, [])
                    if size and left is not None:
                        muestras.append([t_ini, size - left])
                        del muestras[:-40]
                    t["cola"] = {"status": q.get("status"),
                                 "estado": q.get("trackedDownloadState"),
                                 "size": size, "sizeleft": left,
                                 "eta_cliente": q.get("estimatedCompletionTime"),
                                 "download_id": (q.get("downloadId") or "").lower(),
                                 "error": q.get("errorMessage")}
            c, hist, ms = get_json(f"http://127.0.0.1:{port}/api/v3/history"
                                   "?pageSize=100&sortDirection=descending", h)
            fuentes[app + "_historial"] = {"http": c, "ms": ms}
            if isinstance(hist, dict):
                for ev in hist.get("records", []):
                    arr_id = ev.get("movieId") or ev.get("seriesId")
                    clave = por_id.get(arr_id)
                    if not clave:
                        continue
                    t = self.estado["titulos"][clave]
                    ts = parse_iso(ev.get("date"))
                    tipo_ev = ev.get("eventType") or ""
                    if tipo_ev == "grabbed":
                        self._marcar(t, "descargando", ts, f"{app}.history grabbed")
                    elif tipo_ev in ("downloadFolderImported", "episodeFileImported",
                                     "movieFileImported"):
                        self._marcar(t, "descargado", ts,
                                     f"{app}.history {tipo_ev} (cota superior)")
                        self._marcar(t, "importado", ts, f"{app}.history {tipo_ev}")

        # --- qBittorrent: velocidad/ETA del cliente (etiquetada) ---
        c, torr, ms = self._qbit_torrents()
        fuentes["qbittorrent"] = {"http": c, "ms": ms,
                                  "total": len(torr) if isinstance(torr, list) else None}
        por_hash = {x.get("hash", "").lower(): x for x in torr} \
            if isinstance(torr, list) else {}

        # --- Puente HP->Lenovo: manifiesto (archivo ya en Lenovo) ---
        manifiesto = {}
        try:
            manifiesto = json.load(open(f"{HOME}/civerplay-puente/manifiesto.json"))
        except Exception:
            pass
        fuentes["puente"] = {"archivos_en_manifiesto": len(manifiesto)}
        try:
            with open(f"{HOME}/civerplay-puente/puente.log", errors="ignore") as f:
                fuentes["puente"]["ultima_linea"] = f.readlines()[-1].strip()[:200]
        except Exception:
            pass
        for clave, t in self.estado["titulos"].items():
            path = (t.get("radarr") or t.get("sonarr") or {}).get("path") or ""
            nombre = os.path.basename(path.rstrip("/"))
            if nombre and any(nombre in k_man for k_man in manifiesto):
                self._marcar(t, "puente", t_ini,
                             "manifiesto puente (1a vez observado)")

        # --- CiverPlay (Lenovo) alcanzable ---
        c, b, ms = get_json("http://192.168.1.86:8096/System/Info/Public", timeout=5)
        fuentes["civerplay_lenovo"] = {"http": c, "ms": ms,
                                       "version": (b or {}).get("Version")
                                       if isinstance(b, dict) else None}
        c, b, ms = get_json("http://127.0.0.1:18798/robots.txt", timeout=3)
        fuentes["fuentes"] = {"http": c, "ms": ms}

        # --- armar salida por título ---
        medianas = medianas_pasos(self.estado["titulos"])
        salida = []
        for clave, t in sorted(self.estado["titulos"].items()):
            marcas = t["marcas"]
            paso_actual = next((p for p in reversed(PASOS) if marcas.get(p)),
                               "solicitado")
            en_cola = clave in vistos_cola
            if en_cola and paso_actual in ("importado", "puente", "en_civerplay"):
                paso_actual = "descargando"  # re-descarga/mejora en curso
            tiempos = {}
            for a, b in zip(PASOS, PASOS[1:]):
                if marcas.get(a) and marcas.get(b) and marcas[b] >= marcas[a]:
                    tiempos[f"{a}->{b}"] = round(marcas[b] - marcas[a], 1)
            item = {"clave": clave, "titulo": t.get("titulo"), "tipo": t["tipo"],
                    "paso_actual": paso_actual,
                    "paso_etiqueta": ETIQUETA[paso_actual],
                    "en_cola": en_cola,
                    "marcas": {p: iso(marcas.get(p)) for p in PASOS},
                    "fuente_marca": t.get("fuente_marca", {}),
                    "tiempos_paso_s": tiempos,
                    "total_s": round(marcas["en_civerplay"] - marcas["solicitado"], 1)
                    if marcas.get("en_civerplay") and marcas.get("solicitado") else None,
                    "seerr": t.get("seerr")}
            if en_cola and t.get("cola"):
                cola = t["cola"]
                muestras = [tuple(m) for m in self.estado["muestras"].get(clave, [])]
                eta_s, vel = eta_descarga(cola.get("sizeleft"), muestras)
                tot, faltan = eta_total(eta_s, "descargando", medianas)
                cli = por_hash.get(cola.get("download_id") or "", {})
                item["descarga"] = {
                    "size": cola.get("size"), "sizeleft": cola.get("sizeleft"),
                    "progreso": round(1 - cola["sizeleft"] / cola["size"], 4)
                    if cola.get("size") and cola.get("sizeleft") is not None else None,
                    "velocidad_medida_Bps": round(vel) if vel else None,
                    "muestras": len(muestras),
                    "eta_descarga_s": round(eta_s, 1) if eta_s else None,
                    "eta_descarga_base": "bytes restantes / velocidad medida "
                                         "por muestras propias" if eta_s else
                                         "sin velocidad medida aún (muestras<2 o <10 s)",
                    "eta_total_s": tot, "eta_total_faltan": faltan,
                    "eta_cliente_arr": cola.get("eta_cliente"),
                    "cliente": {"estado": cli.get("state"),
                                "dlspeed_Bps": cli.get("dlspeed"),
                                "eta_s": cli.get("eta") if cli.get("eta", 8640000) < 8640000 else None},
                    "error": cola.get("error")}
            salida.append(item)
        salida.sort(key=lambda x: (not x["en_cola"], x["paso_actual"],
                                   x["titulo"] or ""))
        with self.lock:
            self.ultimo = {"generado": iso(t_ini),
                           "sondeo_s": round(ahora() - t_ini, 2),
                           "fuentes": fuentes, "medianas_pasos": medianas,
                           "titulos": salida,
                           "resumen": {
                               "titulos": len(salida),
                               "en_cola": sum(1 for x in salida if x["en_cola"]),
                               "en_civerplay": sum(1 for x in salida
                                                   if x["marcas"]["en_civerplay"])}}
            self._guardar()
        return self.ultimo


DASHBOARD = """<!doctype html><html lang=es><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1">
<title>Pipeline Seerr → CiverPlay</title><style>
body{font-family:system-ui,sans-serif;margin:16px;background:#111;color:#eee}
.wrap{overflow-x:auto}table{border-collapse:collapse;width:100%;min-width:760px;font-size:14px}
td,th{border-bottom:1px solid #333;padding:6px;text-align:left;vertical-align:top}
.bar{background:#333;height:10px;border-radius:5px;min-width:90px}
.bar i{display:block;height:10px;background:#4caf50;border-radius:5px}
small{color:#aaa}.ok{color:#4caf50}.mal{color:#f44336}.esp{color:#ffb300}
</style></head><body><h2>Pipeline Seerr → Radarr/Sonarr → descarga → puente → CiverPlay</h2>
<p id=meta>Cargando…</p><div id=fuentes></div>
<div class=wrap><table><thead><tr><th>Título</th><th>Paso</th><th>Progreso</th><th>Velocidad medida</th>
<th>ETA descarga</th><th>ETA total</th><th>Tiempos por paso (s)</th></tr></thead>
<tbody id=filas></tbody></table></div>
<script>
const fmt=s=>s==null?'—':s<90?Math.round(s)+' s':s<5400?Math.round(s/60)+' min':(s/3600).toFixed(1)+' h';
const mbps=b=>b==null?'—':(b/1048576).toFixed(2)+' MB/s';
async function cargar(){
 const d=await (await fetch('/api/pipeline')).json();
 document.getElementById('meta').textContent='Generado '+d.generado+
  ' · sondeo '+d.sondeo_s+' s · títulos '+d.resumen.titulos+
  ' · en cola '+d.resumen.en_cola+' · en CiverPlay '+d.resumen.en_civerplay;
 document.getElementById('fuentes').innerHTML='<small>'+Object.entries(d.fuentes)
  .map(([k,v])=>k+': '+(v.http??v.archivos_en_manifiesto??'?')+
   (v.ms!=null?' ('+v.ms+' ms)':'')).join(' · ')+'</small>';
 document.getElementById('filas').innerHTML=d.titulos.map(t=>{
  const x=t.descarga||{};
  return '<tr><td>'+(t.titulo||t.clave)+'<br><small>'+t.clave+'</small></td>'+
  '<td>'+t.paso_etiqueta+(t.en_cola?' <span class=esp>● en cola</span>':'')+'</td>'+
  '<td>'+(x.progreso!=null?'<div class=bar><i style="width:'+(x.progreso*100)+'%"></i></div>'+
    Math.round(x.progreso*100)+'%':'—')+'</td>'+
  '<td>'+mbps(x.velocidad_medida_Bps)+'<br><small>'+(x.muestras||0)+' muestras</small></td>'+
  '<td>'+fmt(x.eta_descarga_s)+'<br><small>'+(x.eta_descarga_base||'')+'</small></td>'+
  '<td>'+fmt(x.eta_total_s)+(x.eta_total_faltan&&x.eta_total_faltan.length?
    '<br><small>sin histórico: '+x.eta_total_faltan.join(', ')+'</small>':'')+'</td>'+
  '<td><small>'+Object.entries(t.tiempos_paso_s).map(([k,v])=>k+' '+fmt(v)).join('<br>')+
  (t.total_s!=null?'<br><b>total '+fmt(t.total_s)+'</b>':'')+'</small></td></tr>'}).join('');
}
cargar();setInterval(cargar,10000);
</script></body></html>"""

MONITOR = Monitor()


class Servidor(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 64  # HP One bajo carga: backlog 5 rechazaba curl


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        data = body if isinstance(body, bytes) else body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/salud":
            self._send(200, json.dumps(
                {"ok": True, "generado": MONITOR.ultimo.get("generado"),
                 "resumen": MONITOR.ultimo.get("resumen")}))
        elif self.path == "/api/pipeline":
            with MONITOR.lock:
                self._send(200, json.dumps(MONITOR.ultimo, ensure_ascii=False))
        elif self.path == "/api/pipeline/historico":
            with MONITOR.lock:
                self._send(200, json.dumps(
                    {"medianas_pasos": MONITOR.ultimo.get("medianas_pasos"),
                     "nota": "medianas reales de tramos completados; "
                             "n = títulos que aportan"}, ensure_ascii=False))
        elif self.path == "/api/docs":
            self._send(200, json.dumps({"endpoints": ["/", "/salud", "/api/pipeline",
                                                      "/api/pipeline/historico"],
                                        "solo_lectura": True}))
        elif self.path == "/":
            self._send(200, DASHBOARD, "text/html; charset=utf-8")
        else:
            self._send(404, json.dumps({"error": "no encontrado"}))


def selftest():
    # velocidad medida: 100 MB en 20 s = 5 MB/s; quedan 50 MB -> 10 s
    muestras = [(0, 0), (20, 100_000_000)]
    eta, vel = eta_descarga(50_000_000, muestras)
    assert vel == 5_000_000 and eta == 10.0, (vel, eta)
    assert eta_descarga(100, [(0, 0)])[0] is None
    assert velocidad_medida([(0, 0), (5, 100)]) is None  # ventana <10 s
    titulos = {"a": {"marcas": {"solicitado": 0, "en_arr": 60,
                                "descargando": 120, "descargado": 720,
                                "importado": 780, "puente": 1080,
                                "en_civerplay": 1140}},
               "b": {"marcas": {"solicitado": 0, "en_arr": 120,
                                "descargando": 180, "descargado": 780,
                                "importado": 900, "puente": 1500,
                                "en_civerplay": 1620}}}
    med = medianas_pasos(titulos)
    assert med["descargando->descargado"]["mediana_s"] == 600, med
    tot, faltan = eta_total(300, "descargando", med)
    # 300 + mediana(importado->puente=450) + mediana(puente->en_civerplay=90)
    # + mediana(descargado->importado=90) = 930
    assert tot == 930 and not faltan, (tot, faltan)
    tot2, faltan2 = eta_total(300, "descargando", {})
    assert tot2 is None and len(faltan2) == 3, (tot2, faltan2)
    contaminado = {"c": {"visto_desde": 100000,
                         "marcas": {"importado": 1000, "puente": 100000},
                         "fuente_marca": {"importado": "radarr.history",
                                          "puente": "manifiesto (1a vez observado)"}}}
    assert "importado->puente" not in medianas_pasos(contaminado)
    print("selftest OK: ETA medido, medianas y ETA total sin inventar")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", nargs="?", default="servir",
                    choices=["servir", "una-vez"])
    ap.add_argument("--puerto", type=int, default=18794)
    ap.add_argument("--intervalo", type=int, default=20)
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        return selftest()
    if args.cmd == "una-vez":
        print(json.dumps(MONITOR.sondear(), ensure_ascii=False, indent=1))
        return
    def bucle():
        while True:
            try:
                MONITOR.sondear()
            except Exception as e:
                print("sondeo error:", e, flush=True)
            time.sleep(args.intervalo)
    threading.Thread(target=bucle, daemon=True).start()
    servidores = []
    for host in ("127.0.0.1", "192.168.1.134"):
        try:
            srv = Servidor((host, args.puerto), Handler)
            servidores.append(srv)
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            print(f"escuchando {host}:{args.puerto}", flush=True)
        except OSError as e:
            print(f"sin bind {host}:{args.puerto}: {e}", flush=True)
    if not servidores:
        return 1
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    sys.exit(main())
