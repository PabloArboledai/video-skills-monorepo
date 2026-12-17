#!/usr/bin/env python3
"""Filtro Seerr: descubrimiento SOLO con titulos disponibles en Fuentes.

Seerr (jellyseerr-hp.inea.mx) muestra por defecto todo TMDB
(/api/v1/discover/* = 20.001 titulos, casi ninguno en nuestras fuentes).
Este proxy se pone delante sin parchear Seerr (actualizaciones intactas):

  cloudflared jellyseerr-hp.inea.mx -> 127.0.0.1:5056 (este filtro)
                                     -> 127.0.0.1:5055 (Seerr, intacto)

- GET /api/v1/discover/* y /api/v1/search* se responden SOLO con la
  lista de disponibles (sources/seerr-disponibles.json), construida
  resolviendo en Seerr los titulos del inventario de Fuentes
  (coleccion feature_films de Internet Archive, dominio publico).
  opensource_movies/prelinger se excluyen: basura/cortos sin ficha TMDB.
  descubrir-espanol.json se excluye: subidas de terceros con licencia
  declarada falsa (Ant-Man, FNAF marcados dominio publico).
- Todo lo demas pasa tal cual (login, detalle, solicitudes, admin).
- Sin autenticacion valida se devuelve el 401 de Seerr, igual que antes.
- Sync al agregar fuente: fuentes-legitimas-caja.registrar_sync() lanza
  `seerr-filtro.py sync` al agregar/activar/desactivar/quitar/auto-sanar,
  y este proxy ademas vigila los mtime de sync-estado/fuentes/inventario
  y re-sincroniza solo si cambiaron. La lista se recarga por mtime sin
  reiniciar. Si la fuente archive.org se desactiva, la lista queda vacia.
- Audio espanol: marca de idioma-inventario.json; espanol primero en el
  orden, sin audio espanol = NO LISTO (regla de Ruben), nunca se oculta
  esa marca en /filtro-estado.
- Reversion: en /etc/cloudflared/config.yml volver jellyseerr-hp a
  http://127.0.0.1:5055 y reiniciar cloudflared; Seerr nunca se toca.

Uso:
  python3 tools/seerr-filtro.py sync       # construir lista disponibles
  python3 tools/seerr-filtro.py servir     # proxy en :5056
  python3 tools/seerr-filtro.py verificar  # comparar TMDB vs filtrado
Secretos: la apiKey de Seerr se lee de ~/jellyseerr/config/settings.json
(ruta, nunca se imprime ni se guarda en la lista).
"""
import http.client
import json
import os
import re
import subprocess
import sys
import threading
import time
import unicodedata
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FUENTES = os.path.join(RAIZ, "sources", "fuentes-legitimas.json")
INVENTARIO = os.path.join(RAIZ, "sources", "catalogo-inventario.json")
IDIOMA = os.path.join(RAIZ, "sources", "idioma-inventario.json")
SYNC_ESTADO = os.path.join(RAIZ, "sources", "sync-estado.json")
LISTA = os.environ.get("SEERR_FILTRO_LISTA",
                       os.path.join(RAIZ, "sources", "seerr-disponibles.json"))
SEERR = os.environ.get("SEERR_URL", "http://127.0.0.1:5055")
SETTINGS = os.environ.get(
    "SEERR_SETTINGS",
    os.path.expanduser("~/jellyseerr/config/settings.json"))
PUERTO = int(os.environ.get("SEERR_FILTRO_PUERTO", "5056"))
COLECCIONES_OK = {"feature_films", "classic_tv", "oficial_es"}
CATALOGO_ES = os.path.join(RAIZ, "sources", "catalogo-espanol-oficial.json")


def ahora():
    return datetime.now(timezone.utc).isoformat()


