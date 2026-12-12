#!/usr/bin/env python3
"""instalar-ffmpeg.py — extrae ffmpeg/ffprobe y apunta Jellyfin a ellos."""
import json
import os
import sqlite3
import urllib.request
import zipfile

DEST = r"D:\Jellyfin\ffmpeg"
z = zipfile.ZipFile(os.path.join(DEST, "ffmpeg.zip"))
for nombre in z.namelist():
    if nombre.endswith(("/bin/ffmpeg.exe", "/bin/ffprobe.exe")):
        destino = os.path.join(DEST, os.path.basename(nombre))
        with z.open(nombre) as src, open(destino, "wb") as out:
            out.write(src.read())
        print("extraido", destino, os.path.getsize(destino))

bat = r"D:\Jellyfin\iniciar-jellyfin.bat"
s = open(bat).read()
if "Jellyfin\\ffmpeg" not in s:
    s = s.replace("@echo off",
                  "@echo off\nset PATH=D:\\Jellyfin\\ffmpeg;%PATH%", 1)
    open(bat, "w").write(s)
    print("bat actualizado con PATH ffmpeg")
print(open(bat).read()[:200])

db = sqlite3.connect(r"D:\civer_media\data\data\jellyfin.db")
token = db.execute("select AccessToken from ApiKeys limit 1").fetchone()[0]
cab = {"Authorization": f'MediaBrowser Token="{token}"',
       "Content-Type": "application/json"}
req = urllib.request.Request("http://127.0.0.1:8096/System/Configuration/encoding",
                             headers=cab)
cfg = json.loads(urllib.request.urlopen(req, timeout=30).read())
print("antes EncoderAppPath:", cfg.get("EncoderAppPath"))
cfg["EncoderAppPath"] = os.path.join(DEST, "ffmpeg.exe")
req = urllib.request.Request("http://127.0.0.1:8096/System/Configuration/encoding",
                             data=json.dumps(cfg).encode(), headers=cab,
                             method="POST")
try:
    print("POST encoding:", urllib.request.urlopen(req, timeout=30).status)
except urllib.error.HTTPError as e:
    print("POST encoding error:", e.code, e.read().decode()[:500])
req = urllib.request.Request("http://127.0.0.1:8096/System/Configuration/encoding",
                             headers=cab)
cfg2 = json.loads(urllib.request.urlopen(req, timeout=30).read())
print("despues EncoderAppPath:", cfg2.get("EncoderAppPath"))
