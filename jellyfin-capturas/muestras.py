#!/usr/bin/env python3
"""muestras.py — JPGs reducidos de capturas para revisar/entregar.

Uso: python muestras.py evidencia/<corrida>/home__desktop-1920.png [...]
Genera evidencia/muestra-<nombre>.jpg junto a la carpeta evidencia.
"""
import os
import sys

from PIL import Image

for ruta in sys.argv[1:]:
    im = Image.open(ruta).convert("RGB")
    im.thumbnail((960, 960))
    nombre = "muestra-" + os.path.splitext(os.path.basename(ruta))[0] + ".jpg"
    destino = os.path.join(os.path.dirname(os.path.dirname(ruta)), nombre)
    im.save(destino, quality=82)
    print(destino, im.size)
