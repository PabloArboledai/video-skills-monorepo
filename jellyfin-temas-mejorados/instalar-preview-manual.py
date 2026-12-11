#!/usr/bin/env python3
"""instalar-preview-manual.py — Media Preview desde el zip oficial.

El catálogo de paquetes no lista el repo spkes de forma estable
(verificado 2026-12-11); ruta directa: descargar el zip del release
oficial, verificar md5 contra el manifest, extraer en plugins/,
reiniciar y verificar Active. Reversión: borrar la carpeta del
plugin y reiniciar.
"""
import argparse
import hashlib
import os
import sqlite3
import sys
import time
import urllib.request
import zipfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "jellyfin-capturas"))
from capturar import api  # noqa: E402

def post(base, ruta, clave):
    req = urllib.request.Request(
        base + ruta, method="POST", data=b"",
        headers={"Authorization": f'MediaBrowser Token="{clave}"'})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, ""
    except Exception as e:
        return getattr(e, "code", 0), str(e)


URL = ("https://github.com/spkesDE/jellyfin-media-preview-plugin/"
       "releases/download/v12.7.1.0/MediaPreview.zip")
MD5 = "cbea18c7fbdddd65700d6fa140e008ef"
DESTINO = r"D:\civer_media\data\plugins\Media Preview_12.7.1.0"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", default="http://127.0.0.1:8096")
    ap.add_argument("--auth-db", required=True)
    args = ap.parse_args()
    con = sqlite3.connect(f"file:{args.auth_db}?mode=ro", uri=True)
    clave = con.execute("SELECT AccessToken FROM ApiKeys LIMIT 1").fetchone()[0]
    con.close()

    zip_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "evidencia-preview", "MediaPreview.zip")
    os.makedirs(os.path.dirname(zip_path), exist_ok=True)
    urllib.request.urlretrieve(URL, zip_path)
    md5 = hashlib.md5(open(zip_path, "rb").read()).hexdigest()
    print("md5:", md5, "esperado:", MD5, "OK" if md5 == MD5 else "NO COINCIDE")
    if md5 != MD5:
        return
    os.makedirs(DESTINO, exist_ok=True)
    with zipfile.ZipFile(zip_path) as z:
        print("archivos:", z.namelist())
        z.extractall(DESTINO)
    print("extraido en", DESTINO)
    estado, _ = post(args.base_url, "/System/Restart", clave)
    print("restart:", estado)
    for intento in range(30):
        time.sleep(5)
        try:
            info = api(args.base_url, "/System/Info/Public")
            if info.get("Version"):
                print("vivo tras", (intento + 1) * 5, "s:", info["Version"])
                break
        except Exception:
            continue
    time.sleep(10)
    plugins = api(args.base_url, "/Plugins", token=clave)
    print("plugins:", len(plugins))
    for p in plugins:
        if "Preview" in (p.get("Name") or ""):
            print("PLUGIN:", p.get("Name"), p.get("Version"), p.get("Status"))


if __name__ == "__main__":
    main()
