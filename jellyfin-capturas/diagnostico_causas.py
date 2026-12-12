#!/usr/bin/env python3
"""Frente 4: causa raiz de no-reproduccion en muestra ya fallida. Solo lectura.

Por id: Path/MediaSources via API key DB, existencia en disco/montaje con
timeout por hilo (montaje muerto no cuelga), contenido .strm (host+ruta sin
query), ffprobe si el archivo local existe, PlaybackInfo cronometrado.
No autentica capturas, no toca config, no usa el lock del probador.
Uso: python diagnostico_causas.py --muestra muestra.json --salida D:\\...\\diag.jsonl
"""
import argparse, json, os, re, subprocess, sys, time, urllib.parse
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FTimeout
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prueba_reproduccion import api, key_desde_db, ahora  # noqa

FFPROBE = r"D:\Jellyfin\ffmpeg\ffprobe.exe"

def con_timeout(fn, seg):
    ex = ThreadPoolExecutor(max_workers=1)
    try:
        return ex.submit(fn).result(timeout=seg)
    except FTimeout:
        return {"timeout_s": seg}
    except Exception as e:
        return {"error": type(e).__name__ + ": " + str(e)[:160]}
    finally:
        ex.shutdown(wait=False)

def estado_ruta(ruta):
    def _():
        d = {"existe": os.path.exists(ruta)}
        padre = os.path.dirname(ruta)
        d["padre_existe"] = os.path.exists(padre)
        if d["existe"]:
            d["bytes"] = os.path.getsize(ruta)
        if d["padre_existe"]:
            try:
                d["hermanos"] = len(os.listdir(padre))
            except Exception as e:
                d["padre_error"] = str(e)[:120]
        return d
    return con_timeout(_ , 12)

def leer_strm(ruta):
    def _():
        with open(ruta, encoding="utf-8", errors="replace") as f:
            linea = f.readline().strip()
        u = urllib.parse.urlparse(linea)
        return {"es_url": bool(u.scheme), "host": u.hostname,
                "ruta_url": u.path[:160], "largo": len(linea)}
    return con_timeout(_, 12)

def probar_resolver(ruta):
    import urllib.request
    try:
        url = open(ruta, encoding="utf-8", errors="replace").readline().strip()
        req = urllib.request.Request(url, method="GET",
                                     headers={"Range": "bytes=0-1023"})
        t0 = time.time()
        with urllib.request.urlopen(req, timeout=20) as r:
            datos = r.read(1024)
            return {"status": r.status, "ms": int((time.time()-t0)*1000),
                    "bytes_leidos": len(datos),
                    "content_type": r.headers.get("Content-Type"),
                    "content_range": r.headers.get("Content-Range"),
                    "location_host": urllib.parse.urlparse(
                        r.headers.get("Location") or "").hostname}
    except Exception as e:
        return {"error": type(e).__name__ + ": " + str(e)[:160]}

def probe(ruta):
    try:
        r = subprocess.run([FFPROBE, "-v", "error", "-show_entries",
                            "stream=codec_type,codec_name",
                            "-of", "json", ruta],
                           capture_output=True, text=True, timeout=25)
        streams = json.loads(r.stdout or "{}").get("streams", [])
        return {"rc": r.returncode,
                "tipos": [s.get("codec_type") + ":" + str(s.get("codec_name"))
                          for s in streams],
                "stderr": r.stderr.strip()[:200]}
    except Exception as e:
        return {"error": type(e).__name__ + ": " + str(e)[:160]}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--muestra", required=True)
    ap.add_argument("--salida", required=True)
    ap.add_argument("--base-url", default="http://127.0.0.1:8096")
    ap.add_argument("--db", default=r"D:\civer_media\data\data\jellyfin.db")
    ap.add_argument("--probe-max", type=int, default=20)
    ap.add_argument("--pbi-por-grupo", type=int, default=99)
    args = ap.parse_args()
    if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    clave0 = key_desde_db(args.db)
    try:
        vf, ms, _ = api(args.base_url, "/Library/VirtualFolders", clave0, timeout=20)
        for lib in vf:
            print("BIBLIOTECA", lib.get("Name"), lib.get("Locations"), flush=True)
    except Exception as e:
        print("BIBLIOTECA error", str(e)[:160], flush=True)
    muestra = json.load(open(args.muestra, encoding="utf-8"))
    clave = key_desde_db(args.db)
    probes = 0; pbi_hechos = {}
    with open(args.salida, "w", encoding="utf-8") as out:
        for grupo, items in muestra.items():
            for it in items:
                fila = {"grupo": grupo, "id": it["id"],
                        "titulo": it.get("titulo"), "fecha": ahora()}
                try:
                    res0, ms, _ = api(args.base_url,
                        f"/Items?Ids={it['id']}&Fields=Path,MediaSources,MediaStreams,ImageTags",
                        clave, timeout=20)
                    res = (res0.get("Items") or [{}])[0]
                    fila["ms_detalle"] = ms
                    fila["path"] = res.get("Path")
                    fila["portada_tag"] = bool((res.get("ImageTags") or {}).get("Primary"))
                    fila["streams"] = [{k: s.get(k) for k in ("Type","Codec","Width","Height","DisplayTitle")} for s in res.get("MediaStreams") or []]
                    fila["fuentes"] = [{k: f.get(k) for k in
                        ("Protocol", "Container", "SupportsDirectPlay",
                         "SupportsTranscoding", "Size", "RunTimeTicks")}
                        for f in res.get("MediaSources") or []]
                    fila["fuente_paths"] = [f.get("Path") for f in res.get("MediaSources") or []]
                except Exception as e:
                    fila["error_detalle"] = str(e)[:200]
                ruta = fila.get("path")
                if ruta and not ruta.lower().startswith("http"):
                    fila["disco"] = estado_ruta(ruta)
                    if ruta.lower().endswith(".strm") and fila["disco"].get("existe"):
                        fila["strm"] = leer_strm(ruta)
                        fila["resolver"] = probar_resolver(ruta)
                    if (fila["disco"].get("existe") and probes < args.probe_max
                            and not ruta.lower().endswith(".strm")):
                        fila["ffprobe"] = probe(ruta); probes += 1
                if pbi_hechos.get(grupo, 0) >= args.pbi_por_grupo:
                    fila["playbackinfo"] = {"omitido": True}
                    out.write(json.dumps(fila, ensure_ascii=False) + "\n"); out.flush()
                    print(grupo, fila["titulo"], fila.get("path"), fila.get("disco"), flush=True)
                    continue
                pbi_hechos[grupo] = pbi_hechos.get(grupo, 0) + 1
                t0 = time.time()
                try:
                    res, ms, st = api(args.base_url,
                        f"/Items/{it['id']}/PlaybackInfo", clave,
                        {}, timeout=15)
                    fila["playbackinfo"] = {"ms": ms, "status": st,
                        "fuentes": len(res.get("MediaSources") or []),
                        "error_code": res.get("ErrorCode")}
                except Exception as e:
                    fila["playbackinfo"] = {"ms": int((time.time()-t0)*1000),
                                            "error": str(e)[:160]}
                out.write(json.dumps(fila, ensure_ascii=False) + "\n"); out.flush()
                print(grupo, fila["titulo"], fila.get("disco"),
                      fila.get("playbackinfo"), flush=True)
    print("FIN", ahora(), "probes", probes)

if __name__ == "__main__":
    main()
