#!/usr/bin/env python3
"""Prueba local del filtro Seerr con un Seerr simulado (sin red externa).
Uso: python3 tools/seerr-filtro-test.py  -> exit 0 si todo pasa."""
import json
import os
import subprocess
import sys
import threading
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SALIDA = os.path.join(RAIZ, "docs", "evidencia-seerr-filtro-2026-12-16")
os.makedirs(SALIDA, exist_ok=True)
SETTINGS = os.path.join(SALIDA, "settings-test.json")
LISTA = os.path.join(SALIDA, "seerr-disponibles-test.json")
json.dump({"main": {"apiKey": "test-key-no-real"}}, open(SETTINGS, "w"))


class SeerrSimulado(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _j(self, codigo, datos):
        cuerpo = json.dumps(datos).encode()
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(cuerpo)))
        self.end_headers()
        self.wfile.write(cuerpo)

    def do_GET(self):
        if self.path.startswith("/api/v1/auth/me"):
            ok = "sesion=1" in (self.headers.get("Cookie") or "") or \
                self.headers.get("X-Api-Key") == "test-key-no-real"
            return self._j(200 if ok else 401, {"id": 1} if ok else {})
        if self.path.startswith("/api/v1/search"):
            from urllib.parse import urlparse, parse_qs, unquote
            q = unquote(parse_qs(urlparse(self.path).query)["query"][0])
            inv = json.load(open(os.path.join(
                RAIZ, "sources", "catalogo-inventario.json")))["items"]
            res = [{"id": 9000 + n, "mediaType": "movie", "title": i["titulo"],
                    "originalTitle": i["titulo"].split("(")[0].strip(),
                    "releaseDate": f"{i['ano']}-01-01" if i.get("ano") else "",
                    "genreIds": [18], "posterPath": None}
                   for n, i in enumerate(inv)
                   if q.lower() in i["titulo"].lower()]
            return self._j(200, {"page": 1, "totalPages": 1,
                                 "totalResults": len(res), "results": res})
        if self.path.startswith("/api/v1/discover"):
            return self._j(200, {"page": 1, "totalPages": 1000,
                                 "totalResults": 20001, "results": [
                                     {"id": 1, "mediaType": "movie",
                                      "title": "No Disponible TMDB"}]})
        if self.path == "/login":
            cuerpo = b"<html>login seerr</html>"
            self.send_response(200)
            self.send_header("Content-Length", str(len(cuerpo)))
            self.end_headers()
            return self.wfile.write(cuerpo)
        return self._j(404, {})


def get(url, cookie=None):
    req = urllib.request.Request(url, headers={"Cookie": cookie or ""})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status, r.headers, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.headers, e.read().decode()


def main():
    sim = ThreadingHTTPServer(("127.0.0.1", 15055), SeerrSimulado)
    threading.Thread(target=sim.serve_forever, daemon=True).start()
    env = dict(os.environ, SEERR_URL="http://127.0.0.1:15055",
               SEERR_SETTINGS=SETTINGS, SEERR_FILTRO_LISTA=LISTA,
               SEERR_FILTRO_PUERTO="15056")
    r = subprocess.run([sys.executable, os.path.join(
        RAIZ, "tools", "seerr-filtro.py"), "sync", "test"],
        env=env, capture_output=True, text=True)
    print(r.stdout.strip(), r.stderr.strip())
    assert r.returncode == 0
    lista = json.load(open(LISTA))
    assert lista["disponibles"] > 0, lista
    assert lista["excluidos_por_coleccion"].get("opensource_movies") == 50
    proxy = subprocess.Popen([sys.executable, os.path.join(
        RAIZ, "tools", "seerr-filtro.py"), "servir"],
        env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(50):
            try:
                if get("http://127.0.0.1:15056/filtro-salud")[0] == 200:
                    break
            except Exception:
                time.sleep(0.1)
        # sin sesion: 401 igual que Seerr, no se filtra el catalogo
        codigo, _, _ = get("http://127.0.0.1:15056/api/v1/discover/movies")
        assert codigo == 401, codigo
        # con sesion: solo disponibles, nunca el titulo TMDB no disponible
        codigo, cab, cuerpo = get(
            "http://127.0.0.1:15056/api/v1/discover/movies?page=1",
            cookie="sesion=1")
        datos = json.loads(cuerpo)
        assert codigo == 200 and datos["totalResults"] == \
            lista["disponibles"], datos["totalResults"]
        assert "No Disponible" not in cuerpo
        assert cab.get("X-Seerr-Filtro") == "solo-disponibles"
        # tv: vacio honesto (no hay series en fuentes todavia)
        _, _, cuerpo = get("http://127.0.0.1:15056/api/v1/discover/tv",
                           cookie="sesion=1")
        assert json.loads(cuerpo)["totalResults"] == 0
        # busqueda de algo no disponible: 0; de algo disponible: >=1
        _, _, cuerpo = get("http://127.0.0.1:15056/api/v1/search"
                           "?query=Vengadores%20Doomsday", cookie="sesion=1")
        assert json.loads(cuerpo)["totalResults"] == 0
        titulo = lista["items"][0]["titulo_fuente"].split("(")[0].strip()
        from urllib.parse import quote
        _, _, cuerpo = get("http://127.0.0.1:15056/api/v1/search?query="
                           + quote(titulo), cookie="sesion=1")
        assert json.loads(cuerpo)["totalResults"] >= 1
        # passthrough intacto
        codigo, _, cuerpo = get("http://127.0.0.1:15056/login")
        assert codigo == 200 and "login seerr" in cuerpo
        print(f"OK disponibles={lista['disponibles']} "
              f"sin_resolver={len(lista['sin_resolver'])} "
              "401-sin-sesion, discover/search filtrados, passthrough")
    finally:
        proxy.terminate()
        sim.shutdown()


if __name__ == "__main__":
    main()
