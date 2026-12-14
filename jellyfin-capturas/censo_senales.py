#!/usr/bin/env python3
"""Censo de señales de toda la biblioteca de películas CiverPlay/Jellyfin.

Corre EN Lenovo contra http://127.0.0.1:8096 usando solo la API key de la
DB (key_desde_db de prueba_reproduccion): NO autentica el usuario capturas,
no rota su clave, no toca configuración. Solo lectura.

Por película registra señales validadas contra reproducción real en los
relevos 1-5: pista de audio en MediaStreams (sin audio = 0/999 reproducen),
portada (ImageTags Primary), subtítulos, extensión del Path (.strm/.mp4/…)
y ParentId. Paginado secuencial ligero (Limit configurable), reanudable:
si el JSONL de salida ya tiene ids, los salta.

Salida: <salida>/censo-senales.jsonl + <salida>/censo-resumen.json
Uso: python censo_senales.py --salida D:\\civerplay-prueba-reproduccion [--limite N]
"""
import argparse
import json
import os
import sys
import time
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prueba_reproduccion import api, key_desde_db, ahora  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", default="http://127.0.0.1:8096")
    ap.add_argument("--db", default=r"D:\civer_media\data\data\jellyfin.db")
    ap.add_argument("--salida", required=True)
    ap.add_argument("--limite", type=int, default=0, help="0 = todas")
    ap.add_argument("--pagina", type=int, default=200)
    ap.add_argument("--desde", type=int, default=-1,
                    help="-1 = desde el conteo ya registrado")
    args = ap.parse_args()
    if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    os.makedirs(args.salida, exist_ok=True)
    key = key_desde_db(args.db)
    if not key:
        raise SystemExit("sin API key en DB: " + args.db)
    base = args.base_url
    ruta = os.path.join(args.salida, "censo-senales.jsonl")
    hechos = set()
    if os.path.exists(ruta):
        with open(ruta, encoding="utf-8") as f:
            for linea in f:
                try:
                    hechos.add(json.loads(linea)["id"])
                except Exception:
                    pass
    print(f"censo: {len(hechos)} ya registrados, reanudando", flush=True)

    # Conteos rápidos por filtro (baratos, Limit=0)
    filtros = {}
    for nombre, extra in [
            ("total", ""), ("con_subtitulos", "&HasSubtitles=true"),
            ("con_trailer", "&HasTrailer=true")]:
        res, ms, _ = api(base, "/Items?IncludeItemTypes=Movie&Recursive=true"
                         "&Limit=0" + extra, token=key, timeout=60)
        filtros[nombre] = res.get("TotalRecordCount")
        print(f"filtro {nombre}={filtros[nombre]} ms={ms}", flush=True)

    total = filtros.get("total") or 0
    desde = len(hechos) if args.desde < 0 else args.desde
    nuevas = 0
    t0 = time.time()
    with open(ruta, "a", encoding="utf-8") as salida:
        while desde < total:
            if args.limite and nuevas >= args.limite:
                break
            limite = min(args.pagina, total - desde)
            if args.limite:
                limite = min(limite, args.limite - nuevas + len(hechos))
            q = urllib.parse.quote("Path,MediaStreams,ImageTags,ParentId",
                                   safe=",")
            res, ms, _ = api(
                base, "/Items?IncludeItemTypes=Movie&Recursive=true"
                f"&StartIndex={desde}&Limit={limite}&SortBy=SortName"
                f"&Fields={q}&EnableUserData=false",
                token=key, timeout=90)
            items = res.get("Items") or []
            if not items:
                break
            for i in items:
                if i["Id"] in hechos:
                    continue
                pistas = i.get("MediaStreams") or []
                audios = [p for p in pistas if p.get("Type") == "Audio"]
                subs = [p for p in pistas if p.get("Type") == "Subtitle"]
                ext = os.path.splitext(i.get("Path") or "")[1].lower() \
                    or "(sin ext)"
                salida.write(json.dumps({
                    "id": i["Id"], "titulo": i.get("Name"),
                    "ano": i.get("ProductionYear"), "ext": ext,
                    "audios": len(audios), "subtitulos": len(subs),
                    "portada": bool((i.get("ImageTags") or {}).get("Primary")),
                    "parent": i.get("ParentId"),
                }, ensure_ascii=False) + "\n")
                nuevas += 1
            salida.flush()
            desde += len(items)
            print(f"censo {desde}/{total} nuevas={nuevas} pagina_ms={ms} "
                  f"transcurrido_s={int(time.time()-t0)}", flush=True)

    # Resumen desde el JSONL completo
    conteo = {"total": 0, "con_audio": 0, "sin_audio": 0, "con_portada": 0,
              "sin_portada": 0, "con_subtitulos": 0, "multi_audio": 0,
              "candidatas_audio_portada": 0, "extensiones": {},
              "por_parent": {}}
    with open(ruta, encoding="utf-8") as f:
        for linea in f:
            try:
                r = json.loads(linea)
            except Exception:
                continue
            conteo["total"] += 1
            if r["audios"]:
                conteo["con_audio"] += 1
            else:
                conteo["sin_audio"] += 1
            if r["portada"]:
                conteo["con_portada"] += 1
            else:
                conteo["sin_portada"] += 1
            if r["subtitulos"]:
                conteo["con_subtitulos"] += 1
            if r["audios"] >= 2:
                conteo["multi_audio"] += 1
            if r["audios"] and r["portada"]:
                conteo["candidatas_audio_portada"] += 1
            conteo["extensiones"][r["ext"]] = \
                conteo["extensiones"].get(r["ext"], 0) + 1
            p = r.get("parent") or "(sin parent)"
            conteo["por_parent"][p] = conteo["por_parent"].get(p, 0) + 1
    resumen = {"fecha": ahora(), "filtros_api": filtros, "censo": conteo,
               "segundos": int(time.time() - t0)}
    with open(os.path.join(args.salida, "censo-resumen.json"), "w",
              encoding="utf-8") as f:
        json.dump(resumen, f, ensure_ascii=False, indent=1)
    print(json.dumps(resumen, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
