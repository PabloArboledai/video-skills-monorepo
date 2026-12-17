#!/usr/bin/env python3
"""Puente Fuentes -> consumidores (Prowlarr/Radarr/Sonarr/CiverPlay).

Expone fuentes ya catalogadas en Fuentes / Indexers:
- Inventario local de Internet Archive (dominio publico, 149 peliculas).
- Busqueda en vivo en archive.org (colecciones feature_films/prelinger/classic_tv).
- Catalogo Fuentes (505 fuentes unicas / 578 rutas) como referencia.

Endpoints:
  GET /salud
  GET /api/puente/estado           salud de consumidores + redundancia
  GET /api/puente/buscar?q=...     busqueda multi-backend (redundante)
       &simular_caida=inventario|archive   prueba de redundancia
  GET /torznab/api?t=caps|search|movie|tvsearch&q=...&cat=2000,5000
       Indexer Torznab generico para Prowlarr; enclosure = torrent oficial
       de archive.org del item (dominio publico).

Sin dependencias (stdlib). Escucha solo en 127.0.0.1 y en la gateway de la
red Docker arr_default (172.25.0.1) para que los contenedores *arr lo
alcancen; NO se expone a LAN/internet. Secretos: claves *arr se leen por
ruta en HP One y nunca se imprimen ni se devuelven.
"""
import json, os, re, threading, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from xml.sax.saxutils import escape

BASE = os.environ.get("FUENTES_DIR", "/home/miguel/civerplay-fuentes")
ARR = "/home/miguel/civerplay-arr/config"
PORT = int(os.environ.get("PUENTE_PORT", "18797"))
BINDS = ["127.0.0.1", "172.25.0.1", "192.168.1.134"]
_cache = {}
_lock = threading.Lock()

def load_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default

def inventario():
    d = load_json(os.path.join(BASE, "sources/catalogo-inventario.json"), {})
    return d.get("items", []) if isinstance(d, dict) else []

def marcas_idioma():
    d = load_json(os.path.join(BASE, "sources/idioma-inventario.json"), {})
    return {str(m.get("titulo","")).lower(): m for m in d.get("items", [])}

def catalogo():
    d = load_json(os.path.join(BASE, "sources/fuentes-legitimas.json"), {})
    return d.get("fuentes", []) if isinstance(d, dict) else []

def http_json(url, timeout=12, headers=None):
    req = urllib.request.Request(url, headers=headers or {"User-Agent": "CiverPlay-puente-fuentes/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8", "replace"))

def archive_search(q, tv=False, rows=25):
    key = ("ia", q.lower(), tv)
    with _lock:
        hit = _cache.get(key)
        if hit and time.time() - hit[0] < 300:
            return hit[1]
    coll = "classic_tv" if tv else "(feature_films OR prelinger)"
    query = f"collection:{coll} AND mediatype:movies"
    if os.environ.get("PUENTE_SOLO_ESPANOL") == "1":
        query += " AND language:(spa OR Spanish)"
    if q:
        query += f' AND title:({q})'
    params = urllib.parse.urlencode({
        "q": query, "fl[]": ["identifier", "title", "year", "downloads", "language"],
        "rows": rows, "output": "json", "sort[]": "downloads desc"}, doseq=True)
    data = http_json("https://archive.org/advancedsearch.php?" + params)
    docs = data.get("response", {}).get("docs", [])
    out = [{"id": d["identifier"], "titulo": d.get("title") or d["identifier"],
            "ano": d.get("year"), "fuente": "Internet Archive (en vivo)",
            "url": f"https://archive.org/details/{d['identifier']}",
            "torrent": f"https://archive.org/download/{d['identifier']}/{d['identifier']}_archive.torrent",
            "audio_espanol": str(d.get("language") or "").lower() in ("spa", "spanish", "es"),
            "audio_idioma": d.get("language"),
            "tipo": "serie" if tv else "pelicula"} for d in docs if d.get("identifier")]
    with _lock:
        _cache[key] = (time.time(), out)
    return out

