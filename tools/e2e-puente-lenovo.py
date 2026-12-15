#!/usr/bin/env python3
"""e2e-puente-lenovo.py — escaneo, búsqueda y play 206 del archivo puente."""
import json
import sqlite3
import time
import urllib.request

db = sqlite3.connect(r"D:\civer_media\data\data\jellyfin.db")
token = db.execute("select AccessToken from ApiKeys limit 1").fetchone()[0]
cab = {"Authorization": f'MediaBrowser Token="{token}"'}


def req(ruta, metodo="GET", datos=None, cab_extra=None):
    r = urllib.request.Request("http://127.0.0.1:8096" + ruta,
                               data=datos, method=metodo,
                               headers={**cab, **(cab_extra or {})})
    return urllib.request.urlopen(r, timeout=60)


import json as _j
datos = _j.dumps({"Updates": [{"Path": r"F:\Peliculas\Prueba Puente Automatizacion (2026)", "UpdateType": "Created"}]}).encode()
try:
    print("media-updated", req("/Library/Media/Updated", "POST", datos, {"Content-Type": "application/json"}).status)
except Exception as e:
    print("media-updated error", e)
item = None
for intento in range(30):
    time.sleep(10)
    datos = json.loads(req(
        "/Items?Recursive=true&IncludeItemTypes=Movie"
        "&SearchTerm=Prueba%20Puente%20Automatizacion").read())
    if datos.get("Items"):
        item = datos["Items"][0]
        print("aparecio intento", intento, item["Name"], item["Id"])
        break
    print("esperando indexacion", intento)
if not item:
    raise SystemExit("NO APARECIO")
r = req(f"/Videos/{item['Id']}/stream.mp4?Static=true",
        cab_extra={"Range": "bytes=0-1023"})
print("play status", r.status, "bytes", len(r.read()))
