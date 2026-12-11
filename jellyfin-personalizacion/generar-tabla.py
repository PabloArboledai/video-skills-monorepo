#!/usr/bin/env python3
"""generar-tabla.py — genera TABLA.md desde catalogo.json.

La tabla es accionable: cada fila trae tipo, autor, compatibilidad JF12,
estado de prueba con semáforo y enlace a la fuente. El detalle completo
(instalación, @import, manifest, reversión, riesgo) se consulta con
consultar.py ver <id>.

Uso: python3 generar-tabla.py
"""
import json
import os
from collections import OrderedDict

BASE = os.path.dirname(os.path.abspath(__file__))

ORDEN_TIPOS = OrderedDict([
    ("tema-completo", "Temas completos (CSS)"),
    ("skin-css", "Skins CSS sueltos"),
    ("plugin-apariencia", "Plugins de apariencia"),
    ("plugin-general", "Plugins generales"),
    ("snippet", "Snippets"),
    ("herramienta", "Herramientas y apps compañeras"),
    ("foro", "Foros y comunidades"),
    ("guia", "Guías"),
    ("repo", "Repos de referencia"),
    ("pagina", "Páginas"),
])


def semaforo(e):
    if e["estado_prueba"] == "probado-ok":
        return "🟢 probado OK"
    if e["estado_prueba"] in ("roto", "incompatible"):
        return "🔴 " + e["estado_prueba"]
    if e["compat_jellyfin"]["jf12"] is True:
        return "🔵 JF12, sin probar"
    if e["compat_jellyfin"]["jf12"] is False:
        return "🔴 incompatible"
    return "🟠 sin probar"


def main():
    with open(os.path.join(BASE, "catalogo.json"), encoding="utf-8") as f:
        db = json.load(f)
    es = db["entradas"]
    lineas = [
        "# Tabla exclusiva de personalización Jellyfin — CiverPlay",
        "",
        f"Generada desde `catalogo.json` (v{db['version']}, {db['actualizada']}). "
        f"**{len(es)} entradas.** Servidor objetivo: {db['servidor_objetivo']}.",
        "",
        "Semáforo: 🟢 probado OK · 🔵 compatible JF12 marcado, sin probar · "
        "🟠 pendiente de probar · 🟡 parcial · 🔴 roto/incompatible (falla real).",
        "",
        "Detalle accionable por entrada (instalación, línea `@import`, manifest "
        "oficial, comandos, reversión, riesgo): `python3 consultar.py ver <id>`.",
        "",
    ]
    for tipo, titulo in ORDEN_TIPOS.items():
        grupo = [e for e in es if e["tipo"] == tipo]
        if not grupo:
            continue
        lineas += [f"## {titulo} ({len(grupo)})", "",
                   "| Estado | Nombre | Autor | Licencia | Fuente |",
                   "|---|---|---|---|---|"]
        for e in grupo:
            fuente = e["repo_github"] or e["url_fuente"] or "—"
            nombre = f"[{e['nombre']}]({fuente})" if fuente != "—" else e["nombre"]
            licencia = (e["licencia"] or "NO VERIFICADA").split(" (")[0]
            lineas.append(
                f"| {semaforo(e)} | {nombre} (`{e['id']}`) | "
                f"{e['autor'] or '—'} | {licencia} | {e['fuente_dato']} |")
        lineas.append("")
    with open(os.path.join(BASE, "TABLA.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lineas) + "\n")
    print(f"TABLA.md generada: {len(es)} entradas")


if __name__ == "__main__":
    main()