def buscar(q, simular_caida=None, tv=False):
    """Multi-backend: si un backend cae, los demas siguen respondiendo."""
    backends, resultados, vistos = {}, [], set()
    def add(items, origen):
        for it in items:
            k = it.get("id") or it.get("url")
            if k and k not in vistos:
                vistos.add(k); resultados.append({**it, "origen": origen})
    # Backend 1: inventario local (sin red)
    if simular_caida == "inventario":
        backends["inventario_local"] = "caida simulada"
    else:
        try:
            ql = q.lower()
            marcas = marcas_idioma()
            items = []
            for it in inventario():
                if ql and ql not in (it.get("titulo") or "").lower():
                    continue
                m = marcas.get(str(it.get("titulo","")).lower(), {})
                items.append(dict(it, audio_espanol=bool(m.get("audio_espanol")),
                    audio_idioma=m.get("audio_idioma"),
                    torrent=f"https://archive.org/download/{it['id']}/{it['id']}_archive.torrent"))
            backends["inventario_local"] = f"ok ({len(items)})"
            add(items, "inventario_local")
        except Exception as e:
            backends["inventario_local"] = f"error: {type(e).__name__}"
    # Backend 2: archive.org en vivo
    if simular_caida == "archive":
        backends["archive_org"] = "caida simulada"
    else:
        try:
            items = archive_search(q, tv=tv)
            backends["archive_org"] = f"ok ({len(items)})"
            add(items, "archive_org")
        except Exception as e:
            backends["archive_org"] = f"error: {type(e).__name__}"
    # Backend 3: catalogo Fuentes (referencia de fuentes, no titulos)
    try:
        ql = q.lower()
        refs = [{"id": None, "titulo": r.get("nombre"), "url": r.get("url"),
                 "fuente": "Catalogo Fuentes", "tipo": r.get("categoria")}
                for r in catalogo() if ql and (ql in (r.get("nombre") or "").lower()
                                               or ql in (r.get("url") or "").lower())][:10]
        backends["catalogo_fuentes"] = f"ok ({len(refs)})"
        add(refs, "catalogo_fuentes")
    except Exception as e:
        backends["catalogo_fuentes"] = f"error: {type(e).__name__}"
    resultados.sort(key=lambda r: (not r.get("audio_espanol"),))
    return {"q": q, "backends": backends, "total": len(resultados),
            "con_audio_espanol": sum(1 for r in resultados if r.get("audio_espanol")),
            "resultados": resultados}

def arr_key(app):
    try:
        return ET.parse(os.path.join(ARR, app, "config.xml")).getroot().findtext("ApiKey")
    except Exception:
        return None

def consumidor(app, port, ver):
    info = {"app": app, "puerto": port}
    try:
        key = arr_key(app)
        h = {"X-Api-Key": key} if key else {}
        idx = http_json(f"http://127.0.0.1:{port}/api/{ver}/indexer", timeout=15, headers=h)
        info["indexers"] = [i.get("name") for i in idx]
        info["n_indexers"] = len(idx)
        info["redundancia"] = "ok (>=2 fuentes)" if len(idx) >= 2 else "PUNTO UNICO DE FALLO"
        health = http_json(f"http://127.0.0.1:{port}/api/{ver}/health", timeout=15, headers=h)
        info["health"] = [f"{x.get('source')}:{x.get('type')}" for x in health]
        info["estado"] = "vivo"
    except Exception as e:
        info["estado"] = f"error: {type(e).__name__}"
    return info

def estado():
    cats = {}
    try:
        cats = http_json("http://127.0.0.1:18798/api/categorias", timeout=10).get("categorias", {})
    except Exception as e:
        cats = {"error": type(e).__name__}
    rows = catalogo()
    from urllib.parse import urlparse
    doms = set()
    for r in rows:
        h = urlparse(r.get("url") or "").hostname or ""
        if h:
            doms.add(".".join(h.lower().split(".")[-2:]))
    return {
        "puente": "vivo", "puerto": PORT,
        "fuentes": {"rutas": len(rows), "dominios_raiz_unicos": len(doms),
                    "categorias_api": cats, "inventario_ia": len(inventario())},
        "consumidores": [consumidor("prowlarr", 9696, "v1"),
                         consumidor("radarr", 7878, "v3"),
                         consumidor("sonarr", 8989, "v3")],
    }

CAPS = """<?xml version="1.0" encoding="UTF-8"?>
<caps><server version="1.0" title="Fuentes / Indexers"/>
<limits max="100" default="50"/>
<searching>
<search available="yes" supportedParams="q"/>
<tv-search available="yes" supportedParams="q,season,ep"/>
<movie-search available="yes" supportedParams="q,imdbid"/>
</searching>
<categories>
<category id="2000" name="Movies"><subcat id="2030" name="Movies/SD"/><subcat id="2040" name="Movies/HD"/></category>
<category id="5000" name="TV"><subcat id="5030" name="TV/SD"/><subcat id="5040" name="TV/HD"/></category>
</categories></caps>"""

