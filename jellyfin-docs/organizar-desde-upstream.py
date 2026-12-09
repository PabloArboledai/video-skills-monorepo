#!/usr/bin/env python3
"""Organiza jellyfin-docs/ desde upstream/ (clonado via fleet-1).

- Copia upstream/jellyfin-org/docs/* (docs oficiales actuales) a
  jellyfin-docs/<misma ruta>, con cabecera de procedencia en cada archivo.
- Copia upstream/legacy-jellyfin-docs/* (repo archivado jellyfin-docs)
  a jellyfin-docs/legacy/<misma ruta>, con cabecera de archivado.
- Genera INDICE.md (tabla seccion | URL | archivo | estado) y
  MANIFIESTO.md (lista de URLs + sha256 de los tarballs).

Uso: python3 organizar-desde-upstream.py
Se puede re-correr: es idempotente (sobrescribe la copia organizada,
no toca upstream/).
"""
import hashlib
import os
import re
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
ORG = os.path.join(BASE, "upstream", "jellyfin-org", "docs")
LEGACY = os.path.join(BASE, "upstream", "legacy-jellyfin-docs")
FECHA = "2026-12-09"
ORG_COMMIT = "9a73aca (2026-12-07 14:05 +0100)"
METODO = ("git clone --depth 1 https://github.com/jellyfin/jellyfin.org.git "
          "en fleet-1 (mesh.py ssh) + tar + cat por stdout + sha256 verificado")


def titulo(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            texto = f.read(4000)
    except OSError:
        return ""
    # salta frontmatter YAML --- ... ---
    if texto.startswith("---"):
        fin = texto.find("\n---", 3)
        if fin != -1:
            texto = texto[fin + 4:]
    for line in texto.splitlines():
        s = line.strip()
        if s.startswith("```"):
            break
        m = re.match(r"#\s+(.*)", s)
        if m:
            return m.group(1).strip()
    return ""


def url_para(rel):
    # rel: general/server/settings.md -> https://jellyfin.org/docs/general/server/settings
    p = rel
    for ext in (".mdx", ".md"):
        if p.endswith(ext):
            p = p[: -len(ext)]
            break
    if p.endswith("/index"):
        p = p[: -len("/index")]
    if p == "index":
        return "https://jellyfin.org/docs/"
    return "https://jellyfin.org/docs/" + p


def cabecera(url, metodo, estado, extra=""):
    lines = [
        "<!--",
        f"Fuente: {url}",
        f"Descargado: {FECHA}",
        f"Método: {metodo}",
        f"Estado: {estado}",
    ]
    if extra:
        lines.append(extra)
    lines.append("-->")
    lines.append("")
    return "\n".join(lines)


def procesar(src_root, dst_root, url_fn, metodo, estado, extra):
    filas = []
    n = 0
    for dirpath, dirnames, filenames in os.walk(src_root):
        dirnames.sort()
        for fn in sorted(filenames):
            if not (fn.endswith(".md") or fn.endswith(".mdx")):
                continue
            src = os.path.join(dirpath, fn)
            rel = os.path.relpath(src, src_root)
            dst = os.path.join(dst_root, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            with open(src, encoding="utf-8", errors="replace") as f:
                cuerpo = f.read()
            url = url_fn(rel)
            head = cabecera(url, metodo, estado, extra)
            with open(dst, "w", encoding="utf-8") as f:
                f.write(head + cuerpo)
            filas.append((titulo(src) or rel, url, os.path.relpath(dst, BASE), estado))
            n += 1
    return filas, n


def main():
    filas_org, n_org = procesar(
        ORG, BASE, url_para, METODO,
        "completo — copia íntegra del .md upstream",
        f"Upstream: jellyfin/jellyfin.org @ {ORG_COMMIT}",
    )
    filas_leg, n_leg = procesar(
        LEGACY, os.path.join(BASE, "legacy"),
        lambda rel: "https://github.com/jellyfin-archive/jellyfin-docs/blob/master/" + rel,
        "git clone --depth 1 https://github.com/jellyfin/jellyfin-docs.git "
        "en fleet-1 (mesh.py ssh) + tar + cat por stdout + sha256 verificado",
        "completo — copia íntegra del .md upstream (repo ARCHIVADO)",
        "AVISO: repo archivado 2023-09, deprecado a favor de jellyfin/jellyfin.org; "
        "contenido anterior al sitio actual, solo referencia histórica.",
    )
    # INDICE.md
    with open(os.path.join(BASE, "INDICE.md"), "w", encoding="utf-8") as f:
        f.write("# Jellyfin — Índice maestro de documentación\n\n")
        f.write(f"Descargado: {FECHA}. Método: clon en fleet-1 + tar + sha256 ")
        f.write("(ver ESTADO.md). Total archivos: %d actuales + %d legacy.\n\n" % (n_org, n_leg))
        f.write("## Docs actuales (jellyfin/jellyfin.org)\n\n")
        f.write("| Sección | URL | Archivo local | Estado |\n")
        f.write("|---|---|---|---|\n")
        for t, u, a, e in filas_org:
            f.write(f"| {t} | {u} | `{a}` | {e.split(' — ')[0]} |\n")
        f.write("\n## Repo legacy archivado (jellyfin-archive/jellyfin-docs)\n\n")
        f.write("| Sección | URL | Archivo local | Estado |\n")
        f.write("|---|---|---|---|\n")
        for t, u, a, e in filas_leg:
            f.write(f"| {t} | {u} | `{a}` | archivado |\n")
    # MANIFIESTO.md
    with open(os.path.join(BASE, "MANIFIESTO.md"), "w", encoding="utf-8") as f:
        f.write("# Manifiesto de archivos descargados\n\n")
        f.write(f"Fecha: {FECHA}\n\n")
        f.write("## Tarballs recibidos (sha256 verificado contra fleet-1)\n\n")
        for name in ("jellyfin-org-docs.tar.gz", "jellyfin-docs.tar.gz"):
            p = os.path.join(os.path.expanduser("~"), "workspace", ".push-bridge", name)
            h = hashlib.sha256(open(p, "rb").read()).hexdigest() if os.path.exists(p) else "NO LOCAL"
            f.write(f"- `{name}` sha256 `{h}`\n")
        f.write("\n## URLs de docs actuales (%d)\n\n" % n_org)
        for _t, u, _a, _e in filas_org:
            f.write(f"- {u}\n")
        f.write("\n## URLs de docs legacy (%d)\n\n" % n_leg)
        for _t, u, _a, _e in filas_leg:
            f.write(f"- {u}\n")
    print(f"actuales: {n_org}  legacy: {n_leg}  total: {n_org + n_leg}")


if __name__ == "__main__":
    sys.exit(main())
