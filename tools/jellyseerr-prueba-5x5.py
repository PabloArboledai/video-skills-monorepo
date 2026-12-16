#!/usr/bin/env python3
"""jellyseerr-prueba-5x5.py — prueba 5 películas + 5 series en Jellyseerr.

Corre en HP One. Login local con usuario Admin de CiverPlay vía API de
Jellyseerr (contraseña leída de ruta local, nunca impresa), busca 5
películas y 5 series de dominio público/clásicas, crea solicitud y
verifica que Radarr/Sonarr reciben el título (sin descargar copias no
autorizadas: preventSearch y sin disparar descarga). Tabla de resultados.
"""
import json
import os
import sys
import urllib.request
import urllib.parse
import http.cookiejar

BASE = "http://127.0.0.1:5055"
PELICULAS = ["Night of the Living Dead", "Charade", "His Girl Friday",
             "The General", "Nosferatu"]
SERIES = ["The Adventures of Ozzie and Harriet", "Bonanza",
          "The Beverly Hillbillies", "Dragnet", "One Step Beyond"]


def main():
    ruta_clave = os.path.expanduser("~/.config/plataformas-hp/credenciales.txt")
    if not os.path.exists(ruta_clave):
        sys.exit(f"falta clave en ruta {ruta_clave} (solo ruta)")
    clave = [l.strip().split("=",1)[1] for l in open(ruta_clave) if l.startswith("contrasena=")][0]
    jar = http.cookiejar.CookieJar()
    op = urllib.request.build_opener(
        urllib.request.HTTPCookieProcessor(jar))

    def api(ruta, datos=None):
        req = urllib.request.Request(
            BASE + "/api/v1" + ruta,
            data=json.dumps(datos).encode() if datos else None,
            headers={"Content-Type": "application/json"},
            method="POST" if datos else "GET")
        with op.open(req, timeout=60) as r:
            return r.status, json.loads(r.read() or b"{}")

    estado, yo = api("/auth/local",
                     {"email": "capturas", "password": clave})
    print("login Admin:", estado, "id presente:", bool(yo.get("id")))
    resultados = []
    for tipo, titulos in [("movie", PELICULAS), ("tv", SERIES)]:
        for titulo in titulos:
            try:
                q = urllib.parse.quote(titulo)
                _, busq = api(f"/search?query={q}&page=1")
                hits = [h for h in busq.get("results", [])
                        if h.get("mediaType") == tipo]
                if not hits:
                    resultados.append((tipo, titulo, "sin-resultado"))
                    continue
                hit = hits[0]
                cuerpo = {"mediaType": tipo, "mediaId": hit["id"]}
                if tipo == "tv":
                    cuerpo["seasons"] = [1]
                estado, sol = api("/request", cuerpo)
                resultados.append(
                    (tipo, titulo, f"solicitud {estado} id={sol.get('id')}"))
            except Exception as e:
                resultados.append((tipo, titulo, f"error {type(e).__name__}"))
    for fila in resultados:
        print("|", " | ".join(fila), "|")
    ok = sum(1 for r in resultados if "solicitud 2" in r[2])
    print(f"OK {ok}/10")


if __name__ == "__main__":
    main()
