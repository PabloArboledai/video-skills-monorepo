#!/usr/bin/env python3
"""procesar-tanda.py — escribe transcript.txt + metadata desde salida base64.

Uso: python procesar-tanda.py videos/tanda3/salida.txt 3
Lee bloques ===POS id segmentos bytes=== + base64, verifica bytes y
segmentos, guarda en la carpeta de esa posición y actualiza metadata.json
(status + nota con fecha/vía). Imprime medidas por video.
"""
import base64
import glob
import json
import os
import re
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

salida, tanda = sys.argv[1], sys.argv[2]
base = os.path.dirname(os.path.abspath(__file__))
mapa = {}
for p in glob.glob(os.path.join(base, "*", "metadata.json")):
    m = json.load(open(p, encoding="utf-8"))
    if m.get("playlist_position"):
        mapa[m["playlist_position"]] = (os.path.dirname(p), p, m)

texto = open(salida, encoding="utf-8", errors="replace").read()
bloques = re.findall(r"===(\d+) (\S+) (\d+) (\d+)===\s*\n([A-Za-z0-9+/=]+)",
                     texto)
fecha = datetime.now(ZoneInfo("America/Ciudad_Juarez")).strftime("%Y-%m-%d")
total_seg = 0
for pos, vid, seg, nbytes, b64 in bloques:
    pos, seg, nbytes = int(pos), int(seg), int(nbytes)
    datos = base64.b64decode(b64)
    assert len(datos) == nbytes, (pos, len(datos), nbytes)
    lineas = datos.decode("utf-8").strip().splitlines()
    assert len(lineas) == seg, (pos, len(lineas), seg)
    carpeta, ruta_meta, meta = mapa[pos]
    assert meta["id"] == vid, (pos, meta["id"], vid)
    open(os.path.join(carpeta, "transcript.txt"), "wb").write(datos)
    meta["status"] = f"transcripcion_completa_{fecha}"
    nota = (f"Transcripción completa ({seg} segmentos) vía HP One "
            f"{fecha}, tanda {tanda} (Lenovo IP bloqueada por YouTube "
            f"IpBlocked/429).")
    if nota not in meta.get("notes", ""):
        meta["notes"] = (meta.get("notes", "") + " | " + nota).strip(" |")
    json.dump(meta, open(ruta_meta, "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    open(ruta_meta, "a", encoding="utf-8").write("\n")
    total_seg += seg
    print(f"#{pos} {vid} OK {seg} segmentos {nbytes} B -> {carpeta}")
print(f"resumen: {len(bloques)} videos, {total_seg} segmentos")
