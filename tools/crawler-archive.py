#!/usr/bin/env python3
"""Crawler de catálogo Archive.org (solo dominio público / CC0).

Usa la API pública advancedsearch de archive.org, colecciones de
dominio público (prelinger, feature_films, opensource_movies),
con pausa entre llamadas y User-Agent identificable. Respeta
robots/rate-limit: 1 llamada por colección, sin ráfagas.

Guarda sources/catalogo-inventario.json: la base de datos inicial
del inventario visual de la caja de fuentes, buscable y exportable,
con enlace a la fuente y a solicitar en Seerr.

Uso: python3 tools/crawler-archive.py [--filas 50]
"""
import argparse
import json
import os
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SALIDA = os.path.join(RAIZ, "sources", "catalogo-inventario.json")
COLECCIONES = [("prelinger", "pelicula"), ("feature_films", "pelicula"),
               ("opensource_movies", "pelicula"), ("classic_tv", "serie")]


def cosechar(coleccion, filas, tipo="pelicula"):
    q = f"collection:{coleccion} AND mediatype:movies"
    params = urllib.parse.urlencode({
        "q": q, "fl[]": ["identifier", "title", "year",
                         "licenseurl", "downloads"],
        "sort[]": "downloads desc", "rows": filas, "output": "json"},
        doseq=True)
    url = f"https://archive.org/advancedsearch.php?{params}"
    req = urllib.request.Request(
        url, headers={"User-Agent": "CiverPlay-crawler/1.0 "
                                    "(+https://fuentes-hp.inea.mx)"})
    with urllib.request.urlopen(req, timeout=60) as r:
        docs = json.load(r)["response"]["docs"]
    items = []
    for d in docs:
        lic = (d.get("licenseurl") or "").lower()
        # Solo dominio público/CC0 explícito o colección PD conocida
        if lic and not any(k in lic for k in
                           ("publicdomain", "cc0", "zero")):
            continue
        items.append({
            "id": d["identifier"], "titulo": d.get("title", ""),
            "ano": d.get("year"), "coleccion": coleccion,
            "fuente": "Internet Archive",
            "url": f"https://archive.org/details/{d['identifier']}",
            "licencia": d.get("licenseurl") or
            "dominio publico (coleccion), verificar por titulo",
            "descargas": d.get("downloads", 0), "tipo": tipo})
    return items


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--filas", type=int, default=300)
    args = ap.parse_args()
    todos, vistos = [], set()
    for col, tipo in COLECCIONES:
        items = cosechar(col, args.filas, tipo)
        nuevos = [i for i in items if i["id"] not in vistos]
        vistos.update(i["id"] for i in nuevos)
        todos.extend(nuevos)
        print(f"{col}: {len(items)} cosechados, {len(nuevos)} nuevos")
        time.sleep(2)  # rate-limit amable
    datos = {"generado": datetime.now(timezone.utc).isoformat(
        timespec="seconds"), "fuente_api": "archive.org advancedsearch",
        "items": todos}
    os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
    with open(SALIDA, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
    print(f"TOTAL inventario: {len(todos)} items -> {SALIDA}")


if __name__ == "__main__":
    main()
