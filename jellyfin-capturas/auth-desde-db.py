#!/usr/bin/env python3
"""auth-desde-db.py — sesión de captura desde la DB local de Jellyfin.

Lee una API key existente de jellyfin.db (solo en Lenovo, el valor
nunca sale del proceso ni se imprime) y verifica que sirve para la
API y para inyectar sesión en el cliente web. Imprime solo conteos,
nombres de key y OK/error.

Uso (en Lenovo):
  python auth-desde-db.py --db D:\\civer_media\\data\\jellyfin.db
"""
import argparse
import json
import sqlite3
import sys
import urllib.request

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def leer_key(ruta_db):
    con = sqlite3.connect(f"file:{ruta_db}?mode=ro", uri=True)
    try:
        tablas = [r[0] for r in con.execute(
            "SELECT name FROM sqlite_master WHERE type='table'")]
        candidatas = [t for t in tablas if "api" in t.lower() and "key" in t.lower()]
        print("tablas api-keys:", candidatas)
        for t in candidatas:
            cols = [r[1] for r in con.execute(f"PRAGMA table_info({t})")]
            print(t, "columnas:", cols)
            filas = con.execute(f"SELECT * FROM {t}").fetchall()
            print(t, "filas:", len(filas))
            for fila in filas:
                d = dict(zip(cols, fila))
                nombre = d.get("Name") or d.get("name") or "?"
                token = d.get("AccessToken") or d.get("accessToken") or ""
                print(" key:", nombre, "| token presente:", bool(token),
                      "| largo:", len(str(token)))
                if token:
                    return str(token)
    finally:
        con.close()
    return None


def probar(base, token):
    req = urllib.request.Request(base + "/Users")
    req.add_header("Authorization", f'MediaBrowser Token="{token}"')
    with urllib.request.urlopen(req, timeout=20) as r:
        usuarios = json.load(r)
    print("GET /Users con API key: OK,", len(usuarios), "usuarios")
    for u in usuarios:
        print(" usuario:", u.get("Name"), "| admin:",
              (u.get("Policy") or {}).get("IsAdministrator"))
    return usuarios


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True)
    ap.add_argument("--base-url", default="http://127.0.0.1:8096")
    args = ap.parse_args()
    token = leer_key(args.db)
    if not token:
        print("SIN API KEY en la DB")
        sys.exit(1)
    probar(args.base_url, token)
    print("AUTH OK (valor nunca impreso)")
