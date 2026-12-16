#!/usr/bin/env python3
"""bajar-transcripciones.py — tanda de transcripciones de la playlist.

Uso: python bajar-transcripciones.py 1 2 3 ... 10
Lee videos/playlist-flat.json, baja cada transcript con
youtube-transcript-api (es, es-419, en) y lo guarda en
videos/<carpeta>/transcript.txt con formato `segundo|texto`
(mismo formato que #35/#36/#37/#43). Reanudable: salta existentes.
"""
import glob
import json
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))


def carpetas():
    mapa = {}
    for p in glob.glob(os.path.join(BASE, "*", "metadata.json")):
        m = json.load(open(p, encoding="utf-8"))
        if m.get("playlist_position"):
            mapa[m["playlist_position"]] = os.path.dirname(p)
    return mapa


def main():
    posiciones = [int(x) for x in sys.argv[1:]]
    datos = json.load(open(os.path.join(BASE, "playlist-flat.json"),
                           encoding="utf-8"))
    mapa = carpetas()
    from youtube_transcript_api import YouTubeTranscriptApi
    api = YouTubeTranscriptApi()
    ok = fallo = salto = 0
    for pos in posiciones:
        entrada = datos["entries"][pos - 1]
        carpeta = mapa[pos]
        destino = os.path.join(carpeta, "transcript.txt")
        if os.path.exists(destino) and os.path.getsize(destino) > 0:
            print(f"#{pos} {entrada['id']} ya existe, salto")
            salto += 1
            continue
        try:
            tr = api.fetch(entrada["id"], languages=["es", "es-419", "en"])
            lineas = [f"{int(seg.start)}|{seg.text}" for seg in tr]
            open(destino, "w", encoding="utf-8").write(
                "\n".join(lineas) + "\n")
            print(f"#{pos} {entrada['id']} OK {len(lineas)} segmentos "
                  f"{os.path.getsize(destino)} B")
            ok += 1
        except Exception as e:  # noqa: BLE001
            print(f"#{pos} {entrada['id']} SIN transcript: "
                  f"{type(e).__name__}: {e}")
            fallo += 1
    print(f"resumen: ok={ok} fallo={fallo} salto={salto}")
    return 0 if fallo == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
