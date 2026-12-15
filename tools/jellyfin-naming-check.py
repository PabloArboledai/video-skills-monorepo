#!/usr/bin/env python3
"""jellyfin-naming-check.py — revisa nombres de medios según docs Jellyfin.

Uso: python3 tools/jellyfin-naming-check.py <carpeta>
Marca OK/REVISAR por archivo de video: película `Título (Año).ext` o
episodio con `SxxExx`. Solo lectura, sin red. Exit 1 si hay REVISAR.
"""
import re
import sys
from pathlib import Path

VIDEO = {".mkv", ".mp4", ".avi", ".mov", ".m4v", ".webm", ".strm"}
PELI = re.compile(r"^.+ \(\d{4}\)( - .+)?$")
EPISODIO = re.compile(r"S\d{2}E\d{2}", re.I)


def main():
    raiz = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    malos = 0
    total = 0
    for p in sorted(raiz.rglob("*")):
        if p.is_file() and p.suffix.lower() in VIDEO:
            total += 1
            ok = bool(PELI.match(p.stem) or EPISODIO.search(p.stem))
            print(f"{'OK' if ok else 'REVISAR'} {p.relative_to(raiz)}")
            malos += 0 if ok else 1
    print(f"total={total} revisar={malos}")
    return 1 if malos else 0


if __name__ == "__main__":
    sys.exit(main())
