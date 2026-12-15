#!/usr/bin/env python3
"""bajar-tanda-canales.py — transcripciones por IDs, pausa anti-bloqueo.
Uso: python bajar-tanda-canales.py ids.txt salida-dir
ids.txt: una línea id|slug. Salida: <id>.txt formato segundo|texto + _resumen.json
"""
import json
import os
import sys
import time

from youtube_transcript_api import YouTubeTranscriptApi

ids_file, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
api = YouTubeTranscriptApi()
resumen = []
for linea in open(ids_file, encoding="utf-8"):
    linea = linea.strip()
    if not linea:
        continue
    vid, slug = (linea.split("|", 1) + [""])[:2]
    destino = os.path.join(out, vid + ".txt")
    if os.path.exists(destino) and os.path.getsize(destino) > 0:
        resumen.append({"id": vid, "slug": slug, "estado": "existente"})
        continue
    try:
        t = api.fetch(vid, languages=["es", "en"])
        with open(destino, "w", encoding="utf-8") as f:
            for s in t:
                texto = s.text.replace("\n", " ").strip()
                f.write(f"{int(s.start)}|{texto}\n")
        resumen.append({"id": vid, "slug": slug, "estado": "ok",
                        "segmentos": len(t),
                        "bytes": os.path.getsize(destino)})
        print(vid, "ok", len(t), flush=True)
    except Exception as e:
        resumen.append({"id": vid, "slug": slug, "estado": "error",
                        "error": type(e).__name__})
        print(vid, "error", type(e).__name__, flush=True)
    time.sleep(6)
json.dump(resumen, open(os.path.join(out, "_resumen.json"), "w"),
          ensure_ascii=False, indent=1)
print("total", len(resumen),
      "ok", sum(1 for r in resumen if r["estado"] == "ok"))
