#!/usr/bin/env python3
"""configurar-preview.py — fragmento de la película al hover, estilo Netflix.

Snapshot de la config actual, aplica valores de Rubén (fragmento de la
película misma, retardo, inicio %, duración, mute, teclado/TV, touch,
detalle) y verifica leyendo de vuelta. Todo ajustable luego en
Dashboard -> Plugins -> Media Preview o por usuario en su Settings.
"""
import argparse
import json
import os
import sqlite3
import sys
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "jellyfin-capturas"))
from capturar import api  # noqa: E402

GUID = "2c2ee6c1-bcd7-48e4-a7e8-e6b4d77d3df2"
VALORES = {
    "Enabled": True,
    "PreviewSource": "direct-play",
    "HoverDelayMs": 1000,
    "DirectPlayPreviewEnabled": True,
    "DirectPlayStartPercent": 20,
    "DirectPlayPreviewDurationSeconds": 20,
    "DirectPlayPlaybackRate": 1.0,
    "DirectPlayTranscodeMaxHeight": 480,
    "DirectPlayTranscodeVideoBitrateKbps": 1500,
    "TrailerAudioEnabled": False,
    "KeyboardPreviewEnabled": True,
    "KeyboardPreviewDelayMs": 1000,
    "TouchPreviewEnabled": True,
    "DetailPreviewEnabled": True,
    "DetailPreviewSource": "prefer-direct-play",
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", default="http://127.0.0.1:8096")
    ap.add_argument("--auth-db", required=True)
    args = ap.parse_args()
    con = sqlite3.connect(f"file:{args.auth_db}?mode=ro", uri=True)
    clave = con.execute("SELECT AccessToken FROM ApiKeys LIMIT 1").fetchone()[0]
    con.close()
    ruta = f"/Plugins/{GUID}/Configuration"
    cfg = api(args.base_url, ruta, token=clave)
    carpeta = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "evidencia-preview")
    os.makedirs(carpeta, exist_ok=True)
    json.dump(cfg, open(os.path.join(carpeta, "config-antes.json"), "w",
                        encoding="utf-8"), indent=1)
    cfg.update(VALORES)
    req = urllib.request.Request(
        args.base_url + ruta, method="POST",
        data=json.dumps(cfg).encode(),
        headers={"Authorization": f'MediaBrowser Token="{clave}"',
                 "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        print("POST config:", r.status)
    vuelta = api(args.base_url, ruta, token=clave)
    for k, v in VALORES.items():
        print(k, "=", vuelta.get(k), "OK" if vuelta.get(k) == v else "DIFIERE")


if __name__ == "__main__":
    main()
