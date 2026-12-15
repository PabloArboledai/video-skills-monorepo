#!/usr/bin/env python3
"""reintentador-tanda3.py — enfriamiento tanda 3 Compucenter33.

2026-12-15 ~14:50 MST: Lenovo/HP CPU/HP One/ThinkPad IpBlocked
(misma IP pública; tanda2 cerró 17/20 y los últimos 3 ya bloquearon).
Prueba 1 video; si desbloquea, corre la tanda completa con pausa 6 s
(bajar-tanda-canales.py). Pensado para tarea programada cada 30 min
en Lenovo: schtasks CiverPlayTanda3Reintentador, base ~/tanda3,
salida ~/tanda3/salida, log ~/tanda3/reintentador.log.
Al completar: transferir salida base64 a la VM (filtrando línea
password de mesh), integrar en videos/canales/tanda3-salida/ +
README, commit+push con recibo (push-via-lenovo.sh).
"""
import os
import socket
socket.setdefaulttimeout(30)
import subprocess
import sys
import time

BASE = os.path.dirname(os.path.abspath(__file__))  # no expanduser: la tarea corre como SYSTEM
os.makedirs(BASE, exist_ok=True)
log = open(os.path.join(BASE, "reintentador.log"), "a", encoding="utf-8")
log.write(time.strftime("%Y-%m-%d %H:%M:%S intento\n"))
log.flush()

try:
    from youtube_transcript_api import YouTubeTranscriptApi
    t = YouTubeTranscriptApi().fetch("xYmSTL6YYao", languages=["es", "en"])
    log.write(f"desbloqueado segmentos={len(t)}\n")
except Exception as e:
    log.write(f"sigue bloqueado {type(e).__name__}\n")
    log.close()
    sys.exit(0)

subprocess.run([sys.executable,
                os.path.join(BASE, "bajar-tanda-canales.py"),
                os.path.join(BASE, "tanda3-ids.txt"),
                os.path.join(BASE, "salida")], check=False)
log.write("tanda corrida\n")
log.close()
