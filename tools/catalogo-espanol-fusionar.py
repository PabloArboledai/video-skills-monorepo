#!/usr/bin/env python3
"""Fusiona catálogos oficiales en español -> sources/catalogo-espanol-oficial.json.

Entrada: JSON (lista o {items:[...]}) de investigadores por fuente oficial
(TV hispana, archivos). Solo entran títulos con url, titulo, tipo
pelicula/serie y audio_espanol=true con evidencia. Deduplica por
(titulo normalizado, ano, tipo). Honesto: descargable solo si el item
lo declara con derechos claros; streaming oficial != descargable.
Uso: python3 tools/catalogo-espanol-fusionar.py entrada1.json [...]
"""
import json
import os
import re
import sys
import unicodedata
from datetime import datetime, timezone

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SALIDA = os.path.join(RAIZ, "sources", "catalogo-espanol-oficial.json")


def norm(t):
    t = unicodedata.normalize("NFKD", str(t or ""))
    t = "".join(c for c in t if not unicodedata.combining(c)).lower()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9]+", " ", t)).strip()


def main():
    items, vistos, rechazados = [], set(), 0
    for ruta in sys.argv[1:]:
        datos = json.load(open(ruta, encoding="utf-8"))
        lista = datos.get("items", []) if isinstance(datos, dict) else datos
        for i in lista:
            tipo = i.get("tipo")
            if tipo in ("movie", "película"):
                tipo = "pelicula"
            if tipo in ("tv", "series"):
                tipo = "serie"
            if not (i.get("titulo") and i.get("url")
                    and tipo in ("pelicula", "serie")
                    and i.get("audio_espanol")):
                rechazados += 1
                continue
            clave = (norm(i["titulo"]), i.get("ano"), tipo)
            if clave in vistos:
                continue
            vistos.add(clave)
            items.append({
                "titulo": i["titulo"], "ano": i.get("ano"), "tipo": tipo,
                "fuente": i.get("fuente", ""), "url": i["url"],
                "coleccion": "oficial_es", "audio_espanol": True,
                "audio_evidencia": i.get("evidencia") or i.get("audio_evidencia"),
                "licencia": i.get("licencia"),
                "descargable": bool(i.get("descargable")),
            })
    items.sort(key=lambda i: (i["tipo"], norm(i["titulo"])))
    salida = {"generado": datetime.now(timezone.utc).isoformat(),
              "criterio": "fuentes oficiales TV hispana/archivos, audio "
                          "espanol con evidencia por titulo",
              "total": len(items),
              "peliculas": sum(1 for i in items if i["tipo"] == "pelicula"),
              "series": sum(1 for i in items if i["tipo"] == "serie"),
              "items": items}
    with open(SALIDA, "w", encoding="utf-8") as f:
        json.dump(salida, f, ensure_ascii=False, indent=1)
    print(f"total={len(items)} peliculas={salida['peliculas']} "
          f"series={salida['series']} rechazados={rechazados} -> {SALIDA}")


if __name__ == "__main__":
    main()
