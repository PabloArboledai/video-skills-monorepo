#!/usr/bin/env python3
"""consultar.py — CLI para consultar la base de datos de personalización Jellyfin.

Uso:
  python3 consultar.py resumen
  python3 consultar.py listar [--tipo TIPO] [--jf12] [--estado ESTADO]
  python3 consultar.py buscar <texto>
  python3 consultar.py ver <id>
  python3 consultar.py css <id>          # línea @import lista para pegar
  python3 consultar.py manifest <id>     # manifest oficial del autor

Tipos: tema-completo, skin-css, plugin-apariencia, plugin-general,
       herramienta, snippet, foro, guia, repo, pagina
Estados: sin-probar, probado-ok, roto, incompatible
"""
import json
import os
import sys
from collections import Counter

BASE = os.path.dirname(os.path.abspath(__file__))


def cargar():
    with open(os.path.join(BASE, "catalogo.json"), encoding="utf-8") as f:
        return json.load(f)


def semaforo(e):
    if e["estado_prueba"] == "probado-ok":
        return "🟢"
    if e["estado_prueba"] in ("roto", "incompatible"):
        return "🔴"
    if e["compat_jellyfin"]["jf12"] is True:
        return "🔵"
    if e["compat_jellyfin"]["jf12"] is False:
        return "🔴"
    return "🟠"


def resumen(db):
    es = db["entradas"]
    print(f"{db['nombre']}")
    print(f"Actualizada: {db['actualizada']} | Servidor objetivo: {db['servidor_objetivo']}")
    print(f"Total: {len(es)} entradas")
    for tipo, n in Counter(e["tipo"] for e in es).most_common():
        print(f"  {tipo}: {n}")
    print(f"  compat JF12 marcada: {sum(1 for e in es if e['compat_jellyfin']['jf12'] is True)}")
    print(f"  con manifest oficial: {sum(1 for e in es if e['manifest_url'])}")
    print(f"  con línea CSS lista: {sum(1 for e in es if e['css_import'])}")
    for estado, n in Counter(e["estado_prueba"] for e in es).most_common():
        print(f"  estado {estado}: {n}")


def listar(db, args):
    es = db["entradas"]
    if "--tipo" in args:
        tipo = args[args.index("--tipo") + 1]
        es = [e for e in es if e["tipo"] == tipo]
    if "--jf12" in args:
        es = [e for e in es if e["compat_jellyfin"]["jf12"] is True]
    if "--estado" in args:
        estado = args[args.index("--estado") + 1]
        es = [e for e in es if e["estado_prueba"] == estado]
    for e in es:
        print(f"{semaforo(e)} {e['id']:45s} {e['tipo']:18s} {e['nombre']}")
    print(f"-- {len(es)} entradas")


def buscar(db, texto):
    t = texto.lower()
    hits = [e for e in db["entradas"]
            if t in e["nombre"].lower()
            or t in (e["descripcion"] or "").lower()
            or t in e["categoria"].lower()]
    for e in hits:
        print(f"{semaforo(e)} {e['id']:45s} {e['tipo']:18s} {e['nombre']}")
    print(f"-- {len(hits)} resultados para '{texto}'")


def ver(db, id_):
    for e in db["entradas"]:
        if e["id"] == id_:
            print(json.dumps(e, ensure_ascii=False, indent=1))
            return
    print(f"sin entrada con id '{id_}' (usa buscar)")


def campo(db, id_, campo_):
    for e in db["entradas"]:
        if e["id"] == id_:
            valor = e.get(campo_)
            print(valor if valor else f"NO VERIFICADO: {id_} no tiene {campo_} en la base")
            return
    print(f"sin entrada con id '{id_}'")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    db = cargar()
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "resumen":
        resumen(db)
    elif cmd == "listar":
        listar(db, args)
    elif cmd == "buscar" and args:
        buscar(db, " ".join(args))
    elif cmd == "ver" and args:
        ver(db, args[0])
    elif cmd == "css" and args:
        campo(db, args[0], "css_import")
    elif cmd == "manifest" and args:
        campo(db, args[0], "manifest_url")
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
