#!/usr/bin/env python3
"""reintentador-tanda2.py — enfriamiento: prueba 1 video; si desbloquea,
corre la tanda completa con pausa 6 s. Pensado para tarea programada
cada 30 min en HP CPU (IpBlocked 2026-12-15). Salida en ~/tanda2/salida2.
"""
import os
import subprocess
import sys
import time

BASE = os.path.expanduser("~/tanda2")
os.makedirs(BASE, exist_ok=True)
log = open(os.path.join(BASE, "reintentador.log"), "a", encoding="utf-8")
log.write(time.strftime("%Y-%m-%d %H:%M:%S intento\n"))
log.flush()

try:
    from youtube_transcript_api import YouTubeTranscriptApi
    t = YouTubeTranscriptApi().fetch("XGrvurwmsfg", languages=["es", "en"])
    log.write(f"desbloqueado segmentos={len(t)}\n")
except Exception as e:
    log.write(f"sigue bloqueado {type(e).__name__}\n")
    log.close()
    sys.exit(0)

subprocess.run([sys.executable,
                os.path.join(BASE, "bajar-tanda-canales.py"),
                os.path.join(BASE, "tanda2-ids.txt"),
                os.path.join(BASE, "salida2")], check=False)
log.write("tanda corrida\n")
log.close()
