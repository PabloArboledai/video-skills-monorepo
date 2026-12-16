#!/usr/bin/env python3
"""jellyseerr-bootstrap.py — setup Jellyseerr por API en HP One.

Usuario Jellyfin dedicado capturas (admin oculto): resetea su clave con
API key leída de la DB de Lenovo por SSH, guarda la clave nueva en
~/.config/civerplay/jellyseerr-clave (600, nunca impresa), autentica
Jellyseerr contra CiverPlay, habilita bibliotecas, inicializa y conecta
Radarr/Sonarr por API. Reversible: borrar contenedor/config.
"""
import http.cookiejar
import json
import os
import re
import secrets
import subprocess
import urllib.request

BASE = "http://127.0.0.1:5055/api/v1"
JF = "http://192.168.1.86:8096"
RUTA_CLAVE = os.path.expanduser("~/.config/civerplay/jellyseerr-clave")


def clave_jellyfin_api():
    sal = subprocess.run(
        ["ssh", "-o", "BatchMode=yes", "Usuario@192.168.1.86",
         "python -c \"import sqlite3;db=sqlite3.connect("
         "r'D:\\civer_media\\data\\data\\jellyfin.db');"
         "print(db.execute('select AccessToken from ApiKeys limit 1')"
         ".fetchone()[0])\""],
        capture_output=True, text=True, timeout=60)
    lineas = [l.strip() for l in sal.stdout.splitlines() if l.strip()]
    return lineas[-1] if lineas else ""


def api_arr(nombre):
    sal = subprocess.run(
        ["sudo", "-n", "docker", "exec", f"civerplay-{nombre}",
         "cat", "/config/config.xml"], capture_output=True, text=True)
    m = re.search(r"<ApiKey>([^<]+)</ApiKey>", sal.stdout)
    return m.group(1) if m else None


def main():
    token = clave_jellyfin_api()
    print("jellyfin api key presente:", bool(token))
    cab = {"Authorization": f'MediaBrowser Token="{token}"',
           "Content-Type": "application/json"}

    def jf(ruta, datos=None):
        req = urllib.request.Request(
            JF + ruta, data=json.dumps(datos).encode() if datos else None,
            headers=cab, method="POST" if datos else "GET")
        for intento in range(5):
            try:
                with urllib.request.urlopen(req, timeout=60) as r:
                    cuerpo = r.read()
                    return r.status, json.loads(cuerpo) if cuerpo else {}
            except Exception as e:
                print("jellyfin reintento", intento, type(e).__name__,
                      flush=True)
                import time; time.sleep(10)
        raise RuntimeError("jellyfin no responde")

    _, usuarios = jf("/Users")
    cap = next(u for u in usuarios if u["Name"] == "capturas")
    clave = secrets.token_urlsafe(24)
    estado, _ = jf(f"/Users/{cap['Id']}/Password",
                   {"NewPw": clave, "ResetPassword": False})
    print("reset clave capturas:", estado)
    os.makedirs(os.path.dirname(RUTA_CLAVE), exist_ok=True)
    with open(RUTA_CLAVE, "w") as f:
        f.write(clave)
    os.chmod(RUTA_CLAVE, 0o600)

    jar = http.cookiejar.CookieJar()
    op = urllib.request.build_opener(
        urllib.request.HTTPCookieProcessor(jar))

    def api(ruta, datos=None):
        req = urllib.request.Request(
            BASE + ruta, data=json.dumps(datos).encode() if datos else None,
            headers={"Content-Type": "application/json"},
            method="POST" if datos else "GET")
        try:
            with op.open(req, timeout=120) as r:
                cuerpo = r.read()
                return r.status, json.loads(cuerpo) if cuerpo else {}
        except urllib.error.HTTPError as e:
            return e.code, {"error": e.read().decode()[:300]}

    estado, yo = api("/auth/jellyfin", {
        "username": "capturas", "password": clave,
        "hostname": "192.168.1.86", "port": 8096, "useSsl": False,
        "urlBase": "", "serverType": 2})
    print("auth jellyfin:", estado, "id:", bool(yo.get("id")),
          yo.get("error", ""))
    estado, libs = api("/settings/jellyfin/library?sync=true")
    print("sync bibliotecas:", estado,
          len(libs) if isinstance(libs, list) else libs)
    if isinstance(libs, list) and libs:
        ids = ",".join(str(l["id"]) for l in libs)
        estado, _ = api(f"/settings/jellyfin/library?enable={ids}")
        print("habilitar bibliotecas:", estado, len(libs))
    estado, ini = api("/settings/initialize", {})
    print("initialize:", estado, ini)
    estado, _ = api("/settings/main", {
        "applicationTitle": "CiverPlay Pedidos",
        "applicationUrl": "https://jellyseerr-hp.inea.mx",
        "locale": "es"})
    print("settings main:", estado)
    for nombre, puerto, carpeta in [("radarr", 7878, "/movies"),
                                    ("sonarr", 8989, "/series")]:
        cuerpo = {"name": f"{nombre.capitalize()} HP One",
                  "hostname": "192.168.1.134", "port": puerto,
                  "apiKey": api_arr(nombre), "useSsl": False,
                  "baseUrl": "", "activeProfileId": 1,
                  "activeDirectory": carpeta, "is4k": False,
                  "isDefault": True, "syncEnabled": True,
                  "preventSearch": True,
                  "externalUrl": f"https://{nombre}-hp.inea.mx"}
        if nombre == "radarr":
            cuerpo["minimumAvailability"] = "released"
        else:
            cuerpo.update({"activeAnimeProfileId": 1,
                           "activeAnimeDirectory": carpeta,
                           "enableSeasonFolders": True})
        estado, res = api(f"/settings/{nombre}", cuerpo)
        print(f"conectar {nombre}:", estado,
              res.get("error", "") if isinstance(res, dict) else "")


if __name__ == "__main__":
    main()
