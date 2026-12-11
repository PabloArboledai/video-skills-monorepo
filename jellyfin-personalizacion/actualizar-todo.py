#!/usr/bin/env python3
"""actualizar-todo.py — un comando actualiza TODO el sistema de personalización.

Orden de Rubén 2026-12-11 11:31 MST: siempre en Lenovo + GitHub,
consumo inmediato, actualizable cuando queramos.

Pasos (cada uno reporta; si algo diverge, reporta en vez de sobrescribir):
 1. pull del monorepo (si corre dentro del clon)
 2. clones: git pull por repo del catálogo (clonar-todo --actualizar)
 3. fuentes: re-descargar awesome-jellyfin README/THEMES y regenerar base+tabla
 4. enciclopedia de capturas regenerada
 5. estado.json: fecha, commits, conteos, qué cambió
 6. opcional --capturas: re-capturar pantallas públicas
 7. opcional --push: commit + push del monorepo con recibo

Uso (en Lenovo):
  python actualizar-todo.py
  python actualizar-todo.py --capturas --push
  python actualizar-todo.py --sin-fuentes --sin-clones   # rápido
"""
import argparse
import json
import os
import subprocess
import sys
import urllib.request
from datetime import datetime

BASE = os.path.dirname(os.path.abspath(__file__))
MONOREPO = os.path.dirname(BASE)
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

FUENTES = {
    "awesome-jellyfin-readme": "https://raw.githubusercontent.com/awesome-jellyfin/awesome-jellyfin/main/README.md",
    "awesome-jellyfin-themes": "https://raw.githubusercontent.com/awesome-jellyfin/awesome-jellyfin/main/THEMES.md",
}


def correr(cmd, cwd=None, timeout=1800):
    print("$", " ".join(cmd), flush=True)
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True,
                       timeout=timeout)
    salida = (r.stdout or "") + (r.stderr or "")
    print("\n".join(salida.strip().splitlines()[-6:]), flush=True)
    return r


def commit_actual(cwd):
    r = subprocess.run(["git", "rev-parse", "HEAD"], cwd=cwd,
                       capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--destino-clones", default=r"F:\civerplay-catalogo\clones")
    ap.add_argument("--sin-clones", action="store_true")
    ap.add_argument("--sin-fuentes", action="store_true")
    ap.add_argument("--capturas", action="store_true")
    ap.add_argument("--push", action="store_true")
    args = ap.parse_args()

    estado = {"fecha": datetime.now().isoformat(timespec="seconds"),
              "pasos": {}, "cambios": []}
    commit_antes = commit_actual(MONOREPO)

    # 1. pull del monorepo
    r = correr(["git", "pull", "--ff-only"], cwd=MONOREPO, timeout=300)
    estado["pasos"]["pull_monorepo"] = "ok" if r.returncode == 0 else "divergencia-o-error"
    if r.returncode != 0:
        estado["cambios"].append("pull del monorepo no fue fast-forward: revisar divergencia, no se sobrescribió nada")
    commit_despues = commit_actual(MONOREPO)
    if commit_antes != commit_despues:
        estado["cambios"].append(f"monorepo {str(commit_antes)[:8]} -> {str(commit_despues)[:8]}")

    # 2. clones
    if not args.sin_clones and os.path.isdir(args.destino_clones):
        r = correr([sys.executable, os.path.join(BASE, "clonar-todo.py"),
                    "--destino", args.destino_clones, "--actualizar"])
        estado["pasos"]["clones"] = "ok" if r.returncode == 0 else "error"
    else:
        estado["pasos"]["clones"] = "omitido"

    # 3. fuentes + base + tabla
    if not args.sin_fuentes:
        hoy = datetime.now().strftime("%Y-%m-%d")
        for nombre, url in FUENTES.items():
            destino = os.path.join(BASE, "fuentes", f"{nombre}-{hoy}.md")
            try:
                datos = urllib.request.urlopen(url, timeout=60).read()
                anterior = None
                for f in sorted(os.listdir(os.path.join(BASE, "fuentes"))):
                    if f.startswith(nombre):
                        anterior = os.path.join(BASE, "fuentes", f)
                if anterior and open(anterior, "rb").read() == datos:
                    print(f"fuente {nombre}: sin cambios")
                else:
                    open(destino, "wb").write(datos)
                    estado["cambios"].append(f"fuente {nombre} actualizada ({len(datos)} B)")
                    print(f"fuente {nombre}: actualizada {len(datos)} B")
            except Exception as e:
                estado["cambios"].append(f"fuente {nombre}: no se pudo descargar ({e}); se sigue con la local")
        r = correr([sys.executable, os.path.join(BASE, "importar-fuentes.py")])
        estado["pasos"]["base"] = "ok" if r.returncode == 0 else "error"
        r = correr([sys.executable, os.path.join(BASE, "generar-tabla.py")])
        estado["pasos"]["tabla"] = "ok" if r.returncode == 0 else "error"
    else:
        estado["pasos"]["fuentes"] = "omitido"

    # 4. enciclopedia
    r = correr([sys.executable, os.path.join(
        MONOREPO, "jellyfin-capturas", "enciclopedia.py")])
    estado["pasos"]["enciclopedia"] = "ok" if r.returncode == 0 else "error"

    # 5. capturas públicas
    if args.capturas:
        r = correr([sys.executable, os.path.join(
            MONOREPO, "jellyfin-capturas", "capturar.py"),
            "--pantallas", "publicas", "--resoluciones", "desktop-1920,mobile-390"])
        estado["pasos"]["capturas"] = "ok" if r.returncode == 0 else "error"

    # 6. estado visible
    db = json.load(open(os.path.join(BASE, "catalogo.json"), encoding="utf-8"))
    estado["catalogo"] = {"total": db["total"], "actualizada": db["actualizada"]}
    estado["commit_monorepo"] = commit_actual(MONOREPO)
    inv = os.path.join(args.destino_clones, "inventario-clones.json")
    if os.path.isfile(inv):
        d = json.load(open(inv, encoding="utf-8"))
        ok = [v for v in d["clones"].values() if v["estado"] == "ok"]
        estado["clones"] = {"ok": len(ok),
                            "gb": round(sum(v.get("bytes", 0) for v in ok) / 1e9, 2),
                            "libre_gb": d.get("libre_ahora_gb")}
    with open(os.path.join(BASE, "estado.json"), "w", encoding="utf-8") as f:
        json.dump(estado, f, ensure_ascii=False, indent=1)
    print(json.dumps(estado, ensure_ascii=False, indent=1))

    # 7. push opcional
    if args.push:
        correr(["git", "add", "-A"], cwd=MONOREPO)
        correr(["git", "commit", "-m",
                f"actualizacion {estado['fecha'][:16]}: catalogo {db['total']}, clones {estado.get('clones', {}).get('ok', '?')}"],
               cwd=MONOREPO)
        r = correr(["git", "push"], cwd=MONOREPO, timeout=600)
        estado["pasos"]["push"] = "ok" if r.returncode == 0 else "error"
        recibo = correr(["git", "ls-remote", "origin", "HEAD"], cwd=MONOREPO)
        print("RECIBO:", recibo.stdout.strip(), "| HEAD local:",
              commit_actual(MONOREPO))


if __name__ == "__main__":
    main()
