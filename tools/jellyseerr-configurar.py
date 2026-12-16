#!/usr/bin/env python3
"""jellyseerr-configurar.py — conecta Jellyseerr a CiverPlay+Radarr+Sonarr.

Corre en HP One. Lee API keys de config.xml de Radarr/Sonarr y la de
Jellyfin desde ruta local, nunca imprime valores. Escribe settings.json
de Jellyseerr con respaldo previo. Reversión: restaurar respaldo y
reiniciar contenedor civerplay-jellyseerr.
"""
import json
import os
import re
import shutil
import sqlite3
import sys
import urllib.request

CFG = os.path.expanduser("~/jellyseerr/config/settings.json")


def api_key_arr(nombre):
    for ruta in [os.path.expanduser(f"~/civerplay-arr/{nombre}/config.xml"),
                 f"/home/miguel/.config/{nombre}/config.xml"]:
        if os.path.exists(ruta):
            m = re.search(r"<ApiKey>([^<]+)</ApiKey>", open(ruta).read())
            if m:
                return m.group(1)
    # contenedor: leer via docker exec
    import subprocess
    salida = subprocess.run(
        ["sudo", "-n", "docker", "exec", f"civerplay-{nombre}",
         "cat", "/config/config.xml"], capture_output=True, text=True)
    m = re.search(r"<ApiKey>([^<]+)</ApiKey>", salida.stdout)
    return m.group(1) if m else None


def main():
    radarr_key = api_key_arr("radarr")
    sonarr_key = api_key_arr("sonarr")
    print("radarr key presente:", bool(radarr_key))
    print("sonarr key presente:", bool(sonarr_key))
    if not (radarr_key and sonarr_key):
        sys.exit("faltan api keys arr")
    if os.path.exists(CFG):
        shutil.copy(CFG, CFG + ".bak-20261215")
        s = json.load(open(CFG))
    else:
        s = {}
    s.setdefault("main", {}).update({
        "apiKey": s.get("main", {}).get("apiKey", ""),
        "applicationTitle": "CiverPlay Pedidos",
        "applicationUrl": "https://jellyseerr-hp.inea.mx",
        "trustProxy": True,
        "mediaServerType": 2,
        "localLogin": True,
        "mediaServerLogin": True,
    })
    import subprocess as _sp
    _sal = _sp.run(["ssh", "-o", "BatchMode=yes", "Usuario@192.168.1.86",
                    "python -c \"import sqlite3;db=sqlite3.connect(r'D:\\civer_media\\data\\data\\jellyfin.db');print(db.execute('select AccessToken from ApiKeys limit 1').fetchone()[0])\""],
                   capture_output=True, text=True, timeout=60)
    jellyfin_key = _sal.stdout.strip().splitlines()[-1] if _sal.stdout.strip() else ""
    print("jellyfin key presente:", bool(jellyfin_key))
    s["jellyfin"] = {
        "apiKey": jellyfin_key,
        "serverId": "7752a01bf622422ca345a4e9c6fc4ceb",
        "name": "CiverPlay",
        "ip": "192.168.1.86",
        "port": 8096,
        "useSsl": False,
        "urlBase": "",
        "externalHostname": "https://civerplay.inea.mx",
        "libraries": [],
    }
    s["radarr"] = [{
        "id": 0, "name": "Radarr HP One", "hostname": "192.168.1.134",
        "port": 7878, "apiKey": radarr_key, "useSsl": False,
        "baseUrl": "", "activeProfileId": 1, "activeProfileName": "Any",
        "activeDirectory": "/movies", "is4k": False,
        "minimumAvailability": "released", "tags": [],
        "isDefault": True, "externalUrl": "https://radarr-hp.inea.mx",
        "syncEnabled": True, "preventSearch": False,
    }]
    s["sonarr"] = [{
        "id": 0, "name": "Sonarr HP One", "hostname": "192.168.1.134",
        "port": 8989, "apiKey": sonarr_key, "useSsl": False,
        "baseUrl": "", "activeProfileId": 1, "activeProfileName": "Any",
        "activeDirectory": "/series", "activeAnimeProfileId": 1,
        "activeAnimeDirectory": "/series", "tags": [],
        "animeTags": [], "is4k": False, "isDefault": True,
        "enableSeasonFolders": True,
        "externalUrl": "https://sonarr-hp.inea.mx",
        "syncEnabled": True, "preventSearch": False,
    }]
    s["public"] = {"initialized": True}
    s.setdefault("network", {})["trustProxy"] = True
    os.makedirs(os.path.dirname(CFG), exist_ok=True)
    json.dump(s, open(CFG, "w"), indent=2)
    print("settings.json escrito, respaldo .bak-20261215 si existia")


if __name__ == "__main__":
    main()
