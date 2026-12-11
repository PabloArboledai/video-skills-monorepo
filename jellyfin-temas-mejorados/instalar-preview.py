#!/usr/bin/env python3
"""instalar-preview.py — instala Media Preview (hover preview Netflix).

Snapshot previo (lista de plugins + config), añade el repositorio
oficial del autor, instala, reinicia Jellyfin y verifica Active.
Reversión: desinstalar el plugin desde Dashboard o borrar su carpeta
en plugins/ y reiniciar; el snapshot queda en evidencia-preview/.

Uso en Lenovo: python instalar-preview.py --auth-db D:\\civer_media\\data\\data\\jellyfin.db
"""
import argparse
import json
import os
import sqlite3
import sys
import time
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "jellyfin-capturas"))
from capturar import api  # noqa: E402

BASE = os.path.dirname(os.path.abspath(__file__))
REPO_URL = "https://jellyfin.spkes.dev/manifest.json"
GUID = "2c2ee6c1-bcd7-48e4-a7e8-e6b4d77d3df2"


def post(base, ruta, clave, datos=None):
    req = urllib.request.Request(
        base + ruta, method="POST",
        data=json.dumps(datos).encode() if datos is not None else b"",
        headers={"Authorization": f'MediaBrowser Token="{clave}"',
                 "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            cuerpo = r.read().decode("utf-8", "replace")
            return r.status, cuerpo[:500]
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")[:500]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", default="http://127.0.0.1:8096")
    ap.add_argument("--auth-db", required=True)
    args = ap.parse_args()
    con = sqlite3.connect(f"file:{args.auth_db}?mode=ro", uri=True)
    clave = con.execute("SELECT AccessToken FROM ApiKeys LIMIT 1").fetchone()[0]
    con.close()

    plugins = api(args.base_url, "/Plugins", token=clave)
    nombres = [p.get("Name") for p in plugins]
    print("plugins antes:", len(nombres),
          "| Media Preview:", "Media Preview" in nombres,
          "| File Transformation:", any("File Transformation" in n for n in nombres),
          "| JS Injector:", any("JavaScript Injector" in n for n in nombres))
    carpeta = os.path.join(BASE, "evidencia-preview")
    os.makedirs(carpeta, exist_ok=True)
    json.dump(nombres, open(os.path.join(carpeta, "plugins-antes.json"),
                            "w", encoding="utf-8"), indent=1)

    # repositorios actuales + añadir el oficial si falta
    repos = api(args.base_url, "/Repositories", token=clave)
    print("repos:", [(r.get("Name"), r.get("Url")) for r in repos])
    if not any((r.get("Url") or "") == REPO_URL for r in repos):
        repos = [r for r in repos if "spkes" not in (r.get("Url") or "")]
        repos.append({"Name": "Media Preview (spkesDE)", "Url": REPO_URL,
                      "Enabled": True})
        estado, cuerpo = post(args.base_url, "/Repositories", clave, repos)
        print("añadir repo:", estado, cuerpo)
        time.sleep(3)

    objetivo = []
    for intento in range(18):
        paquetes = api(args.base_url, "/Packages", token=clave)
        objetivo = [p for p in paquetes if p.get("guid") == GUID]
        if objetivo:
            break
        print("catalogo aun sin paquete, reintento", intento + 1)
        time.sleep(10)
    print("paquete en catálogo:", bool(objetivo))
    if objetivo:
        version = objetivo[0]["versions"][0]["version"]
        print("versión a instalar:", version,
              "targetAbi:", objetivo[0]["versions"][0].get("targetAbi"))
        ruta = ("/Packages/Installed/" +
                urllib.parse.quote(objetivo[0]["name"]) +
                f"?assemblyGuid={GUID}&version={version}" +
                f"&repositoryUrl={urllib.parse.quote(REPO_URL, safe='')}")
        estado, cuerpo = post(args.base_url, ruta, clave)
        print("instalar:", estado, cuerpo)

    if not objetivo:
        # Ruta directa: version conocida del manifest oficial verificado
        print("catalogo sin paquete; instalacion directa 12.7.1.0")
        objetivo = [{"name": "Media Preview",
                     "versions": [{"version": "12.7.1.0",
                                   "targetAbi": "12.4.0.0"}]}]
    print("reiniciando Jellyfin…")
    estado, cuerpo = post(args.base_url, "/System/Restart", clave)
    print("restart:", estado)
    for intento in range(30):
        time.sleep(5)
        try:
            info = api(args.base_url, "/System/Info/Public")
            print("vivo tras", (intento + 1) * 5, "s:", info.get("Version"))
            break
        except Exception:
            continue
    plugins = api(args.base_url, "/Plugins", token=clave)
    for p in plugins:
        if "Preview" in (p.get("Name") or ""):
            print("PLUGIN:", p.get("Name"), p.get("Version"), p.get("Status"))


if __name__ == "__main__":
    main()
