#!/usr/bin/env python3
"""Taxonomia de Fuentes/Indexers (Modulos Gemini 2 y 3, 2026-12-16).

Clasifica cada fuente por tipo de acceso y metodo de auth, y resume
conteos honestos por dominio raiz (rutas de una misma fuente no cuentan
como fuentes distintas). Solo lectura sobre el catalogo; --json imprime.
"""
import json
import os
import sys
from collections import Counter
from urllib.parse import urlparse

BASE = os.path.join(os.path.dirname(__file__), "..")
TAX = os.path.join(BASE, "sources", "taxonomia-fuentes.json")
CAT = os.path.join(BASE, "sources", "fuentes-legitimas.json")

# Dominios conocidos que piden cuenta gratuita para aprovecharlos al maximo.
REGISTRO = ("jamendo.com", "openlibrary.org", "hathitrust.org",
            "europeana.eu", "ina.fr", "arte.tv", "tubitv.com",
            "plutotv.com", "manybooks.net", "feedbooks.com")


def dominio_raiz(url):
    host = (urlparse(url).hostname or "").lower()
    partes = host.split(".")
    return ".".join(partes[-2:]) if len(partes) > 2 else host


def clasificar(fuente):
    url = fuente.get("url", "")
    host = (urlparse(url).hostname or "").lower()
    if any(host.endswith(d) for d in REGISTRO):
        tipo, auth = "registro-gratuito", "usuario-contrasena"
    else:
        tipo, auth = "publico-abierto", "ninguna"
    return {**fuente, "dominio_raiz": dominio_raiz(url),
            "tipo_acceso": fuente.get("tipo_acceso", tipo),
            "auth": fuente.get("auth", auth)}


def resumen(catalogo):
    fuentes = [clasificar(f) for f in catalogo]
    raices = Counter(f["dominio_raiz"] for f in fuentes)
    return {
        "rutas_registradas": len(fuentes),
        "fuentes_unicas_dominio_raiz": len(raices),
        "rutas_por_fuente_top": raices.most_common(10),
        "por_tipo_acceso": dict(Counter(f["tipo_acceso"] for f in fuentes)),
        "por_auth": dict(Counter(f["auth"] for f in fuentes)),
        "por_categoria": dict(Counter(f.get("categoria", "?")
                                       for f in fuentes)),
    }


def main():
    with open(TAX, encoding="utf-8") as fh:
        tax = json.load(fh)
    assert len(tax["tipos_acceso"]) == 5, "deben ser los 5 tipos"
    catalogo = []
    if os.path.exists(CAT):
        with open(CAT, encoding="utf-8") as fh:
            datos = json.load(fh)
        catalogo = datos if isinstance(datos, list) else datos.get("fuentes", [])
    r = resumen(catalogo)
    if "--json" in sys.argv:
        print(json.dumps(r, ensure_ascii=False, indent=1))
    else:
        print(f"rutas={r['rutas_registradas']} "
              f"fuentes_unicas={r['fuentes_unicas_dominio_raiz']}")
        print("por_tipo_acceso:", r["por_tipo_acceso"])
        print("top rutas por fuente:", r["rutas_por_fuente_top"][:5])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
