#!/usr/bin/env python3
"""presets.py — aplicar/revertir temas de la base en CiverPlay, reversible.

Mecanismo real: el CSS personalizado de Jellyfin vive en la configuración
de Branding (CustomCss). Aplicar un preset = POST /Branding/Configuration
con el @import del tema + la capa de marca CiverPlay encima. Antes de
aplicar SIEMPRE se guarda snapshot del CustomCss actual; revertir =
restaurar el snapshot.

Uso:
  python3 presets.py estado                 # GET público: CustomCss actual
  python3 presets.py aplicar <id>           # dry-run: muestra el payload
  python3 presets.py aplicar <id> --ejecutar  # POST real (requiere token admin)
  python3 presets.py revertir [--ejecutar]  # restaura el último snapshot

Token admin: variable de entorno JELLYFIN_API_KEY (se lee de la bóveda,
nunca se escribe en el repo). Sin token solo hay dry-run.
URL: JELLYFIN_URL (defecto https://civerplay.inea.mx).
"""
import json
import os
import sys
import urllib.request
from datetime import datetime

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE = os.path.dirname(os.path.abspath(__file__))
SNAP_DIR = os.path.join(BASE, "presets-snapshots")
URL = os.environ.get("JELLYFIN_URL", "https://civerplay.inea.mx").rstrip("/")


def get_branding():
    with urllib.request.urlopen(URL + "/Branding/Configuration", timeout=20) as r:
        return json.load(r)


def get_branding_seguro():
    try:
        return get_branding(), None
    except Exception as ex:
        return None, f"{type(ex).__name__}: {ex}"


def post_branding(config, token):
    req = urllib.request.Request(
        URL + "/Branding/Configuration",
        data=json.dumps(config).encode(),
        headers={"Content-Type": "application/json",
                 "Authorization": f'MediaBrowser Token="{token}"'},
        method="POST")
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.status


def entrada(id_):
    db = json.load(open(os.path.join(BASE, "catalogo.json"), encoding="utf-8"))
    for e in db["entradas"]:
        if e["id"] == id_:
            return e
    return None


def snapshot(config):
    os.makedirs(SNAP_DIR, exist_ok=True)
    marca = datetime.now().strftime("%Y-%m-%d-%H%M%S")
    ruta = os.path.join(SNAP_DIR, f"branding-{marca}.json")
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=1)
    return ruta


def ultimo_snapshot():
    if not os.path.isdir(SNAP_DIR):
        return None
    archivos = sorted(os.listdir(SNAP_DIR))
    return os.path.join(SNAP_DIR, archivos[-1]) if archivos else None


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    cmd = sys.argv[1]
    ejecutar = "--ejecutar" in sys.argv
    token = os.environ.get("JELLYFIN_API_KEY")

    if cmd == "estado":
        c, err = get_branding_seguro()
        if err:
            print(f"sin ruta a {URL} desde aquí ({err}).")
            print("Corre presets.py donde haya ruta a CiverPlay (Lenovo/LAN).")
            return
        print("CustomCss actual:")
        print(c.get("CustomCss") or "(vacío)")
        print("SplashscreenEnabled:", c.get("SplashscreenEnabled"))
        return

    if cmd == "aplicar" and len(sys.argv) >= 3:
        e = entrada(sys.argv[2])
        if not e:
            print(f"sin entrada '{sys.argv[2]}' en la base")
            return
        if not e["css_import"]:
            print(f"NO VERIFICADO: {e['id']} no tiene línea @import en la base; "
                  "no se aplica a ciegas. Ver su ficha: consultar.py ver " + e["id"])
            return
        actual, err = get_branding_seguro()
        if err:
            actual = {}
            print(f"aviso: sin ruta a {URL} desde aquí ({err}); payload en seco.")
        # El plugin de branding de CiverPlay repone su bloque entre
        # marcadores CIVERPLAY-REBRAND-START/END en cada arranque
        # (verificado en vivo 2026-12-11). El tema va DEBAJO: se
        # antepone al CSS actual sin tocar el bloque de marca.
        css_actual = actual.get("CustomCss") or ""
        if e["css_import"] in css_actual:
            print(f"{e['id']} ya está aplicado en el CustomCss actual.")
            return
        nuevo = dict(actual)
        nuevo["CustomCss"] = e["css_import"] + "\n" + css_actual
        print(f"Preset: {e['nombre']} ({e['id']}) estado={e['estado_prueba']}")
        print("CustomCss nuevo:\n" + nuevo["CustomCss"])
        if not ejecutar:
            print("DRY-RUN: no se escribió nada. Añade --ejecutar con JELLYFIN_API_KEY para aplicar.")
            return
        if not token:
            print("FALTA JELLYFIN_API_KEY (bóveda): no se aplica sin token admin.")
            return
        if err:
            print("sin ruta a CiverPlay: no se aplica a ciegas sin snapshot previo.")
            return
        ruta = snapshot(actual)
        print("snapshot guardado:", ruta)
        print("POST /Branding/Configuration ->", post_branding(nuevo, token))
        print("Verifica con F5 en la web; revertir: presets.py revertir --ejecutar")
        return

    if cmd == "revertir":
        ruta = ultimo_snapshot()
        if not ruta:
            print("sin snapshots: nada que revertir")
            return
        config = json.load(open(ruta, encoding="utf-8"))
        print("Snapshot a restaurar:", ruta)
        print("CustomCss que volvería:\n" + (config.get("CustomCss") or "(vacío)"))
        if not ejecutar:
            print("DRY-RUN: no se escribió nada.")
            return
        if not token:
            print("FALTA JELLYFIN_API_KEY (bóveda).")
            return
        print("POST /Branding/Configuration ->", post_branding(config, token))
        return

    print(__doc__)


if __name__ == "__main__":
    main()
