#!/usr/bin/env python3
"""extraer-css-clones.py — saca el @import oficial de cada tema clonado.

Lee el README (y docs) del clon local en Lenovo, busca líneas
@import url(...css) de instalación, verifica que la URL responde 200
y emite JSON id -> css_import para fusionar en la base. Sin depender
de buscar en internet: la fuente es el repo del autor ya clonado.

Uso (en Lenovo):
  python extraer-css-clones.py --clones F:\civerplay-catalogo\clones > css-extraido.json
"""
import argparse
import json
import os
import re
import sys
import urllib.request

BASE = os.path.dirname(os.path.abspath(__file__))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

PATRON = re.compile(r"@import\s+url\(['\"]?(https?://[^'\")\s]+\.css[^'\")\s]*)['\"]?\)")


def verificar(url):
    try:
        req = urllib.request.Request(url, method="GET",
                                     headers={"User-Agent": "CiverPlay"})
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, len(r.read())
    except Exception as e:
        return None, str(e)[:80]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--clones", required=True)
    args = ap.parse_args()
    db = json.load(open(os.path.join(BASE, "catalogo.json"), encoding="utf-8"))
    temas = [e for e in db["entradas"]
             if e["tipo"] in ("tema-completo", "skin-css") and not e["css_import"]]
    resultado = {}
    for e in temas:
        carpeta = os.path.join(args.clones, e["id"])
        if not os.path.isdir(carpeta):
            resultado[e["id"]] = {"estado": "sin-clon"}
            continue
        candidatos = []
        for raiz, dirs, archivos in os.walk(carpeta):
            dirs[:] = [d for d in dirs if d not in (".git", "node_modules")]
            for a in archivos:
                if a.lower().startswith("readme") or a.lower().endswith(".md"):
                    ruta = os.path.join(raiz, a)
                    try:
                        texto = open(ruta, encoding="utf-8", errors="ignore").read()
                    except OSError:
                        continue
                    for m in PATRON.finditer(texto):
                        candidatos.append(m.group(1))
        # únicos, en orden de aparición
        vistos = []
        for c in candidatos:
            if c not in vistos:
                vistos.append(c)
        if not vistos:
            resultado[e["id"]] = {"estado": "sin-import-en-readme"}
            continue
        # preferir el primero que responda 200
        elegido = None
        for url in vistos[:6]:
            codigo, detalle = verificar(url)
            if codigo == 200:
                elegido = {"estado": "ok", "url": url, "bytes": detalle,
                           "css_import": f"@import url('{url}');",
                           "candidatos": vistos[:6]}
                break
        resultado[e["id"]] = elegido or {"estado": "ninguno-200",
                                         "candidatos": vistos[:6]}
        print(e["id"], resultado[e["id"]]["estado"], file=sys.stderr)
    json.dump(resultado, sys.stdout, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
