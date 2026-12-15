#!/usr/bin/env python3
"""plataformas-e2e.py — E2E importar -> biblioteca local -> escaneo -> play.

Corre en Lenovo. Genera un video PROPIO (testsrc+sine, sin copyright),
lo importa a F:\\Peliculas como haría Radarr, dispara escaneo inmediato
Jellyfin (/Library/Media/Updated), verifica que aparece y que el stream
responde 206. --limpiar revierte (borra carpeta de prueba + reescaneo).
API key: de la DB local en runtime, nunca se imprime.
"""
import argparse
import json
import os
import shutil
import sqlite3
import subprocess
import time
import urllib.request

BASE = "http://127.0.0.1:8096"
CARPETA = r"F:\Peliculas\Prueba Automatizacion CiverPlay (2026)"
ARCHIVO = os.path.join(CARPETA, "Prueba Automatizacion CiverPlay (2026).mp4")
FFMPEG = r"D:\Jellyfin\ffmpeg\ffmpeg.exe"


def token_db():
    db = sqlite3.connect(r"D:\civer_media\data\data\jellyfin.db")
    return db.execute("select AccessToken from ApiKeys limit 1").fetchone()[0]


def api(ruta, token, datos=None):
    cab = {"Authorization": f'MediaBrowser Token="{token}"',
           "Content-Type": "application/json"}
    req = urllib.request.Request(BASE + ruta, headers=cab,
                                 data=json.dumps(datos).encode() if datos else None,
                                 method="POST" if datos is not None else "GET")
    with urllib.request.urlopen(req, timeout=180) as r:
        cuerpo = r.read()
        return r.status, json.loads(cuerpo) if cuerpo else None


def escanear(token):
    estado, _ = api("/Library/Media/Updated", token,
                    {"Updates": [{"Path": CARPETA, "UpdateType": "Created"}]})
    print("escaneo inmediato POST /Library/Media/Updated:", estado)


def buscar(token):
    _, datos = api("/Search/Hints?SearchTerm=Prueba%20Automatizacion"
                   "%20CiverPlay&IncludeItemTypes=Movie&Limit=5", token)
    return (datos or {}).get("SearchHints", [])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limpiar", action="store_true")
    args = ap.parse_args()
    token = token_db()
    if args.limpiar:
        shutil.rmtree(CARPETA, ignore_errors=True)
        escanear(token)
        print("revertido: carpeta de prueba borrada")
        return 0
    os.makedirs(CARPETA, exist_ok=True)
    if not os.path.exists(ARCHIVO):
        subprocess.run([FFMPEG, "-y", "-f", "lavfi",
                        "-i", "testsrc=duration=10:size=1280x720:rate=25",
                        "-f", "lavfi", "-i", "sine=frequency=440:duration=10",
                        "-c:v", "libx264", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-shortest", ARCHIVO],
                       check=True, capture_output=True)
    print("importado:", ARCHIVO, os.path.getsize(ARCHIVO), "bytes")
    escanear(token)
    item = None
    for intento in range(18):
        time.sleep(10)
        items = buscar(token)
        if items:
            item = items[0]
            break
        print(f"esperando indexacion intento {intento + 1}")
    if not item:
        print("FAIL no aparecio en biblioteca tras 180 s")
        return 1
    print("en biblioteca:", item.get("Name"), item.get("ItemId") or item.get("Id"))
    item_id = item.get("ItemId") or item.get("Id")
    req = urllib.request.Request(
        f"{BASE}/Videos/{item_id}/stream.mp4?Static=true",
        headers={"Authorization": f'MediaBrowser Token="{token}"',
                 "Range": "bytes=0-1048575"})
    with urllib.request.urlopen(req, timeout=30) as r:
        print("play stream HTTP:", r.status, "bytes leidos:", len(r.read()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