def leer_json(ruta, defecto):
    try:
        with open(ruta, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return defecto


def guardar_json(ruta, datos):
    tmp = ruta + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
    os.replace(tmp, ruta)


def normalizar(texto):
    t = unicodedata.normalize("NFKD", str(texto or ""))
    t = "".join(c for c in t if not unicodedata.combining(c)).lower()
    t = re.sub(r"\(\s*(19|20)\d\d\s*\)", " ", t)
    t = re.sub(r"[^a-z0-9]+", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def titulo_busqueda(titulo):
    """Quita parentesis/anos para buscar en Seerr sin perder el titulo."""
    t = re.sub(r"\([^)]*\)", " ", str(titulo or ""))
    return re.sub(r"\s+", " ", t).strip(" -")


def api_key():
    return leer_json(SETTINGS, {}).get("main", {}).get("apiKey", "")


def seerr_get(ruta, timeout=20):
    req = urllib.request.Request(
        SEERR + ruta,
        headers={"X-Api-Key": api_key(), "User-Agent": "seerr-filtro/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


def fuente_archive_activa():
    fuentes = leer_json(FUENTES, {}).get("fuentes", [])
    for f in fuentes:
        host = (urllib.parse.urlparse(f.get("url", "")).hostname or "")
        if host == "archive.org" and f.get("estado", "activa") == "activa" \
                and f.get("activo") is not False \
                and not f.get("no_contemplar"):
            return True
    return False


# Alias curados titulo-en-fuente -> titulo original TMDB (dominio publico)
ALIAS = {
    "das kabinett des doktor caligari": "Das Cabinet des Dr. Caligari",
    "bloody pit of horror": "Il boia scarlatto",
}


def variantes(titulo):
    """Variantes de busqueda: sin parentesis, dentro del parentesis,
    'X, The' -> 'The X', sin comillas, alias curado."""
    crudo = str(titulo or "")
    fuera = titulo_busqueda(crudo)
    dentro = [titulo_busqueda(x) for x in re.findall(r"\(([^)]*)\)", crudo)]
    citado = [titulo_busqueda(x) for x in re.findall(r'"([^"]+)"', crudo)]
    base = [fuera] + dentro + citado
    salida = []
    for v in base:
        v = v.replace('"', " ").strip()
        m = re.match(r"^(.*),\s*the$", v, re.I)
        if m:
            v = "The " + m.group(1)
        if v and v not in salida:
            salida.append(v)
        alias = ALIAS.get(normalizar(v))
        if alias and alias not in salida:
            salida.append(alias)
    return salida


def sin_articulo(norm):
    return re.sub(r"^(the|el|la|das|der|die) ", "", norm)


def resolver(item):
    """Busca el titulo en Seerr y exige coincidencia exacta + ano +-2."""
    ano = item.get("ano")
    tipo = "tv" if item.get("coleccion") == "classic_tv" or item.get("tipo") in ("serie", "tv") else "movie"
    for q in variantes(item.get("titulo")):
        if not q:
            continue
        datos = seerr_get("/api/v1/search?query=" + urllib.parse.quote(q))
        objetivo = sin_articulo(normalizar(q))
        for r in datos.get("results", []):
            if r.get("mediaType") != tipo:
                continue
            nombres = {sin_articulo(normalizar(r.get(campo)))
                       for campo in ("originalTitle", "title",
                                     "originalName", "name")}
            if objetivo not in nombres:
                continue
            fecha = r.get("releaseDate") or r.get("firstAirDate") or ""
            ano_r = int(fecha[:4]) if fecha[:4].isdigit() else None
            if ano and ano_r and abs(int(ano) - ano_r) > 2:
                continue
            return r, "ok"
    return None, "sin coincidencia exacta titulo+ano en TMDB/Seerr"


def sync(motivo="manual"):
    """Candado anti-avalancha: un solo sync a la vez; si llega otro
    mientras corre (agregar fuentes en masa), se marca pendiente y el
    que corre lo re-ejecuta una vez al terminar."""
    import fcntl
    lock_ruta = LISTA + ".lock"
    pendiente = LISTA + ".pendiente"
    fd = os.open(lock_ruta, os.O_CREAT | os.O_RDWR, 0o644)
    try:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            open(pendiente, "w").write(motivo)
            print(f"sync motivo={motivo} coalescido: ya hay uno corriendo")
            return leer_json(LISTA, {"items": []})
        resultado = _sync(motivo)
        if os.path.exists(pendiente):
            os.remove(pendiente)
            resultado = _sync(motivo + "+pendiente")
        return resultado
    finally:
        os.close(fd)


def _sync(motivo="manual"):
    inventario = leer_json(INVENTARIO, {}).get("items", [])
    # Catalogo oficial en espanol (TV hispana/archivos): peliculas+series
    # con audio espanol y evidencia por titulo; se fusiona sin duplicar URL.
    urls = {i.get("url") for i in inventario}
    for i in leer_json(CATALOGO_ES, {}).get("items", []):
        if i.get("url") not in urls:
            inventario.append(dict(i, coleccion=i.get("coleccion", "oficial_es")))
    marcas = {str(m.get("titulo", "")).lower(): m
              for m in leer_json(IDIOMA, {}).get("items", [])}
    activa = fuente_archive_activa()
    candidatos = [i for i in inventario
                  if i.get("coleccion") in COLECCIONES_OK]
    excluidos = {}
    for i in inventario:
        if i.get("coleccion") not in COLECCIONES_OK:
            excluidos[i.get("coleccion")] = \
                excluidos.get(i.get("coleccion"), 0) + 1
    items, sin_resolver, vistos = [], [], set()
    if True:
        for item in candidatos:
            if not activa and "archive.org" in (item.get("url") or ""):
                continue
            try:
                r, nota = resolver(item)
            except Exception as e:  # Seerr caido: conservar lista anterior
                anterior = leer_json(LISTA, {})
                if anterior.get("items"):
                    print(f"sync abortado ({type(e).__name__}); "
                          "se conserva la lista anterior")
                    return anterior
                raise
            if not r:
                sin_resolver.append({"titulo": item.get("titulo"),
                                     "ano": item.get("ano"),
                                     "motivo": nota})
                continue
            clave = (r.get("mediaType"), r.get("id"))
            if clave in vistos:
                continue
            vistos.add(clave)
            marca = marcas.get(str(item.get("titulo", "")).lower(), {})
            audio_es = bool(item.get("audio_espanol") or marca.get("audio_espanol"))
            items.append({
                "tmdbId": r.get("id"), "mediaType": r.get("mediaType"),
                "titulo_fuente": item.get("titulo"), "ano": item.get("ano"),
                "fuente": item.get("fuente", "Internet Archive"),
                "fuente_url": item.get("url"),
                "licencia": item.get("licencia"),
                "descargas": item.get("descargas") or 0,
                "audio_espanol": audio_es,
                "audio_evidencia": item.get("audio_evidencia") or marca.get("evidencia"),
                "descargable": bool(item.get("descargable")),
                "listo": audio_es,
                "estado_idioma": ("listo: audio español" if audio_es
                                  else "NO LISTO: sin audio en español"),
                "seerr": r})
            time.sleep(0.05)
    # Espanol primero; despues popularidad TMDB (clasicos reconocibles
    # arriba, no el exploitation con mas descargas en Archive)
    items.sort(key=lambda i: (not i["audio_espanol"],
                              -(i["seerr"].get("popularity") or 0)))
    lista = {"generado": ahora(), "motivo": motivo,
             "fuente_archive_activa": activa,
             "inventario_total": len(inventario),
             "candidatos": len(candidatos),
             "excluidos_por_coleccion": excluidos,
             "disponibles": len(items),
             "con_audio_espanol": sum(1 for i in items if i["audio_espanol"]),
             "sin_resolver": sin_resolver, "items": items}
    guardar_json(LISTA, lista)
    print(f"sync motivo={motivo} archive_activa={activa} "
          f"candidatos={len(candidatos)} disponibles={len(items)} "
          f"audio_es={lista['con_audio_espanol']} "
          f"sin_resolver={len(sin_resolver)} excluidos={excluidos}")
    return lista


# ---------------- proxy ----------------
_cache = {"mtime": 0, "lista": {"items": []}, "ultimo_sync": 0}
_lock = threading.Lock()
_auth_cache = {}


def cargar_lista():
    try:
        mtime = os.path.getmtime(LISTA)
    except OSError:
        mtime = 0
    with _lock:
        if mtime != _cache["mtime"]:
            _cache["lista"] = leer_json(LISTA, {"items": []})
            _cache["mtime"] = mtime
        return _cache["lista"]


def vigilar_sync():
    """Sync al agregar fuente: si Fuentes cambio despues de la lista,
    re-sincroniza en segundo plano (max 1 cada 30 s)."""
    try:
        lista_mtime = os.path.getmtime(LISTA)
    except OSError:
        lista_mtime = 0
    cambiado = False
    for ruta in (SYNC_ESTADO, FUENTES, INVENTARIO, CATALOGO_ES):
        try:
            if os.path.getmtime(ruta) > lista_mtime + 1:
                cambiado = True
        except OSError:
            pass
    if not cambiado or time.time() - _cache["ultimo_sync"] < 30:
        return
    _cache["ultimo_sync"] = time.time()

    def correr():
        try:
            sync(motivo="fuentes-cambio")
        except Exception as e:
            print(f"sync auto fallo: {type(e).__name__}: {e}", flush=True)
    threading.Thread(target=correr, daemon=True).start()


def paginar(items, pagina):
    pagina = max(1, pagina)
    total = len(items)
    trozo = items[(pagina - 1) * 20:pagina * 20]
    return {"page": pagina, "totalPages": max(1, -(-total // 20)),
            "totalResults": total,
            "results": [i["seerr"] for i in trozo]}


class Manejador(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):
        sys.stderr.write("%s %s\n" % (self.address_string(), fmt % args))

    def _json(self, codigo, datos, extra=None):
        cuerpo = json.dumps(datos, ensure_ascii=False).encode()
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(cuerpo)))
        self.send_header("X-Seerr-Filtro", "solo-disponibles")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(cuerpo)

    def _auth_ok(self):
        """Valida sesion/apiKey contra Seerr (cache 60 s por cookie)."""
        clave = (self.headers.get("Cookie", "") + "|" +
                 self.headers.get("X-Api-Key", ""))
        ahora_t = time.time()
        hit = _auth_cache.get(clave)
        if hit and ahora_t - hit[0] < 60:
            return hit[1]
        ok = False
        try:
            conn = http.client.HTTPConnection(
                urllib.parse.urlparse(SEERR).hostname,
                urllib.parse.urlparse(SEERR).port or 80, timeout=10)
            cab = {k: self.headers[k] for k in ("Cookie", "X-Api-Key")
                   if self.headers.get(k)}
            conn.request("GET", "/api/v1/auth/me", headers=cab)
            resp = conn.getresponse()
            resp.read()
            ok = resp.status == 200
            conn.close()
        except Exception:
            ok = False
        _auth_cache[clave] = (ahora_t, ok)
        return ok

    def _filtrado(self, parsed):
        vigilar_sync()
        if not self._auth_ok():
            # Igual que Seerr sin sesion: 401, nunca el discover sin filtro
            return self._json(401, {"message": "You do not have permission "
                                               "to access this endpoint"})
        lista = cargar_lista()
        items = lista.get("items", [])
        qs = urllib.parse.parse_qs(parsed.query)
        try:
            pagina = int(qs.get("page", ["1"])[0])
        except ValueError:
            pagina = 1
        ruta = parsed.path
        if ruta.startswith("/api/v1/search"):
            q = normalizar(qs.get("query", [""])[0])
            tokens = q.split()
            sel = [i for i in items
                   if all(t in normalizar(
                       (i["seerr"].get("title") or "") + " " +
                       (i["seerr"].get("originalTitle") or "") + " " +
                       (i["seerr"].get("name") or "") + " " +
                       (i["seerr"].get("originalName") or ""))
                       for t in tokens)] if tokens else []
        elif "/discover/tv" in ruta:
            sel = [i for i in items if i["mediaType"] == "tv"]
        elif "/discover/movies" in ruta or "/discover/movie" in ruta:
            sel = [i for i in items if i["mediaType"] == "movie"]
        else:  # trending y resto de discover: todo lo disponible
            sel = items
        m = re.search(r"/genre/(\d+)", ruta)
        if m:
            gid = int(m.group(1))
            sel = [i for i in sel if gid in (i["seerr"].get("genreIds") or [])]
        datos = paginar(sel, pagina)
        self._json(200, datos,
                   {"X-Seerr-Filtro-Total": str(datos["totalResults"])})

    def _passthrough(self):
        largo = int(self.headers.get("Content-Length") or 0)
        cuerpo = self.rfile.read(largo) if largo else None
        destino = urllib.parse.urlparse(SEERR)
        cab = {k: v for k, v in self.headers.items()
               if k.lower() not in ("host", "connection", "content-length",
                                    "accept-encoding")}
        cab["Host"] = destino.netloc
        cab["X-Forwarded-Host"] = self.headers.get("Host", "")
        cab["X-Forwarded-Proto"] = "https"
        cab["Accept-Encoding"] = "identity"
        if cuerpo is not None:
            cab["Content-Length"] = str(len(cuerpo))
        try:
            conn = http.client.HTTPConnection(
                destino.hostname, destino.port or 80, timeout=60)
            conn.request(self.command, self.path, body=cuerpo, headers=cab)
            resp = conn.getresponse()
            datos = resp.read()
            self.send_response(resp.status, resp.reason)
            for k, v in resp.getheaders():
                if k.lower() in ("connection", "transfer-encoding",
                                 "content-length", "content-encoding"):
                    continue
                self.send_header(k, v)
            self.send_header("Content-Length", str(len(datos)))
            self.send_header("X-Seerr-Filtro", "passthrough")
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(datos)
            conn.close()
        except Exception as e:
            self._json(502, {"error": "Seerr no responde",
                             "detalle": type(e).__name__})

    def _despachar(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/filtro-salud":
            return self._json(200, {"ok": True, "servicio": "seerr-filtro",
                                    "disponibles":
                                    len(cargar_lista().get("items", []))})
        if parsed.path == "/filtro-estado":
            lista = cargar_lista()
            return self._json(200, {k: v for k, v in lista.items()
                                    if k != "items"} | {
                "titulos": [{"titulo": i["titulo_fuente"], "ano": i["ano"],
                             "tmdbId": i["tmdbId"],
                             "audio_espanol": i["audio_espanol"],
                             "estado_idioma": i["estado_idioma"],
                             "fuente_url": i["fuente_url"]}
                            for i in lista.get("items", [])]})
        if self.command == "GET" and (
                parsed.path.startswith("/api/v1/discover") or
                parsed.path.startswith("/api/v1/search")):
            return self._filtrado(parsed)
        return self._passthrough()

    do_GET = do_POST = do_PUT = do_DELETE = do_PATCH = do_HEAD = _despachar


def verificar():
    lista = cargar_lista()
    informe = {"lista_generado": lista.get("generado"),
               "disponibles": lista.get("disponibles"),
               "con_audio_espanol": lista.get("con_audio_espanol"),
               "sin_resolver": len(lista.get("sin_resolver", [])),
               "excluidos": lista.get("excluidos_por_coleccion")}
    for ruta in ("/api/v1/discover/movies?page=1",
                 "/api/v1/discover/tv?page=1",
                 "/api/v1/discover/trending?page=1"):
        try:
            d = seerr_get(ruta)
            informe["tmdb_sin_filtro " + ruta] = d.get("totalResults")
        except Exception as e:
            informe["tmdb_sin_filtro " + ruta] = type(e).__name__
    print(json.dumps(informe, ensure_ascii=False, indent=1))
    for i in lista.get("items", []):
        print(i["ano"], i["titulo_fuente"], "tmdb", i["tmdbId"],
              i["estado_idioma"])
    return informe


if __name__ == "__main__":
    orden = sys.argv[1] if len(sys.argv) > 1 else "verificar"
    if orden == "sync":
        sync(motivo=sys.argv[2] if len(sys.argv) > 2 else "manual")
    elif orden == "servir":
        if not os.path.exists(LISTA):
            sync(motivo="arranque")
        print(f"seerr-filtro en :{PUERTO} -> {SEERR}", flush=True)
        ThreadingHTTPServer(("0.0.0.0", PUERTO), Manejador).serve_forever()
    elif orden == "verificar":
        verificar()
    else:
        print(__doc__)
        sys.exit(2)
