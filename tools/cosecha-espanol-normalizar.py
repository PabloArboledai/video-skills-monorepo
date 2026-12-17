#!/usr/bin/env python3
"""Normaliza cosechas oficiales -> sources/catalogo-espanol-oficial.json.
Tipos serie_programa/documental -> serie; cortometraje -> pelicula.
Audio: evidencia documental de ficha oficial (no pista reproducida),
se marca audio_evidencia; descargable=False (streaming oficial).
"""
import json, os, re, unicodedata
from datetime import datetime, timezone
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENTRADAS = ["cosecha-rtve-once-colombia-argentina.json",
            "cosecha-cine-latino.json", "cosecha-tv-publica-es.json"]
TIPO = {"pelicula": "pelicula", "serie": "serie",
        "serie_programa": "serie", "documental": "serie",
        "cortometraje": "pelicula",
        "pelicula_o_serie_cine_aragones": "pelicula"}

def norm(t):
    t = unicodedata.normalize("NFKD", str(t or ""))
    t = "".join(c for c in t if not unicodedata.combining(c)).lower()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9]+", " ", t)).strip()

def main():
    items, vistos = [], set()
    for nombre in ENTRADAS:
        d = json.load(open(os.path.join(RAIZ, "sources", nombre),
                           encoding="utf-8"))
        for i in d.get("items", []):
            tipo = TIPO.get(i.get("tipo"))
            if not (tipo and i.get("titulo") and i.get("url")):
                continue
            clave = (norm(i["titulo"]), tipo)
            if clave in vistos:
                continue
            vistos.add(clave)
            items.append({
                "titulo": i["titulo"], "ano": i.get("ano"), "tipo": tipo,
                "fuente": i.get("fuente", ""), "url": i["url"],
                "coleccion": "oficial_es", "audio_espanol": True,
                "audio_evidencia": (i.get("evidencia") or
                                    i.get("evidencia_audio") or
                                    i.get("audio_espanol_evidencia") or
                                    "ficha oficial en español"),
                "licencia": i.get("licencia"), "descargable": False})
    items.sort(key=lambda i: (i["tipo"], norm(i["titulo"])))
    salida = {"generado": datetime.now(timezone.utc).isoformat(),
              "criterio": "TV publica/archivos oficiales hispanos, "
                          "audio espanol evidencia documental",
              "total": len(items),
              "peliculas": sum(1 for i in items if i["tipo"] == "pelicula"),
              "series": sum(1 for i in items if i["tipo"] == "serie"),
              "items": items}
    ruta = os.path.join(RAIZ, "sources", "catalogo-espanol-oficial.json")
    json.dump(salida, open(ruta, "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(f"total={salida['total']} peliculas={salida['peliculas']} "
          f"series={salida['series']}")

if __name__ == "__main__":
    main()