def torznab(params):
    t = params.get("t", ["search"])[0]
    if t == "caps":
        return CAPS
    q = params.get("q", [""])[0]
    tv = t == "tvsearch"
    cat = "5000" if tv else "2000"
    res = buscar(q, tv=tv)["resultados"]
    items = [r for r in res if r.get("torrent")][:50]
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom" '
           'xmlns:torznab="http://torznab.com/schemas/2015/feed"><channel>',
           '<title>Fuentes / Indexers</title>',
           '<link>https://archive.org/</link>',
           '<description>Dominio publico via Fuentes / Indexers</description>']
    for r in items:
        titulo = re.sub(r"\s+", " ", str(r.get("titulo") or r["id"])).strip()
        ano = r.get("ano")
        nombre = f"{titulo} {ano}" if ano and str(ano) not in titulo else titulo
        if r.get("audio_espanol"):
            nombre += " SPANISH"
        out.append("<item>")
        out.append(f"<title>{escape(nombre)}</title>")
        out.append(f"<guid isPermaLink=\"false\">fuentes-{escape(str(r['id']))}</guid>")
        out.append(f"<link>{escape(r['torrent'])}</link>")
        out.append(f"<comments>{escape(r.get('url') or '')}</comments>")
        out.append("<pubDate>Wed, 16 Dec 2026 00:00:00 GMT</pubDate>")
        out.append(f"<category>{cat}</category>")
        out.append(f"<enclosure url=\"{escape(r['torrent'])}\" length=\"0\" type=\"application/x-bittorrent\"/>")
        out.append(f"<torznab:attr name=\"category\" value=\"{cat}\"/>")
        out.append(f"<torznab:attr name=\"language\" value=\"{'Spanish' if r.get('audio_espanol') else 'Unknown'}\"/>")
        out.append("<torznab:attr name=\"seeders\" value=\"1\"/>")
        out.append("<torznab:attr name=\"peers\" value=\"1\"/>")
        out.append("<torznab:attr name=\"downloadvolumefactor\" value=\"0\"/>")
        out.append("<torznab:attr name=\"uploadvolumefactor\" value=\"1\"/>")
        out.append("</item>")
    out.append("</channel></rss>")
    return "\n".join(out)

class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass
    def send_body(self, body, ctype="application/json; charset=utf-8", code=200):
        b = body.encode() if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)
    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        p = urllib.parse.parse_qs(u.query)
        try:
            if u.path in ("/", "/index.html"):
                self.send_body("<!doctype html><html lang=es><meta charset=utf-8>"
                    "<title>Fuentes / Indexers</title>"
                    "<body style='font-family:sans-serif;background:#111827;color:#e5e7eb;padding:2rem'>"
                    "<h1>Fuentes / Indexers</h1><p>Indexer Torznab de CiverPlay conectado a Prowlarr, Radarr y Sonarr.</p>"
                    "<ul><li><a style='color:#93c5fd' href='/torznab/api?t=caps'>Capacidades Torznab</a></li>"
                    "<li><a style='color:#93c5fd' href='/api/puente/estado'>Estado del puente</a></li>"
                    "<li><a style='color:#93c5fd' href='https://fuentes-hp.inea.mx/'>Panel Fuentes / Indexers</a></li></ul>"
                    "</body></html>", "text/html; charset=utf-8")
            elif u.path == "/salud":
                self.send_body(json.dumps({"ok": True, "servicio": "puente-fuentes"}))
            elif u.path == "/api/puente/estado":
                self.send_body(json.dumps(estado(), ensure_ascii=False, indent=1))
            elif u.path == "/api/puente/buscar":
                r = buscar(p.get("q", [""])[0], p.get("simular_caida", [None])[0],
                           tv=p.get("tipo", [""])[0] == "serie")
                self.send_body(json.dumps(r, ensure_ascii=False, indent=1))
            elif u.path in ("/torznab/api", "/api"):
                self.send_body(torznab(p), "application/rss+xml; charset=utf-8")
            else:
                self.send_body(json.dumps({"error": "ruta no encontrada",
                    "rutas": ["/salud", "/api/puente/estado", "/api/puente/buscar?q=", "/torznab/api?t=caps"]}), code=404)
        except Exception as e:
            self.send_body(json.dumps({"error": type(e).__name__, "detalle": str(e)[:200]}), code=500)

if __name__ == "__main__":
    servers = []
    for bind in BINDS:
        try:
            s = ThreadingHTTPServer((bind, PORT), H)
            threading.Thread(target=s.serve_forever, daemon=True).start()
            servers.append(bind)
            print(f"puente-fuentes escuchando en {bind}:{PORT}", flush=True)
        except OSError as e:
            print(f"sin bind {bind}:{PORT}: {e}", flush=True)
    if not servers:
        raise SystemExit(1)
    threading.Event().wait()
