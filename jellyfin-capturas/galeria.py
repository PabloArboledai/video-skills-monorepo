#!/usr/bin/env python3
"""galeria.py — contact sheets comparables de todos los estilos.

Agrupa las capturas de evidencia por pantalla y resolución, y genera
una hoja de contacto etiquetada por estilo (misma pantalla, mismo
tamaño) para que Rubén compare y elija. Más GALERIA.html navegable.

Uso: python galeria.py   (lee evidencia/, escribe galeria/)
"""
import glob
import json
import os
import sys
from collections import defaultdict

BASE = os.path.dirname(os.path.abspath(__file__))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def main():
    from PIL import Image, ImageDraw
    grupos = defaultdict(list)  # (pantalla, resolucion) -> [(estilo, ruta)]
    for mf in sorted(glob.glob(os.path.join(BASE, "evidencia", "*", "manifiesto.json"))):
        m = json.load(open(mf, encoding="utf-8"))
        estilo = (m.get("skin") or {}).get("nombre") or "Base CiverPlay"
        carpeta = os.path.dirname(mf)
        for c in m["capturas"]:
            if c["estado"] != "ok":
                continue
            ruta = os.path.join(carpeta, c["archivo"])
            if os.path.isfile(ruta):
                grupos[(c["pantalla"], c["resolucion"])].append((estilo, ruta))

    salida = os.path.join(BASE, "galeria")
    os.makedirs(salida, exist_ok=True)
    hojas = []
    for (pantalla, resolucion), items in sorted(grupos.items()):
        # último por estilo
        por_estilo = {}
        for estilo, ruta in items:
            por_estilo[estilo] = ruta
        items = sorted(por_estilo.items())
        if len(items) < 2:
            continue
        ancho_mini = 480
        minis = []
        for estilo, ruta in items:
            im = Image.open(ruta).convert("RGB")
            alto = int(im.height * ancho_mini / im.width)
            minis.append((estilo, im.resize((ancho_mini, alto))))
        alto_mini = max(im.height for _, im in minis)
        cols = 4 if len(minis) > 12 else 3
        filas = (len(minis) + cols - 1) // cols
        etiqueta = 28
        hoja = Image.new("RGB", (cols * ancho_mini, filas * (alto_mini + etiqueta)),
                         (16, 16, 24))
        dibujo = ImageDraw.Draw(hoja)
        for i, (estilo, im) in enumerate(minis):
            x = (i % cols) * ancho_mini
            y = (i // cols) * (alto_mini + etiqueta)
            hoja.paste(im, (x, y + etiqueta))
            dibujo.text((x + 8, y + 7), estilo, fill=(255, 220, 120))
        nombre = f"contacto-{pantalla}-{resolucion}.jpg"
        hoja.save(os.path.join(salida, nombre), quality=85)
        hojas.append((pantalla, resolucion, nombre, len(items)))
        print("hoja:", nombre, len(items), "estilos")

    html = ["<!doctype html><html lang='es'><meta charset='utf-8'>",
            "<title>Galería de estilos CiverPlay</title>",
            "<body style='font-family:system-ui;background:#101018;color:#eee;padding:2rem'>",
            "<h1>Galería de estilos CiverPlay</h1>",
            "<p>Misma pantalla y resolución por hoja. Elige el estilo y se deja aplicado.</p>"]
    for pantalla, resolucion, nombre, n in hojas:
        html.append(f"<h2>{pantalla} · {resolucion} · {n} estilos</h2>"
                    f"<img src='{nombre}' style='max-width:100%'>")
    html.append("</body></html>")
    open(os.path.join(salida, "GALERIA.html"), "w", encoding="utf-8").write("\n".join(html))
    print("GALERIA.html con", len(hojas), "hojas")


if __name__ == "__main__":
    main()
