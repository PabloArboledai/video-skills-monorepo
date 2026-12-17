#!/usr/bin/env python3
"""Verifica idioma en CiverPlay (corre en Lenovo, API key de DB local).

Escaneo dirigido + MediaStreams: audio y subtítulos por título.
Regla: listo solo con audio en español.
"""
import json
import sqlite3
import time
import urllib.parse
import urllib.request

DB = r"D:\civer_media\data\data\jellyfin.db"
BASE = "http://127.0.0.1:8096"
RUTA = r"F:\Peliculas\Night of the Living Dead (1968)"

con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
key = con.execute("SELECT AccessToken FROM ApiKeys LIMIT 1").fetchone()[0]
H = {"Authorization": f'MediaBrowser Token="{key}"',
     "Content-Type": "application/json"}


def req(path, method="GET", body=None):
    r = urllib.request.Request(
        BASE + path, data=json.dumps(body).encode() if body else None,
        headers=H, method=method)
    with urllib.request.urlopen(r, timeout=60) as x:
        return x.status, x.read()


st, _ = req("/Library/Media/Updated", "POST",
            {"Updates": [{"Path": RUTA, "UpdateType": "Created"}]})
print(f"escaneo dirigido: HTTP {st}")
for intento in range(18):
    q = urllib.parse.quote("Night of the Living Dead")
    _, body = req(f"/Items?Recursive=true&SearchTerm={q}"
                  "&IncludeItemTypes=Movie&Fields=Path,MediaStreams"
                  "&Limit=20")
    items = [i for i in json.loads(body).get("Items", [])
             if (i.get("Path") or "").startswith(r"F:\Peliculas\Night")]
    if items and any(s.get("Type") == "Subtitle"
                     for s in items[0].get("MediaStreams", [])):
        break
    time.sleep(10)
for it in items:
    streams = [(s.get("Type"), s.get("Language"), s.get("Codec"))
               for s in it.get("MediaStreams", [])]
    audio_es = any(t == "Audio" and (lang or "").startswith("es")
                   for t, lang, _ in streams)
    print(json.dumps({"titulo": it.get("Name"), "path": it.get("Path"),
                      "streams": streams, "audio_espanol": audio_es,
                      "listo": audio_es,
                      "estado": "listo" if audio_es else
                      "NO LISTO: sin audio en español"},
                     ensure_ascii=False))
