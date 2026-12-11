#!/usr/bin/env python3
"""verificar-tema.py — qué tema y plugins de apariencia hay hoy.

Lee Branding y la lista de plugins con la API key local de la DB
(el valor nunca se imprime). Uso en Lenovo:
  python verificar-tema.py --auth-db D:\\civer_media\\data\\data\\jellyfin.db
"""
import argparse
import os
import sqlite3
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "jellyfin-capturas"))
from capturar import api  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--base-url", default="http://127.0.0.1:8096")
ap.add_argument("--auth-db", required=True)
args = ap.parse_args()

con = sqlite3.connect(f"file:{args.auth_db}?mode=ro", uri=True)
fila = con.execute("SELECT AccessToken FROM ApiKeys LIMIT 1").fetchone()
con.close()
clave = fila[0]

branding = api(args.base_url, "/Branding/Configuration")
css = branding.get("CustomCss") or ""
print("CustomCss bytes:", len(css.encode()))
for linea in css.splitlines()[:12]:
    print("CSS>", linea[:160])
print("SplashscreenEnabled:", branding.get("SplashscreenEnabled"))

plugins = api(args.base_url, "/Plugins", token=clave)
print("Plugins instalados:", len(plugins))
for p in plugins:
    print("-", p.get("Name"), p.get("Version"), p.get("Status"))
