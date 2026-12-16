#!/usr/bin/env python3
"""Caja masiva de fuentes legitimas para CiverPlay.

Pega una lista de URLs (una por linea, estilo tabla) y el sistema:
  1. valida que el dominio sea de una fuente legitima/dominio publico
     conocida (lista blanca; todo lo demas se rechaza con motivo),
  2. verifica activo/inactivo por HTTP,
  3. registra en el catalogo sources/fuentes-legitimas.json
     (deduplicado; los inactivos quedan marcados no_contemplar).

NO agrega indexers de copias no autorizadas a Prowlarr/Radarr/Sonarr,
no toca lo que el usuario puso manualmente y no dispara descargas.

Uso:
  python3 tools/fuentes-legitimas-caja.py servir [--puerto 18798]
  python3 tools/fuentes-legitimas-caja.py agregar lista.txt
  echo "https://archive.org/" | python3 tools/fuentes-legitimas-caja.py agregar -
  python3 tools/fuentes-legitimas-caja.py listar
  python3 tools/fuentes-legitimas-caja.py verificar
"""
import argparse
import json
import os
import re
import sys
import urllib.request
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOGO = os.path.join(RAIZ, "sources", "fuentes-legitimas.json")

# dominio -> (nombre, tipo, nota de derechos)
LEGITIMAS = {
    "archive.org": ("Internet Archive", "archivo",
                    "verificar licencia por titulo (Usage)"),
    "loc.gov": ("Library of Congress", "archivo",
                "derechos por item; National Screening Room"),
    "images.nasa.gov": ("NASA Image and Video Library", "archivo",
                        "material NASA dominio publico; revisar creditos"),
    "images-api.nasa.gov": ("NASA API", "api", "sin clave"),
    "commons.wikimedia.org": ("Wikimedia Commons", "archivo",
                              "solo licencia libre/dominio publico"),
    "upload.wikimedia.org": ("Wikimedia Commons (archivos)", "archivo",
                             "licencia por archivo"),
    "europeana.eu": ("Europeana", "archivo", "derechos por item"),
    "openbeelden.nl": ("Open Beelden", "archivo",
                       "licencias abiertas por item"),
    "publicdomainreview.org": ("Public Domain Review", "catalogo",
                               "dominio publico"),
    "gutenberg.org": ("Project Gutenberg", "libros", "dominio publico"),
    "librivox.org": ("LibriVox", "audio", "dominio publico"),
}


def ahora():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def cargar():
    if os.path.exists(CATALOGO):
        with open(CATALOGO, encoding="utf-8") as f:
            return json.load(f)
    return {"fuentes": []}


def guardar(datos):
    os.makedirs(os.path.dirname(CATALOGO), exist_ok=True)
    with open(CATALOGO, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)


def dominio_legitimo(host):
    host = (host or "").lower()
    for dom in LEGITIMAS:
        if host == dom or host.endswith("." + dom):
            return dom
    return None


