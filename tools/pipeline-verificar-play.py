#!/usr/bin/env python3
"""Verifica play en CiverPlay de los titulos del pipeline de fuentes.
Corre en Lenovo: API key de DB local sin imprimirla. Escaneo dirigido
de las rutas exactas + busqueda por Path + stream parcial 206."""
import json
import sqlite3
import time
import urllib.parse
import urllib.request

DB = r"D:\civer_media\data\data\jellyfin.db"
BASE = "http://127.0.0.1:8096"
RUTAS = [r"F:\Peliculas\Night of the Living Dead (1968)",
         r"I:\Series\The Adventures of Ozzie & Harriet (1952)"]
BUSCAR = [("Night of the Living Dead", r"F:\Peliculas\Night"),
          ("Ozzie", r"I:\Series\The Adventures of Ozzie")]

con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
key = con.execute("SELECT AccessToken FROM ApiKeys LIMIT 1").fetchone()[0]
H = {"Authorization": 'MediaBrowser Token="' + key + '"',
     "Content-Type": "application/json"}


def req(path, method="GET", body=None, headers=None):
    r = urllib.request.Request(
        BASE + path, data=json.dumps(body).encode() if body else None,
        headers={**H, **(headers or {})}, method=method)
    with urllib.request.urlopen(r, timeout=60) as x:
        return x.status, x.read()


for ruta in RUTAS:
    try:
        st, _ = req("/Library/Media/Updated", "POST",
                    {"Updates": [{"Path": ruta, "UpdateType": "Created"}]})
        print(f"escaneo dirigido {ruta}: HTTP {st}")
    except Exception as e:
        print(f"escaneo dirigido {ruta}: fallo {e}")

for termino, prefijo in BUSCAR:
    encontrado = None
    for intento in range(24):
        q = urllib.parse.quote(termino)
        st, body = req(f"/Items?Recursive=true&SearchTerm={q}"
                       "&IncludeItemTypes=Movie,Series,Episode"
                       "&Fields=Path&Limit=50")
        items = json.loads(body).get("Items", [])
        propios = [i for i in items
                   if (i.get("Path") or "").startswith(prefijo)]
        if propios:
            encontrado = propios
            break
        time.sleep(10)
    print(f"== {termino}: {len(encontrado or [])} en biblioteca local")
    for it in encontrado or []:
        print(f"  - {it.get('Name')} ({it.get('ProductionYear')}) "
              f"tipo={it.get('Type')} path={it.get('Path')}")
        if it.get("Type") in ("Movie", "Episode"):
            r = urllib.request.Request(
                f"{BASE}/Videos/{it['Id']}/stream?static=true",
                headers={**H, "Range": "bytes=0-1023"})
            with urllib.request.urlopen(r, timeout=60) as x:
                data = x.read(1024)
                print(f"    PLAY HTTP {x.status}, bytes={len(data)}")
