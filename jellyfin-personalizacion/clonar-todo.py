#!/usr/bin/env python3
"""clonar-todo.py — clona COMPLETO cada repo del catálogo de personalización.

Orden de Rubén 2026-12-11: "que clone todo de todo" + "que todo lo
tenga en la Lenovo" + "lo suba a monorepo también".

- Lee catalogo.json; por cada entrada con repo_github clona el repo
  completo (historial entero) en <destino>/<id>.
- Inventario en <destino>/inventario-clones.json: origen, commit
  clonado, licencia (leída del LICENSE del clon), tamaño, fecha, estado.
- Si ya existe: git pull --ff-only y actualiza el inventario.
- Guarda de disco: si el espacio libre baja del mínimo, para y reporta.
- Reanudable: se puede correr otra vez y sigue donde iba.

Uso (en Lenovo):
  python clonar-todo.py --destino F:\\civerplay-catalogo\\clones
  python clonar-todo.py --destino ... --limite 20      # tanda corta
  python clonar-todo.py --destino ... --tipos tema-completo,plugin-apariencia
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime

BASE = os.path.dirname(os.path.abspath(__file__))
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')


def correr(cmd, cwd=None, timeout=600):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True,
                          timeout=timeout)


def tamano_dir(ruta):
    total = 0
    for raiz, _, archivos in os.walk(ruta):
        for a in archivos:
            try:
                total += os.path.getsize(os.path.join(raiz, a))
            except OSError:
                pass
    return total


def licencia_de(ruta):
    for nombre in ("LICENSE", "LICENSE.md", "LICENSE.txt", "LICENCE",
                   "LICENSE-MIT", "COPYING"):
        p = os.path.join(ruta, nombre)
        if os.path.isfile(p):
            try:
                primera = open(p, encoding="utf-8", errors="ignore") \
                    .read(300).strip().splitlines()
                return primera[0][:80] if primera else nombre
            except OSError:
                return nombre
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--destino", required=True)
    ap.add_argument("--limite", type=int, default=0)
    ap.add_argument("--tipos", default=None)
    ap.add_argument("--min-libre-gb", type=float, default=20.0)
    ap.add_argument("--actualizar", action="store_true",
                    help="git pull en los ya clonados en vez de saltarlos")
    args = ap.parse_args()

    db = json.load(open(os.path.join(BASE, "catalogo.json"), encoding="utf-8"))
    entradas = [e for e in db["entradas"] if e["repo_github"]]
    if args.tipos:
        tipos = set(args.tipos.split(","))
        entradas = [e for e in entradas if e["tipo"] in tipos]
    os.makedirs(args.destino, exist_ok=True)
    ruta_inv = os.path.join(args.destino, "inventario-clones.json")
    inventario = {}
    if os.path.isfile(ruta_inv):
        inventario = json.load(open(ruta_inv, encoding="utf-8")).get("clones", {})

    libre_antes = shutil.disk_usage(args.destino).free
    print(f"Destino: {args.destino} | libre antes: {libre_antes/1e9:.1f} GB | "
          f"repos a clonar: {len(entradas)}", flush=True)
    hechos = 0
    for e in entradas:
        if args.limite and hechos >= args.limite:
            break
        previo = inventario.get(e["id"], {})
        if not args.actualizar and previo.get("estado") == "ok" and os.path.isdir(
                os.path.join(args.destino, e["id"], ".git")):
            continue  # ya clonado: reanudar sin re-hacer
        libre = shutil.disk_usage(args.destino).free
        if libre / 1e9 < args.min_libre_gb:
            print(f"PARADA por disco: {libre/1e9:.1f} GB libres < "
                  f"{args.min_libre_gb} GB mínimo", flush=True)
            break
        destino = os.path.join(args.destino, e["id"])
        t0 = time.time()
        if os.path.isdir(os.path.join(destino, ".git")):
            r = correr(["git", "pull", "--ff-only"], cwd=destino, timeout=300)
            accion = "pull" if r.returncode == 0 else "pull-fallo"
        else:
            url_clone = e["repo_github"].split("/tree/")[0].split("/blob/")[0]
            r = correr(["git", "clone", "--quiet", url_clone, destino],
                       timeout=900)
            accion = "clone" if r.returncode == 0 else "clone-fallo"
        if r.returncode != 0:
            inventario[e["id"]] = {
                "origen": e["repo_github"], "estado": accion,
                "error": (r.stderr or "")[-300:],
                "fecha": datetime.now().isoformat(timespec="seconds")}
            print(f"ERROR {e['id']}: {accion}", flush=True)
        else:
            commit = correr(["git", "rev-parse", "HEAD"], cwd=destino) \
                .stdout.strip()
            inventario[e["id"]] = {
                "origen": e["repo_github"], "estado": "ok", "accion": accion,
                "commit": commit, "licencia": licencia_de(destino),
                "bytes": tamano_dir(destino),
                "fecha": datetime.now().isoformat(timespec="seconds"),
                "ms": int((time.time() - t0) * 1000)}
            print(f"OK {e['id']}: {accion} {commit[:8]} "
                  f"{inventario[e['id']]['bytes']/1e6:.1f} MB", flush=True)
        hechos += 1
        with open(ruta_inv, "w", encoding="utf-8") as f:
            json.dump({"actualizado": datetime.now().isoformat(timespec="seconds"),
                       "destino": args.destino,
                       "libre_antes_gb": round(libre_antes / 1e9, 1),
                       "libre_ahora_gb": round(
                           shutil.disk_usage(args.destino).free / 1e9, 1),
                       "clones": inventario}, f, ensure_ascii=False, indent=1)

    ok = sum(1 for v in inventario.values() if v["estado"] == "ok")
    total_mb = sum(v.get("bytes", 0) for v in inventario.values()) / 1e6
    print(f"FIN tanda: {hechos} procesados | inventario {ok} OK | "
          f"{total_mb:.0f} MB en clones | libre ahora "
          f"{shutil.disk_usage(args.destino).free/1e9:.1f} GB", flush=True)


if __name__ == "__main__":
    main()
