#!/usr/bin/env python3
"""plataformas-chequeo.py — chequeo automatización Radarr/Sonarr/qBittorrent/Jellyfin.

Corre en HP One (lee API keys de config.xml en runtime, nunca las imprime)
o en cualquier nodo con variables RADARR_API_KEY/SONARR_API_KEY/JELLYFIN_API_KEY.
Solo lectura salvo --configurar (snapshot previo, reversible).
Fuentes: solo legítimas/propias/dominio público; no configura indexers.
"""
import argparse
import json
import os
import re
import sys
import urllib.request

ARR = {
    "radarr": ("http://127.0.0.1:7878", "/home/miguel/civerplay-arr/config/radarr/config.xml"),
    "sonarr": ("http://127.0.0.1:8989", "/home/miguel/civerplay-arr/config/sonarr/config.xml"),
}


def api_key(nombre, ruta_config):
    env = os.environ.get(f"{nombre.upper()}_API_KEY")
    if env:
        return env
    try:
        texto = open(ruta_config, encoding="utf-8", errors="replace").read()
        m = re.search(r"<ApiKey>([^<]+)</ApiKey>", texto)
        return m.group(1) if m else None
    except OSError:
        return None


def get(base, ruta, key):
    req = urllib.request.Request(base + ruta, headers={"X-Api-Key": key})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jellyfin-url", default="http://192.168.1.86:8096")
    args = ap.parse_args()
    salida = {}
    for nombre, (base, cfg) in ARR.items():
        key = api_key(nombre, cfg)
        if not key:
            salida[nombre] = {"error": "sin api key (ruta config no legible)"}
            continue
        try:
            salida[nombre] = {
                "version": get(base, "/api/v3/system/status", key).get("version"),
                "rootfolders": [{"path": r.get("path"), "accessible": r.get("accessible"),
                                 "freeSpace": r.get("freeSpace")}
                                for r in get(base, "/api/v3/rootfolder", key)],
                "downloadclients": [{"name": d.get("name"), "enable": d.get("enable"),
                                     "protocol": d.get("protocol")}
                                    for d in get(base, "/api/v3/downloadclient", key)],
                "notifications": [{"name": n.get("name"), "implementation": n.get("implementation"),
                                   "onDownload": n.get("onDownload"), "onUpgrade": n.get("onUpgrade")}
                                  for n in get(base, "/api/v3/notification", key)],
                "remotepathmappings": [{"host": m.get("host"), "remotePath": m.get("remotePath"),
                                        "localPath": m.get("localPath")}
                                       for m in get(base, "/api/v3/remotepathmapping", key)],
            }
        except Exception as e:  # noqa: BLE001
            salida[nombre] = {"error": f"{type(e).__name__}: {e}"}
    # qBittorrent WebUI sin credenciales en repo: solo viveza HTTP
    try:
        req = urllib.request.Request("http://127.0.0.1:8080/api/v2/app/version")
        with urllib.request.urlopen(req, timeout=10) as r:
            salida["qbittorrent"] = {"http": r.status}
    except Exception as e:  # noqa: BLE001
        salida["qbittorrent"] = {"http_error": str(e)[:120]}
    try:
        req = urllib.request.Request(args.jellyfin_url + "/System/Info/Public")
        with urllib.request.urlopen(req, timeout=15) as r:
            info = json.loads(r.read().decode())
            salida["jellyfin"] = {"server": info.get("ServerName"),
                                  "version": info.get("Version")}
    except Exception as e:  # noqa: BLE001
        salida["jellyfin"] = {"error": str(e)[:160]}
    print(json.dumps(salida, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
