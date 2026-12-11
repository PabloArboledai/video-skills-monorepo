#!/usr/bin/env python3
"""enciclopedia.py — genera ENCICLOPEDIA.md desde los manifiestos de evidencia.

Enlaza cada skin/plugin de la base de personalización con sus capturas
por pantalla/resolución (timestamp, versión, hash, cómo se aplicó y
cómo revertir). Lo que no tiene captura se marca "sin captura aún" con
el comando exacto para generarla.

Uso: python3 enciclopedia.py
"""
import glob
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
CATALOGO = os.path.join(BASE, "..", "jellyfin-personalizacion", "catalogo.json")


def main():
    db = json.load(open(CATALOGO, encoding="utf-8"))
    corridas = []
    for mf in sorted(glob.glob(os.path.join(BASE, "evidencia", "*", "manifiesto.json"))):
        corridas.append(json.load(open(mf, encoding="utf-8")))

    lineas = [
        "# Enciclopedia de evidencia visual — CiverPlay",
        "",
        f"Corridas registradas: **{len(corridas)}**. Generada desde "
        "`evidencia/*/manifiesto.json` + base de personalización "
        f"({db['total']} entradas, {db['actualizada']}).",
        "",
        "Semáforo: 🟢 con captura verificada · 🟠 sin captura aún · "
        "🔴 roto/incompatible.",
        "",
    ]

    con_captura = {}
    for c in corridas:
        skin = (c.get("skin") or {}).get("id") or "base-sin-skin"
        con_captura.setdefault(skin, []).append(c)

    lineas += ["## Corridas", ""]
    for c in corridas:
        ok = [x for x in c["capturas"] if x["estado"] == "ok"]
        omitidas = [x for x in c["capturas"] if x["estado"] != "ok"]
        skin = (c.get("skin") or {}).get("nombre") or "base (sin skin)"
        lineas.append(
            f"- **{c['corrida']}** — Jellyfin {c['jellyfin_version']}, "
            f"skin: {skin}, autenticado: {c['autenticado']}, "
            f"{len(ok)} capturas OK, {len(omitidas)} omitidas, "
            f"{c['ms_corrida']} ms de corrida.")
    lineas.append("")

    lineas += ["## Evidencia por skin/plugin", ""]
    for e in db["entradas"]:
        if e["tipo"] not in ("tema-completo", "skin-css", "plugin-apariencia"):
            continue
        corridas_skin = con_captura.get(e["id"], [])
        if e["estado_prueba"] in ("roto", "incompatible"):
            marca = "🔴"
        elif corridas_skin:
            marca = "🟢"
        else:
            marca = "🟠"
        lineas.append(f"### {marca} {e['nombre']} (`{e['id']}`, {e['tipo']})")
        if corridas_skin:
            for c in corridas_skin:
                ok = [x for x in c["capturas"] if x["estado"] == "ok"]
                lineas.append(
                    f"- Corrida {c['corrida']}: {len(ok)} capturas en "
                    f"`evidencia/{c['corrida']}/` (manifiesto con hashes). "
                    f"Aplicado: {(c.get('skin') or {}).get('modo')}. "
                    f"Revertir: {e['reversion']}")
        else:
            lineas.append(
                f"- Sin captura aún. Generar: "
                f"`python3 capturar.py --pantallas todas --skin {e['id']}` "
                f"(requiere @import verificado en la base y sesión para "
                f"pantallas no públicas).")
        lineas.append("")

    with open(os.path.join(BASE, "ENCICLOPEDIA.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lineas) + "\n")
    print(f"ENCICLOPEDIA.md generada: {len(corridas)} corridas, "
          f"{len(con_captura)} skins con evidencia")


if __name__ == "__main__":
    main()
