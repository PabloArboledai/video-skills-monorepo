#!/usr/bin/env python3
"""servir-catalogo.py — consumo inmediato del catálogo en Lenovo.

Página + API local de solo lectura sobre la base de personalización,
la tabla, la enciclopedia y el estado. Sin internet, sin esperas:
todo sale de disco (clones y CSS ya cacheados en Lenovo).

  python servir-catalogo.py            # http://127.0.0.1:18797
  python servir-catalogo.py --puerto 18797 --host 0.0.0.0

Endpoints:
  /                      índice con conteos y estado
  /api/estado            última actualización, commits, conteos
  /api/resumen           conteos por tipo
  /api/buscar?q=netflix  buscar en la base
  /api/entrada/<id>      ficha completa
  /api/css/<id>          línea @import lista para pegar
  /tabla                 TABLA.md
  /enciclopedia          ENCICLOPEDIA.md de capturas
"""
import argparse
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs, unquote

BASE = os.path.dirname(os.path.abspath(__file__))
MONOREPO = os.path.dirname(BASE)


def cargar_base():
    return json.load(open(os.path.join(BASE, "catalogo.json"), encoding="utf-8"))


def leer(ruta):
    try:
        return open(ruta, encoding="utf-8").read()
    except OSError:
        return None


class Manejador(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def responder(self, codigo, cuerpo, tipo="application/json; charset=utf-8"):
        datos = cuerpo.encode("utf-8") if isinstance(cuerpo, str) else cuerpo
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(datos)))
        self.end_headers()
        self.wfile.write(datos)

    def do_GET(self):
        url = urlparse(self.path)
        ruta = unquote(url.path)
        db = cargar_base()
        if ruta == "/":
            estado = leer(os.path.join(BASE, "estado.json")) or "{}"
            html = f"""<!doctype html><html lang="es"><meta charset="utf-8">
<title>Catálogo CiverPlay</title>
<body style="font-family:system-ui;background:#101018;color:#eee;padding:2rem">
<h1>Catálogo de personalización CiverPlay</h1>
<p><b>{db['total']} entradas</b> · base actualizada {db['actualizada']} ·
consumo local en Lenovo, sin internet.</p>
<ul>
<li><a style="color:#8cf" href="/tabla">Tabla completa</a></li>
<li><a style="color:#8cf" href="/enciclopedia">Enciclopedia de capturas</a></li>
<li><a style="color:#8cf" href="/api/estado">Estado / última actualización</a></li>
<li><a style="color:#8cf" href="/api/resumen">Resumen por tipo</a></li>
<li><a style="color:#8cf" href="/api/buscar?q=netflix">Buscar (ej. netflix)</a></li>
</ul>
<p>Actualizar todo: <code>python actualizar-todo.py --push</code></p>
<pre>{estado}</pre></body></html>"""
            self.responder(200, html, "text/html; charset=utf-8")
        elif ruta == "/api/estado":
            self.responder(200, leer(os.path.join(BASE, "estado.json")) or
                           json.dumps({"estado": "sin actualización registrada aún"}))
        elif ruta == "/api/resumen":
            from collections import Counter
            self.responder(200, json.dumps({
                "total": db["total"], "actualizada": db["actualizada"],
                "por_tipo": Counter(e["tipo"] for e in db["entradas"]),
                "jf12": sum(1 for e in db["entradas"] if e["compat_jellyfin"]["jf12"]),
                "con_css": sum(1 for e in db["entradas"] if e["css_import"]),
                "con_manifest": sum(1 for e in db["entradas"] if e["manifest_url"]),
            }, ensure_ascii=False))
        elif ruta == "/api/buscar":
            q = (parse_qs(url.query).get("q") or [""])[0].lower()
            res = [e for e in db["entradas"]
                   if q in e["nombre"].lower() or q in e["descripcion"].lower()
                   or q in e["id"]]
            self.responder(200, json.dumps(
                [{"id": e["id"], "nombre": e["nombre"], "tipo": e["tipo"],
                  "estado": e["estado_prueba"]} for e in res],
                ensure_ascii=False))
        elif ruta.startswith("/api/entrada/"):
            eid = ruta[len("/api/entrada/"):]
            e = next((x for x in db["entradas"] if x["id"] == eid), None)
            self.responder(200 if e else 404,
                           json.dumps(e or {"error": "sin entrada"},
                                      ensure_ascii=False))
        elif ruta.startswith("/api/css/"):
            eid = ruta[len("/api/css/"):]
            e = next((x for x in db["entradas"] if x["id"] == eid), None)
            if e and e["css_import"]:
                self.responder(200, e["css_import"], "text/plain; charset=utf-8")
            else:
                self.responder(404, json.dumps(
                    {"error": "sin @import verificado en la base"}))
        elif ruta == "/tabla":
            self.responder(200, leer(os.path.join(BASE, "TABLA.md")) or "sin tabla",
                           "text/plain; charset=utf-8")
        elif ruta == "/enciclopedia":
            self.responder(200, leer(os.path.join(
                MONOREPO, "jellyfin-capturas", "ENCICLOPEDIA.md")) or "sin enciclopedia",
                "text/plain; charset=utf-8")
        else:
            self.responder(404, json.dumps({"error": "ruta no encontrada"}))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--puerto", type=int, default=18797)
    ap.add_argument("--host", default="0.0.0.0")
    args = ap.parse_args()
    print(f"Catálogo CiverPlay en http://{args.host}:{args.puerto} (solo lectura)")
    ThreadingHTTPServer((args.host, args.puerto), Manejador).serve_forever()
