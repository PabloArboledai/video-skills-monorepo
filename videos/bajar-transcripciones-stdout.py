#!/usr/bin/env python3
"""bajar-transcripciones-stdout.py — baja transcripts y los imprime base64.

Uso: python bajar-transcripciones-stdout.py 21:2gWsSyhItcE 22:wVlXywtYCbY ...
Pausa >=5 s entre videos (YouTube bloquea IP con ráfagas: Lenovo IpBlocked).
Salida por video: ===POS id segmentos bytes=== y base64 del transcript
formato `segundo|texto`. Pensado para correr en HP One (venv-transcripts)
y transferir por mesh filtrando la línea password.
"""
import base64
import sys
import time

from youtube_transcript_api import YouTubeTranscriptApi

api = YouTubeTranscriptApi()
for i, arg in enumerate(sys.argv[1:]):
    if i:
        time.sleep(6)
    pos, vid = arg.split(":", 1)
    try:
        tr = api.fetch(vid, languages=["es", "es-419", "en"])
        lineas = [f"{int(seg.start)}|{seg.text}" for seg in tr]
        datos = ("\n".join(lineas) + "\n").encode("utf-8")
        print(f"==={pos} {vid} {len(lineas)} {len(datos)}===")
        print(base64.b64encode(datos).decode())
    except Exception as e:  # noqa: BLE001
        print(f"==={pos} {vid} ERROR {type(e).__name__}: {e}===")
    sys.stdout.flush()
