#!/usr/bin/env python3
"""jellyseerr-e2e.py — E2E extremo Jellyseerr con tabla y p50.

Modos:
  --dry   sin red: valida configuración (para CI).
  (vivo)  corre en HP One: público/LAN/Tailscale x5 con p50, login Admin
          (clave de ruta local, nunca impresa), búsqueda, solicitud
          película+serie dominio público ya presentes (duplicada = llegada
          verificada, sin descargar copias no autorizadas), estado en
          Jellyseerr. Salida tabla Markdown, exit 0 si todo verde.
"""
import http.cookiejar
import json
import os
import statistics
import sys
import time
import urllib.parse
import urllib.request

VIAS = [("publico", "https://jellyseerr-hp.inea.mx"),
        ("lan", "http://192.168.1.134:5055"),
        ("tailscale", "http://100.104.166.73:5055")]
BASE = "http://127.0.0.1:5055"
TITULOS = [("movie", "Night of the Living Dead"), ("tv", "Bonanza")]


def dry():
    assert len(VIAS) == 3 and all(u.startswith("http") for _, u in VIAS)
    assert len(TITULOS) == 2
    print("| chequeo | resultado |\n|---|---|\n| dry config vias/titulos | OK |")
    return 0


def medir(url, n=5):
    tiempos, codigos = [], []
    for _ in range(n):
        t0 = time.time()
        try:
            with urllib.request.urlopen(url + "/login", timeout=20) as r:
                codigos.append(r.status)
        except Exception as e:
            codigos.append(getattr(e, "code", 0))
        tiempos.append(round((time.time() - t0) * 1000))
    return codigos, int(statistics.median(tiempos))


def vivo():
    filas, fallos = [], 0
    for nombre, url in VIAS:
        codigos, p50 = medir(url)
        ok = codigos.count(200) >= 4
        fallos += 0 if ok else 1
        filas.append((f"via {nombre}", f"{codigos} p50={p50}ms",
                      "OK" if ok else "FAIL"))
    ruta = os.path.expanduser("~/.config/plataformas-hp/credenciales.txt")
    clave = [l.strip().split("=", 1)[1] for l in open(ruta)
             if l.startswith("contrasena=")][0]
    jar = http.cookiejar.CookieJar()
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))

    def api(ruta_api, datos=None):
        req = urllib.request.Request(
            BASE + "/api/v1" + ruta_api,
            data=json.dumps(datos).encode() if datos else None,
            headers={"Content-Type": "application/json"},
            method="POST" if datos else "GET")
        try:
            with op.open(req, timeout=60) as r:
                return r.status, json.loads(r.read() or b"{}")
        except urllib.error.HTTPError as e:
            return e.code, {}

    estado, yo = api("/auth/local", {"email": "capturas", "password": clave})
    ok = estado == 200 and bool(yo.get("id"))
    fallos += 0 if ok else 1
    filas.append(("login Admin", str(estado), "OK" if ok else "FAIL"))
    for tipo, titulo in TITULOS:
        q = urllib.parse.quote(titulo)
        _, busq = api(f"/search?query={q}&page=1")
        hits = [h for h in busq.get("results", [])
                if h.get("mediaType") == tipo]
        filas.append((f"busqueda {titulo}", f"{len(hits)} hits",
                      "OK" if hits else "FAIL"))
        fallos += 0 if hits else 1
        if hits:
            cuerpo = {"mediaType": tipo, "mediaId": hits[0]["id"]}
            if tipo == "tv":
                cuerpo["seasons"] = [1]
            estado, _ = api("/request", cuerpo)
            # 201 nueva o 409 ya solicitada: ambas prueban llegada
            ok = estado in (201, 409)
            fallos += 0 if ok else 1
            filas.append((f"solicitud {titulo}", str(estado),
                          "OK" if ok else "FAIL"))
    estado, reqs = api("/request?take=20&skip=0")
    total = len(reqs.get("results", []))
    ok = estado == 200 and total >= 10
    fallos += 0 if ok else 1
    filas.append(("estado solicitudes Jellyseerr", f"{total} visibles",
                  "OK" if ok else "FAIL"))
    print("| chequeo | medida | resultado |\n|---|---|---|")
    for f in filas:
        print("| " + " | ".join(f) + " |")
    print(f"E2E {'VERDE' if fallos == 0 else 'ROJO'} fallos={fallos}")
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(dry() if "--dry" in sys.argv else vivo())
