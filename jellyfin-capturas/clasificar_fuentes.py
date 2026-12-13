#!/usr/bin/env python3
"""Clasifica películas CiverPlay/Jellyfin por fuente (solo lectura).

Corre EN Lenovo contra http://127.0.0.1:8096 con la API key de la DB
(key_desde_db): no autentica usuario capturas, no toca configuración.

Modos:
  --bibliotecas           lista bibliotecas (VirtualFolders) con ubicaciones
  --ids-file ids.json     detalle Path/ParentId/Ancestors de esos ids
  --biblioteca-id <id>    todas las películas de una biblioteca (id+Path)
Salida JSONL en --salida. Rutas saneadas: sin userinfo en URLs.
"""
import argparse
import json
import os
import re
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prueba_reproduccion import api, key_desde_db  # noqa: E402


def sanear(ruta):
    if not ruta:
        return ruta
    # quita usuario:clave@ en URLs, nunca exponer credenciales en rutas
    return re.sub(r"(://)[^/@\s]+@", r"\1***@", str(ruta))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", default="http://127.0.0.1:8096")
    ap.add_argument("--db", default=r"D:\civer_media\data\data\jellyfin.db")
    ap.add_argument("--salida", required=True)
    ap.add_argument("--bibliotecas", action="store_true")
    ap.add_argument("--ids-file", default=None)
    ap.add_argument("--biblioteca-id", default=None)
    ap.add_argument("--reconciliar", action="store_true",
                    help="conteos por tipo/biblioteca + usuarios no-admin")
    args = ap.parse_args()
    if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    os.makedirs(os.path.dirname(os.path.abspath(args.salida)), exist_ok=True)
    key = key_desde_db(args.db)
    if not key:
        raise SystemExit("sin API key en DB")
    base = args.base_url
    salida = open(args.salida, "w", encoding="utf-8")

    def emite(obj):
        salida.write(json.dumps(obj, ensure_ascii=False) + "\n")
        salida.flush()

    if args.bibliotecas:
        for ruta in ("/Library/VirtualFolders",
                     "/Items?IncludeItemTypes=CollectionFolder&Recursive=false"
                     "&Fields=Path"):
            try:
                res, ms, st = api(base, ruta, token=key, timeout=30)
                emite({"endpoint": ruta, "status": st, "ms": ms,
                       "datos": json.loads(re.sub(
                           r"(://)[^/@\s\"]+@", r"\1***@",
                           json.dumps(res, ensure_ascii=False)))})
                print(f"bibliotecas {ruta} status={st} ms={ms}", flush=True)
            except Exception as e:
                emite({"endpoint": ruta, "error": str(e)[:200]})
                print(f"bibliotecas {ruta} ERROR {e}", flush=True)

    if args.ids_file:
        ids = json.load(open(args.ids_file, encoding="utf-8"))
        if isinstance(ids, dict):
            ids = ids.get("ids") or list(ids)
        print(f"ids a clasificar: {len(ids)}", flush=True)
        for i in range(0, len(ids), 50):
            lote = ids[i:i + 50]
            q = urllib.parse.quote("Path,ParentId,MediaSources", safe=",")
            res, ms, st = api(
                base, "/Items?Ids=" + ",".join(lote) + f"&Fields={q}",
                token=key, timeout=60)
            items = {x["Id"]: x for x in (res.get("Items") or [])}
            for id_ in lote:
                x = items.get(id_)
                if not x:
                    emite({"id": id_, "error": "no_encontrado"})
                    continue
                ancestros = []
                try:
                    anc, _, _ = api(base, f"/Items/{id_}/Ancestors",
                                    token=key, timeout=30)
                    ancestros = [{"id": a.get("Id"), "nombre": a.get("Name"),
                                  "tipo": a.get("Type"),
                                  "path": sanear(a.get("Path"))}
                                 for a in (anc if isinstance(anc, list)
                                           else [])]
                except Exception as e:
                    ancestros = [{"error": str(e)[:150]}]
                fuentes = [{"path": sanear(f.get("Path")),
                            "protocolo": f.get("Protocol"),
                            "contenedor": f.get("Container")}
                           for f in (x.get("MediaSources") or [])]
                emite({"id": id_, "titulo": x.get("Name"),
                       "ano": x.get("ProductionYear"),
                       "path": sanear(x.get("Path")),
                       "parent": x.get("ParentId"),
                       "ancestros": ancestros, "fuentes": fuentes})
            print(f"clasificados {min(i + 50, len(ids))}/{len(ids)} "
                  f"ms={ms}", flush=True)

    if args.biblioteca_id:
        desde, total = 0, None
        while total is None or desde < total:
            q = urllib.parse.quote("Path,ParentId", safe=",")
            res, ms, st = api(
                base, "/Items?IncludeItemTypes=Movie&Recursive=true"
                f"&ParentId={args.biblioteca_id}&StartIndex={desde}"
                f"&Limit=200&SortBy=SortName&Fields={q}"
                "&EnableUserData=false", token=key, timeout=60)
            total = res.get("TotalRecordCount") or 0
            items = res.get("Items") or []
            if not items:
                break
            for x in items:
                emite({"id": x["Id"], "titulo": x.get("Name"),
                       "ano": x.get("ProductionYear"),
                       "path": sanear(x.get("Path")),
                       "parent": x.get("ParentId")})
            desde += len(items)
            print(f"biblioteca {desde}/{total} ms={ms}", flush=True)

    if args.reconciliar:
        tipos = ["Movie", "Series", "Episode", "BoxSet", "Folder",
                 "CollectionFolder", "Video", "Audio", "Photo"]
        res, ms, st = api(base, "/Library/VirtualFolders", token=key,
                          timeout=30)
        bibliotecas = res if isinstance(res, list) else []
        for b in bibliotecas:
            conteos = {}
            for t in tipos:
                try:
                    r, _, _ = api(
                        base, f"/Items?ParentId={b.get('ItemId')}"
                        f"&Recursive=true&IncludeItemTypes={t}&Limit=0"
                        "&EnableUserData=false", token=key, timeout=60)
                    conteos[t] = r.get("TotalRecordCount")
                except Exception as e:
                    conteos[t] = f"ERROR {str(e)[:80]}"
            try:
                r, _, _ = api(
                    base, f"/Items?ParentId={b.get('ItemId')}"
                    "&Recursive=true&Limit=0&EnableUserData=false",
                    token=key, timeout=60)
                total_rec = r.get("TotalRecordCount")
            except Exception as e:
                total_rec = f"ERROR {str(e)[:80]}"
            try:
                r, _, _ = api(
                    base, f"/Items?ParentId={b.get('ItemId')}"
                    "&Recursive=false&Limit=0&EnableUserData=false",
                    token=key, timeout=60)
                total_dir = r.get("TotalRecordCount")
            except Exception as e:
                total_dir = f"ERROR {str(e)[:80]}"
            emite({"tipo_registro": "biblioteca", "nombre": b.get("Name"),
                   "collection_type": b.get("CollectionType"),
                   "ubicaciones": [sanear(u) for u in
                                   (b.get("Locations") or [])],
                   "item_id": b.get("ItemId"), "conteos": conteos,
                   "total_recursivo": total_rec,
                   "total_directo": total_dir})
            print(f"biblioteca {b.get('Name')} rec={total_rec} "
                  f"dir={total_dir} {conteos}", flush=True)
            # detalle completo solo de bibliotecas de disco chicas
            if isinstance(total_rec, int) and 0 < total_rec <= 400:
                desde = 0
                while desde < total_rec:
                    q = urllib.parse.quote("Path,ParentId,MediaSources",
                                           safe=",")
                    r, _, _ = api(
                        base, f"/Items?ParentId={b.get('ItemId')}"
                        "&Recursive=true&StartIndex=" + str(desde) +
                        f"&Limit=200&SortBy=SortName&Fields={q}"
                        "&EnableUserData=false", token=key, timeout=60)
                    items = r.get("Items") or []
                    if not items:
                        break
                    for x in items:
                        emite({"tipo_registro": "item_biblioteca_chica",
                               "biblioteca": b.get("Name"),
                               "id": x.get("Id"), "titulo": x.get("Name"),
                               "ano": x.get("ProductionYear"),
                               "tipo": x.get("Type"),
                               "path": sanear(x.get("Path")),
                               "parent": x.get("ParentId"),
                               "n_fuentes": len(x.get("MediaSources")
                                                or [])})
                    desde += len(items)
        # usuarios: solo nombre/admin/carpetas habilitadas, sin credenciales
        try:
            res, ms, st = api(base, "/Users", token=key, timeout=30)
            for u in (res if isinstance(res, list) else []):
                pol = u.get("Policy") or {}
                emite({"tipo_registro": "usuario",
                       "nombre": u.get("Name"),
                       "admin": pol.get("IsAdministrator"),
                       "enable_all_folders": pol.get("EnableAllFolders"),
                       "enabled_folders": pol.get("EnabledFolders")})
                print(f"usuario {u.get('Name')} "
                      f"admin={pol.get('IsAdministrator')} "
                      f"all={pol.get('EnableAllFolders')} "
                      f"folders={pol.get('EnabledFolders')}", flush=True)
        except Exception as e:
            emite({"tipo_registro": "usuario_error",
                   "error": str(e)[:200]})
            print(f"usuarios ERROR {e}", flush=True)

    salida.close()
    print("FIN clasificar_fuentes", flush=True)


if __name__ == "__main__":
    main()