def verificar_http(url, timeout=15):
    req = urllib.request.Request(
        url, method="GET",
        headers={"User-Agent": "CiverPlay-fuentes/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            r.read(2048)
            return {"activo": r.status < 400, "http": r.status}
    except Exception as e:
        return {"activo": False, "error": type(e).__name__}


def procesar_lineas(lineas, verificar=True):
    datos = cargar()
    existentes = {f["url"] for f in datos["fuentes"]}
    resultados = []
    for cruda in lineas:
        linea = cruda.strip().strip(",;")
        if not linea or linea.startswith("#"):
            continue
        # acepta "https://archive.org/ 2" o "nombre | url"
        m = re.search(r"https?://[^\s|]+", linea)
        if not m:
            resultados.append({"entrada": linea, "estado": "rechazada",
                               "motivo": "sin URL"})
            continue
        url = m.group(0).rstrip(").,")
        host = urlparse(url).hostname
        dom = dominio_legitimo(host)
        if not dom:
            resultados.append({
                "entrada": url, "estado": "rechazada",
                "motivo": "dominio no esta en la lista de fuentes "
                          "legitimas/dominio publico"})
            continue
        if url in existentes:
            resultados.append({"entrada": url, "estado": "duplicada"})
            continue
        nombre, tipo, nota = LEGITIMAS[dom]
        salud = verificar_http(url) if verificar else {"activo": None}
        fuente = {"url": url, "nombre": nombre, "tipo": tipo,
                  "estado": "activa",
                  "derechos": nota, "activo": salud["activo"],
                  "http": salud.get("http"), "error": salud.get("error"),
                  "no_contemplar": salud["activo"] is False,
                  "agregada": ahora(), "verificada": ahora()}
        datos["fuentes"].append(fuente)
        existentes.add(url)
        resultados.append({"entrada": url, "estado": "agregada",
                           "activo": salud["activo"],
                           "http": salud.get("http")})
    guardar(datos)
    return resultados


def accion(url, verbo):
    """activar/desactivar/archivar/quitar una fuente del catalogo."""
    datos = cargar()
    for i, f in enumerate(datos["fuentes"]):
        if f["url"] == url:
            if verbo == "quitar":
                datos["fuentes"].pop(i)
            elif verbo in ("activar", "desactivar", "archivar"):
                f["estado"] = {"activar": "activa",
                               "desactivar": "desactivada",
                               "archivar": "archivada"}[verbo]
                f["no_contemplar"] = f["estado"] != "activa" or \
                    f.get("activo") is False
            else:
                return {"url": url, "estado": "error",
                        "motivo": "verbo desconocido"}
            guardar(datos)
            return {"url": url, "accion": verbo, "estado": "ok"}
    return {"url": url, "estado": "no_encontrada"}


def diagnostico():
    datos = cargar()
    fuentes = datos["fuentes"]
    return {
        "total": len(fuentes),
        "activas": sum(1 for f in fuentes
                       if f.get("estado", "activa") == "activa"
                       and f.get("activo")),
        "inactivas_no_contemplar": [f["url"] for f in fuentes
                                    if f.get("no_contemplar")],
        "desactivadas": [f["url"] for f in fuentes
                         if f.get("estado") == "desactivada"],
        "archivadas": [f["url"] for f in fuentes
                       if f.get("estado") == "archivada"],
        "fuentes": fuentes,
    }


def pagina(salida=""):
    filas = ""
    for f in cargar()["fuentes"]:
        estado = f.get("estado", "activa")
        salud = "activa" if f.get("activo") else "inactiva"
        botones = "".join(
            f'<form method="post" action="/accion" style="display:inline">'
            f'<input type="hidden" name="url" value="{f["url"]}">'
            f'<button name="verbo" value="{v}">{v}</button></form>'
            for v in ("activar", "desactivar", "archivar", "quitar"))
        filas += (f"<tr><td>{f['nombre']}</td><td>{f['url']}</td>"
                  f"<td>{estado}</td><td>{salud} {f.get('http') or ''}</td>"
                  f"<td>{botones}</td></tr>")
    return f"""<!doctype html><html lang="es"><meta charset="utf-8">
<title>CiverPlay — Caja de fuentes legítimas</title>
<body style="font-family:sans-serif;max-width:980px;margin:2em auto">
<h1>Caja de fuentes legítimas</h1>
<p>Pega la lista, una URL por línea. Se valida dominio legítimo/dominio
público, se verifica activo/inactivo y se registra en el catálogo.
Los inactivos quedan marcados «no contemplar».</p>
<form method="post" action="/agregar">
<textarea name="lista" rows="10" style="width:100%"
placeholder="https://archive.org/&#10;https://archive.org/details/prelinger&#10;https://www.loc.gov/&#10;https://images.nasa.gov/"></textarea>
<br><button type="submit" style="font-size:1.2em">Agregar todas</button>
</form>
<form method="post" action="/verificar">
<button type="submit">Verificar todas (diagnóstico)</button></form>
<h2>Todas las fuentes</h2>
<table border="1" cellspacing="0" cellpadding="6">
<tr><th>Nombre</th><th>URL</th><th>Estado</th><th>Salud</th><th>Acciones</th></tr>
{filas}</table>
<pre>{salida}</pre></body></html>"""


class Manejador(BaseHTTPRequestHandler):
    def _responder(self, cuerpo, tipo="text/html; charset=utf-8"):
        if isinstance(cuerpo, str):
            cuerpo = cuerpo.encode()
        self.send_response(200)
        self.send_header("Content-Type", tipo)
        self.end_headers()
        self.wfile.write(cuerpo)

    def do_GET(self):
        if self.path.startswith("/api/"):
            self._responder(json.dumps(diagnostico(), ensure_ascii=False,
                                       indent=1), "application/json")
        else:
            self._responder(pagina())

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        datos = parse_qs(self.rfile.read(n).decode("utf-8", "replace"))
        if self.path.startswith("/accion"):
            res = accion(datos.get("url", [""])[0],
                         datos.get("verbo", [""])[0])
        elif self.path.startswith("/verificar"):
            for f in cargar()["fuentes"]:
                salud = verificar_http(f["url"])
                accion_salud = salud
                d = cargar()
                for g in d["fuentes"]:
                    if g["url"] == f["url"]:
                        g.update({"activo": accion_salud["activo"],
                                  "http": accion_salud.get("http"),
                                  "error": accion_salud.get("error"),
                                  "verificada": ahora()})
                        g["no_contemplar"] = \
                            g.get("estado", "activa") != "activa" or \
                            g["activo"] is False
                guardar(d)
            res = diagnostico()
        else:
            lista = datos.get("lista", [""])[0]
            res = procesar_lineas(lista.splitlines())
        self._responder(pagina(json.dumps(res, ensure_ascii=False,
                                          indent=1)))

    def log_message(self, *a):
        pass


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("servir")
    s.add_argument("--puerto", type=int, default=18798)
    s.add_argument("--host", default="127.0.0.1")
    a = sub.add_parser("agregar")
    a.add_argument("archivo", help="archivo con lista, o - para stdin")
    a.add_argument("--sin-verificar", action="store_true")
    sub.add_parser("listar")
    sub.add_parser("verificar")
    sub.add_parser("diagnostico")
    for verbo in ("activar", "desactivar", "archivar", "quitar"):
        p = sub.add_parser(verbo)
        p.add_argument("url")
    args = ap.parse_args()

    if args.cmd == "servir":
        print(f"Caja en http://{args.host}:{args.puerto}/ (Ctrl+C)")
        HTTPServer((args.host, args.puerto), Manejador).serve_forever()
    elif args.cmd in ("activar", "desactivar", "archivar", "quitar"):
        print(json.dumps(accion(args.url, args.cmd), ensure_ascii=False))
    elif args.cmd == "diagnostico":
        print(json.dumps(diagnostico(), ensure_ascii=False, indent=1))
    elif args.cmd == "agregar":
        texto = sys.stdin.read() if args.archivo == "-" else \
            open(args.archivo, encoding="utf-8").read()
        res = procesar_lineas(texto.splitlines(),
                              verificar=not args.sin_verificar)
        print(json.dumps(res, ensure_ascii=False, indent=1))
    elif args.cmd == "listar":
        print(json.dumps(cargar(), ensure_ascii=False, indent=1))
    elif args.cmd == "verificar":
        datos = cargar()
        for f in datos["fuentes"]:
            salud = verificar_http(f["url"])
            f.update({"activo": salud["activo"], "http": salud.get("http"),
                      "error": salud.get("error"),
                      "no_contemplar": salud["activo"] is False,
                      "verificada": ahora()})
            print(f"{'ACTIVA ' if f['activo'] else 'INACTIVA'} "
                  f"{f['url']} http={f['http']}")
        guardar(datos)


if __name__ == "__main__":
    main()
