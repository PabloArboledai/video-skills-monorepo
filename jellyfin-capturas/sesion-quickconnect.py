#!/usr/bin/env python3
"""sesion-quickconnect.py — sesión web real sin contraseña.

Cadena: API key local (DB) -> QuickConnect Initiate -> Authorize con
la key -> AuthenticateWithQuickConnect -> AccessToken de usuario.
Imprime solo pasos OK/error; ningún valor sale del proceso.

Uso (en Lenovo): python sesion-quickconnect.py --db D:\\civer_media\\data\\data\\jellyfin.db
"""
import argparse
import json
import sqlite3
import sys
import urllib.request

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

CABECERA = ('MediaBrowser Client="CiverPlay Capturas", Device="headless", '
            'DeviceId="capturas-qc", Version="1.0"')


def llamar(base, ruta, token=None, datos=None):
    req = urllib.request.Request(base + ruta,
                                 method="POST" if datos is not None else "GET")
    if datos is not None:
        req.data = json.dumps(datos).encode()
        req.add_header("Content-Type", "application/json")
    req.add_header("X-Emby-Authorization", CABECERA)
    if token:
        req.add_header("Authorization", f'MediaBrowser Token="{token}"')
    with urllib.request.urlopen(req, timeout=60) as r:
        cuerpo = r.read()
        return r.status, json.loads(cuerpo) if cuerpo else {}


def sesion_desde_db(base, ruta_db):
    con = sqlite3.connect(f"file:{ruta_db}?mode=ro", uri=True)
    try:
        token = con.execute(
            "SELECT AccessToken FROM ApiKeys WHERE AccessToken IS NOT NULL "
            "LIMIT 1").fetchone()[0]
    finally:
        con.close()
    _, qc = llamar(base, "/QuickConnect/Initiate", datos={})
    print("QuickConnect Initiate: OK, codigo presente:", bool(qc.get("Code")))
    codigo, secreto = qc["Code"], qc["Secret"]
    estado, _ = llamar(base, f"/QuickConnect/Authorize?code={codigo}",
                       token=token, datos={})
    print("QuickConnect Authorize con API key:", estado)
    _, auth = llamar(base, "/Users/AuthenticateWithQuickConnect",
                     datos={"Secret": secreto})
    print("AuthenticateWithQuickConnect: OK, usuario:",
          (auth.get("User") or {}).get("Name"),
          "| AccessToken presente:", bool(auth.get("AccessToken")))
    return {"token": auth["AccessToken"], "user_id": auth["User"]["Id"],
            "server_id": auth.get("ServerId", "")}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True)
    ap.add_argument("--base-url", default="http://127.0.0.1:8096")
    args = ap.parse_args()
    sesion_desde_db(args.base_url, args.db)
    print("SESION QC OK (valores nunca impresos)")
