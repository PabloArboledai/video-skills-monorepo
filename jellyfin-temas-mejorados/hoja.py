#!/usr/bin/env python3
"""hoja.py — hoja comparativa original | mejorado por tema."""
import os
from PIL import Image, ImageDraw

BASE = os.path.dirname(os.path.abspath(__file__))
TEMAS = ["ultrachromic", "monochromic", "elegantfin",
         "netfin", "netflin", "jellyflix-prayag17"]

for res, alto in [("desktop-1920", 270), ("mobile-390", 520)]:
    ancho = 480
    hoja = Image.new("RGB", (ancho * 2, (alto + 24) * len(TEMAS)), (18, 18, 18))
    d = ImageDraw.Draw(hoja)
    for i, tema in enumerate(TEMAS):
        y = i * (alto + 24)
        d.text((8, y + 5), f"{tema} ORIGINAL", fill=(255, 210, 120))
        d.text((ancho + 8, y + 5), f"{tema} MEJORADO CiverPlay",
               fill=(140, 255, 170))
        for j, variante in enumerate(["original", "mejorado"]):
            ruta = os.path.join(BASE, "comparativa",
                                f"{tema}__{variante}__home__{res}.png")
            img = Image.open(ruta).convert("RGB")
            img.thumbnail((ancho, alto))
            hoja.paste(img, (j * ancho, y + 24))
    salida = os.path.join(BASE, f"comparativa-{res}.jpg")
    hoja.save(salida, quality=82)
    print("hoja", salida, hoja.size, os.path.getsize(salida))
