#!/usr/bin/env python3
"""Buscador local de jellyfin-docs/ — sin navegador, sin red.

Busca texto (insensible a mayúsculas) en los .md/.mdx organizados de
este directorio y muestra archivo + línea + contexto.

Uso:
    python3 search-docs.py <texto>            busca en todos los docs
    python3 search-docs.py -i <texto>         sensible a mayúsculas
    python3 search-docs.py --legacy <texto>   incluye legacy/ (por defecto solo actuales)
    python3 search-docs.py --list             lista todos los archivos indexados
    python3 search-docs.py --help             esta ayuda

Ejemplos:
    python3 search-docs.py "hardware acceleration"
    python3 search-docs.py "Quick Connect"
    python3 search-docs.py --legacy "transcoding"
"""
import argparse
import os
import re
import sys
import time

BASE = os.path.dirname(os.path.abspath(__file__))
EXCLUIR = {"upstream"}  # copias prístinas, no duplicar resultados


def archivos(incluir_legacy=False):
    out = []
    for dirpath, dirnames, filenames in os.walk(BASE):
        dirnames[:] = sorted(d for d in dirnames if d not in EXCLUIR)
        if not incluir_legacy and "legacy" in os.path.relpath(dirpath, BASE).split(os.sep):
            dirnames[:] = []
            continue
        for fn in sorted(filenames):
            if fn.endswith((".md", ".mdx")):
                out.append(os.path.join(dirpath, fn))
    return sorted(out)


def buscar(termino, sensible=False, incluir_legacy=False, max_resultados=50):
    t0 = time.perf_counter()
    flags = 0 if sensible else re.IGNORECASE
    pat = re.compile(re.escape(termino), flags)
    resultados = []
    for path in archivos(incluir_legacy):
        try:
            with open(path, encoding="utf-8", errors="replace") as f:
                for i, linea in enumerate(f, 1):
                    if pat.search(linea):
                        resultados.append((os.path.relpath(path, BASE), i, linea.rstrip()))
                        if len(resultados) >= max_resultados:
                            break
        except OSError:
            continue
        if len(resultados) >= max_resultados:
            break
    ms = (time.perf_counter() - t0) * 1000
    return resultados, ms


def main():
    ap = argparse.ArgumentParser(
        description="Buscador local de jellyfin-docs/ (sin navegador, sin red)."
    )
    ap.add_argument("texto", nargs="?", help="texto a buscar")
    ap.add_argument("-i", "--sensible", action="store_true",
                    help="búsqueda sensible a mayúsculas/minúsculas")
    ap.add_argument("--legacy", action="store_true",
                    help="incluir también legacy/ (repo archivado)")
    ap.add_argument("--list", action="store_true",
                    help="lista todos los archivos indexados y sale")
    ap.add_argument("--max", type=int, default=50,
                    help="máximo de resultados (defecto: 50)")
    args = ap.parse_args()
    if args.list:
        fs = archivos(args.legacy)
        print(f"{len(fs)} archivos indexados:")
        for p in fs:
            print(" ", os.path.relpath(p, BASE))
        return 0
    if not args.texto:
        ap.print_help()
        return 2
    res, ms = buscar(args.texto, args.sensible, args.legacy, args.max)
    print(f'"{args.texto}" → {len(res)} resultado(s) en {ms:.1f} ms')
    for path, linea, texto in res:
        print(f"{path}:{linea}: {texto.strip()[:200]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
