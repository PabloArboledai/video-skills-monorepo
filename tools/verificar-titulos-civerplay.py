#!/usr/bin/env python3
"""Verifica en vivo si titulos estan en CiverPlay y reproducen (206).
Corre en Lenovo: lee API key de la DB local sin imprimirla."""
import json, sqlite3, sys, urllib.parse, urllib.request

DB = r"D:\civer_media\data\data\jellyfin.db"
BASE = "http://127.0.0.1:8096"
TITULOS = sys.argv[1:] or ["El club de la lucha", "Fight Club", "El mentalista", "The Mentalist"]

con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
row = con.execute("SELECT AccessToken FROM ApiKeys LIMIT 1").fetchone()
key = row[0]
H = {"Authorization": f'MediaBrowser Token="{key}"'}

def get(path):
    req = urllib.request.Request(BASE + path, headers=H)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, r.read()

for t in TITULOS:
    q = urllib.parse.quote(t)
    st, body = get(f"/Items?Recursive=true&SearchTerm={q}&IncludeItemTypes=Movie,Series,Episode&Fields=Path,MediaSources&Limit=10")
    items = json.loads(body).get("Items", [])
    print(f"== {t}: HTTP {st}, {len(items)} resultados")
    for it in items:
        print(f"  - {it.get('Name')} ({it.get('ProductionYear')}) tipo={it.get('Type')} id={it.get('Id')} path={it.get('Path')}")
        # play check: stream parcial
        try:
            req = urllib.request.Request(f"{BASE}/Videos/{it['Id']}/stream?static=true", headers={**H, "Range": "bytes=0-1023"})
            with urllib.request.urlopen(req, timeout=30) as r:
                data = r.read(1024)
                print(f"    PLAY HTTP {r.status}, bytes={len(data)}")
        except Exception as e:
            print(f"    PLAY fallo: {e}")
