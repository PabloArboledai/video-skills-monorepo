#!/usr/bin/env python3
"""Frente 3 evidencia total: play fresco estratificado Drive/Nube/local.

Corre EN Lenovo contra 127.0.0.1:8096. Solo lectura: API key de DB
(key_desde_db), NO autentica usuario capturas (no rota su clave, no pisa
el lock del relevo 7 película-por-película), sin favoritos ni escritura
en Jellyfin. Secuencial 1 a 1 con pausa y guarda de RAM libre.

Clasificación por biblioteca+ruta (Path/MediaSource):
  local = disco físico (F:\\Peliculas, D:, E:, G:...)
  Drive = montes rclone de Drive (C:\\media\\cloud_*)
  Nube  = .strm / Protocol Http remoto (streaming sin archivo local)
Por título: detalle API, portada Primary, PlaybackInfo, frame directo
ffmpeg (luma/desviación medidas) en dos segundos (avance = diff media),
audio volumedetect dB, pistas audio/subs, arranque ms, error exacto.
Excluye ids ya probados (resultados.jsonl del relevo) y en cola.
Salida en D:\\civerplay-evidencia-frente3\\ (nunca C:, nunca temporales).
"""
import argparse, ctypes, json, os, random, sys, time, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prueba_reproduccion import (api, key_desde_db, ahora, ffmpeg,
                                 elegir_audio, info_pista,
                                 slug, sanear, guardar_captura_meta)
import subprocess as _sp
from prueba_reproduccion import FFMPEG

def stats_frame(url, token, segundo, ruta_jpg, timeout=15):
    cab = f'Authorization: MediaBrowser Token="{token}"\r\n'
    p, ms = ffmpeg(["-headers", cab, "-ss", str(segundo), "-i", url,
                    "-frames:v", "1", "-vf", "scale=640:-2", "-q:v", "4",
                    "-y", ruta_jpg], timeout=timeout)
    if p.returncode != 0 or not os.path.exists(ruta_jpg):
        return {"ok": False, "ms": ms, "error": (p.stderr or "")[-400:]}
    pb = _sp.run([FFMPEG, "-hide_banner", "-loglevel", "error", "-i", ruta_jpg,
                  "-vf", "scale=160:90,format=gray", "-f", "rawvideo", "-"],
                 capture_output=True, timeout=15)
    raw = pb.stdout
    if not raw:
        return {"ok": False, "ms": ms, "error": "frame sin píxeles"}
    media = sum(raw) / len(raw)
    var = sum((b - media) ** 2 for b in raw) / len(raw)
    return {"ok": True, "ms": ms, "luminancia_media": round(media, 2),
            "desviacion": round(var ** 0.5, 2), "negra": media <= 8,
            "captura": guardar_captura_meta(ruta_jpg), "_raw": raw}

def audio_stats(url, token, segundo, timeout=12):
    import re as _re
    cab = f'Authorization: MediaBrowser Token="{token}"\r\n'
    p, ms = ffmpeg(["-headers", cab, "-ss", str(segundo), "-i", url,
                    "-t", "8", "-vn", "-af", "volumedetect", "-f", "null", "-"],
                   timeout=timeout)
    m = _re.search(r"mean_volume:\s*(-?[\d.]+) dB", p.stderr or "")
    mx = _re.search(r"max_volume:\s*(-?[\d.]+) dB", p.stderr or "")
    if not m:
        return {"ok": False, "ms": ms, "error": (p.stderr or "")[-400:]}
    return {"ok": True, "ms": ms, "mean_volume_db": float(m.group(1)),
            "max_volume_db": float(mx.group(1)) if mx else None,
            "silencio": float(m.group(1)) <= -60}

def ram_libre_gb():
    class MS(ctypes.Structure):
        _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
    ms = MS(); ms.dwLength = ctypes.sizeof(MS)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(ms))
    return round(ms.ullAvailPhys / 1e9, 2)

def clasificar(path, protocolo, biblioteca=None):
    # Taxonomía viva 12:55 MST: local=F:\Peliculas (59), Drive=cloud_movies*
    # (en Drive + cuentas), Nube=cloud_todas (en la Nube) + Catálogo .strm.
    lib = (biblioteca or "").lower()
    p = (path or "").replace("/", "\\").lower()
    if "en la nube" in lib or "catálogo" in lib or "catalogo" in lib:
        return "Nube"
    if "cloud_movies" in p or "en drive" in lib:
        return "Drive"
    if "cloud_todas" in p or p.endswith(".strm") or (protocolo or "").lower() == "http":
        return "Nube"
    if "cloud_" in p:
        return "Drive"
    return "local"

def ruta_corta(path):
    p = path or ""
    partes = p.replace("/", "\\").split("\\")
    return "\\".join(partes[:3]) + ("\\…" if len(partes) > 3 else "")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", default="http://127.0.0.1:8096")
    ap.add_argument("--db", default=r"D:\civer_media\data\data\jellyfin.db")
    ap.add_argument("--salida", default=r"D:\civerplay-evidencia-frente3")
    ap.add_argument("--por-fuente", type=int, default=30)
    ap.add_argument("--pausa", type=float, default=4.0)
    ap.add_argument("--excluir", default="")
    ap.add_argument("--resultados-relevo", default=r"D:\civerplay-prueba-reproduccion\resultados.jsonl")
    ap.add_argument("--solo-inventario", action="store_true")
    ap.add_argument("--semilla", type=int, default=20261212)
    args = ap.parse_args()
    if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    os.makedirs(os.path.join(args.salida, "capturas"), exist_ok=True)
    key = key_desde_db(args.db)
    if not key:
        raise SystemExit("sin API key en DB")
    base = args.base_url
    print(f"frente3 {ahora()} RAMlibre={ram_libre_gb()}GB", flush=True)

    # Bibliotecas en vivo
    libs = []
    try:
        vf, ms, _ = api(base, "/Library/VirtualFolders", token=key, timeout=30)
        for v in vf:
            libs.append({"nombre": v.get("Name"), "id": v.get("ItemId"),
                         "tipo": v.get("CollectionType"),
                         "rutas": v.get("Locations")})
        print("bibliotecas:", json.dumps(libs, ensure_ascii=False), flush=True)
    except Exception as e:
        print("VirtualFolders error:", sanear(e), flush=True)
    with open(os.path.join(args.salida, "bibliotecas.json"), "w", encoding="utf-8") as f:
        json.dump({"fecha": ahora(), "bibliotecas": libs}, f, ensure_ascii=False, indent=1)
    if args.solo_inventario:
        # muestra de rutas por biblioteca de películas
        for lib in libs:
            if lib["tipo"] != "movies" or not lib["id"]:
                continue
            try:
                q = urllib.parse.quote("Path,MediaSources,MediaStreams,ParentId", safe=",")
                res, ms, _ = api(base, f"/Items?ParentId={lib['id']}&IncludeItemTypes=Movie"
                                 f"&Recursive=true&Limit=8&SortBy=Random&Fields={q}"
                                 "&EnableUserData=false", token=key, timeout=60)
                print(f"LIB {lib['nombre']} total={res.get('TotalRecordCount')} ms={ms}", flush=True)
                for i in res.get("Items") or []:
                    fu = (i.get("MediaSources") or [{}])[0]
                    print("  ", clasificar(i.get("Path"), fu.get("Protocol"), lib["nombre"]),
                          "|", ruta_corta(i.get("Path")), "| proto=", fu.get("Protocol"),
                          "|", i.get("Name"), i.get("ProductionYear"), flush=True)
            except Exception as e:
                print("muestra error", lib["nombre"], sanear(e), flush=True)
        return

    # Exclusiones: probadas relevo + cola candidatas
    excluir = set()
    if os.path.exists(args.resultados_relevo):
        for linea in open(args.resultados_relevo, encoding="utf-8", errors="ignore"):
            try: excluir.add(json.loads(linea)["id"])
            except Exception: pass
    if args.excluir and os.path.exists(args.excluir):
        excluir |= set(json.load(open(args.excluir, encoding="utf-8")))
    hechos = set()
    ruta_res = os.path.join(args.salida, "resultados-frente3.jsonl")
    if os.path.exists(ruta_res):
        for linea in open(ruta_res, encoding="utf-8", errors="ignore"):
            try: hechos.add(json.loads(linea)["id"])
            except Exception: pass
    print(f"excluidos={len(excluir)} hechos_frente3={len(hechos)}", flush=True)
    # uid para detalle con MediaSources (API key sola no los trae); solo lectura
    usuarios, _, _ = api(base, "/Users", token=key, timeout=30)
    uid = usuarios[0]["Id"] if usuarios else None
    print(f"uid_detalle={'ok' if uid else 'sin-usuarios'}", flush=True)

    ruta_sel = os.path.join(args.salida, "seleccion.json")
    orden = None
    if os.path.exists(ruta_sel):
        guardada = json.load(open(ruta_sel, encoding="utf-8"))
        orden = [i for i in guardada if i["Id"] not in hechos and i["Id"] not in excluir]
        print(f"seleccion cache: {len(guardada)} total, quedan {len(orden)}", flush=True)
        if not orden:
            orden = None
    if orden is not None:
        pass
    else:
        orden = _seleccionar(base, key, libs, excluir, hechos, args)
        with open(ruta_sel, "w", encoding="utf-8") as f:
            json.dump(orden, f, ensure_ascii=False)
    _correr(base, key, orden, args)
    print("FIN FRENTE3", ahora(), flush=True)

def _correr(base, key, orden, args):
    ruta_res = os.path.join(args.salida, "resultados-frente3.jsonl")
    usuarios, _, _ = api(base, "/Users", token=key, timeout=30)
    uid = usuarios[0]["Id"] if usuarios else None
    with open(ruta_res, "a", encoding="utf-8") as salida:
        for n, item in enumerate(orden, 1):
            while ram_libre_gb() < 0.5:
                print(f"RAM baja {ram_libre_gb()}GB, pausa 30s {ahora()}", flush=True)
                time.sleep(30)
            r = probar(base, key, item, args.salida, uid)
            r["n"] = n; r["ram_libre_gb"] = ram_libre_gb()
            salida.write(json.dumps(r, ensure_ascii=False) + "\n"); salida.flush()
            print(f"[{n}/{len(orden)}] {r['fuente']} {r['veredicto']} {r['titulo']} ({r.get('ano')}) "
                  f"luma={(r.get('frame') or {}).get('luminancia_media')} "
                  f"audio_db={(r.get('audio') or {}).get('mean_volume_db')} "
                  f"arranque_ms={r.get('ms_arranque')} RAM={r['ram_libre_gb']}GB", flush=True)
            time.sleep(args.pausa)

def _seleccionar(base, key, libs, excluir, hechos, args):
    # Pool aleatorio amplio por biblioteca de películas, clasificado por ruta
    rng = random.Random(args.semilla)
    pool = {"Drive": [], "Nube": [], "local": []}
    vistos = set()
    for lib in libs:
        if lib["tipo"] != "movies" or not lib["id"]:
            continue
        for intento in range(3):
            try:
                q = urllib.parse.quote("Path,MediaStreams,ImageTags,ParentId", safe=",")
                res, ms, _ = api(base, f"/Items?ParentId={lib['id']}&IncludeItemTypes=Movie"
                                 f"&Recursive=true&Limit=600&SortBy=Random&Fields={q}"
                                 "&EnableUserData=false", token=key, timeout=90)
                print(f"pool {lib['nombre']} intento{intento} items={len(res.get('Items') or [])} "
                      f"total={res.get('TotalRecordCount')} ms={ms}", flush=True)
                for i in res.get("Items") or []:
                    if i["Id"] in vistos or i["Id"] in excluir or i["Id"] in hechos:
                        continue
                    if (i.get("Path") or "").lower().startswith(r"d:\civer_media\data"):
                        continue  # colecciones BoxSet, no película reproducible
                    vistos.add(i["Id"])
                    pistas = i.get("MediaStreams") or []
                    i["_lib"] = lib["nombre"]
                    i["_fuente"] = clasificar(i.get("Path"), None, lib["nombre"])
                    i["_audios"] = sum(1 for p in pistas if p.get("Type") == "Audio")
                    i["_subs"] = sum(1 for p in pistas if p.get("Type") == "Subtitle")
                    i["_portada"] = bool((i.get("ImageTags") or {}).get("Primary"))
                    pool[i["_fuente"]].append(i)
                break
            except Exception as e:
                print("pool error", lib["nombre"], sanear(e), flush=True)
                time.sleep(10)
    for fte, items in pool.items():
        con = sum(1 for i in items if i["_audios"])
        print(f"POOL {fte}={len(items)} con_audio={con} con_portada="
              f"{sum(1 for i in items if i['_portada'])}", flush=True)

    # Selección estratificada: 2/3 con audio (si hay), 1/3 aleatoria del resto
    seleccion = []
    for fte in ("Drive", "Nube", "local"):
        items = pool[fte][:]
        rng.shuffle(items)
        con = sorted([i for i in items if i["_audios"] or i["_portada"]],
                     key=lambda i: -(i["_audios"] * 2 + i["_portada"]))
        sin = [i for i in items if not i["_audios"] and not i["_portada"]]
        n_con = min(len(con), (args.por_fuente * 2 + 2) // 3)
        elegidos = con[:n_con] + sin[:args.por_fuente - n_con]
        if len(elegidos) < args.por_fuente:
            resto = [i for i in items if i not in elegidos]
            elegidos += resto[:args.por_fuente - len(elegidos)]
        print(f"SELECCION {fte}={len(elegidos)} (con_audio={sum(1 for i in elegidos if i['_audios'])})", flush=True)
        seleccion += elegidos
    # intercalar fuentes para no martillar una sola ruta
    por = {f: [i for i in seleccion if i["_fuente"] == f] for f in ("Drive", "Nube", "local")}
    orden = []
    while any(por.values()):
        for f in ("local", "Drive", "Nube"):
            if por[f]: orden.append(por[f].pop(0))

    return orden

def probar(base, key, item0, salida, uid=None):
    t0 = time.time()
    item_id = item0["Id"]
    r = {"id": item_id, "titulo": item0.get("Name"), "ano": item0.get("ProductionYear"),
         "biblioteca": item0.get("_lib"), "fuente": item0.get("_fuente"),
         "ruta_corta": ruta_corta(item0.get("Path")), "fecha": ahora(), "errores": []}
    try:
        ruta_det = (f"/Users/{uid}/Items/{item_id}" if uid else f"/Items/{item_id}")
        item, ms_det, _ = api(base, ruta_det + "?Fields=MediaStreams,MediaSources,Path,Overview",
                              token=key, timeout=30)
        r["ms_detalle_api"] = ms_det
        r["titulo"] = item.get("Name") or r["titulo"]
        r["ano"] = item.get("ProductionYear") or r["ano"]
    except Exception as e:
        item = item0; r["errores"].append(sanear(f"detalle: {e}"))
    prefijo = f"{r['fuente'].lower()}-{slug(r['titulo'])}-{r['ano'] or 's-a'}-{item_id[:8]}"
    dir_cap = os.path.join(salida, "capturas")
    # portada / detalle visual
    try:
        img, ms_img, _ = api(base, f"/Items/{item_id}/Images/Primary?maxWidth=640&quality=80",
                             token=key, timeout=30, crudo=True)
        ruta_p = os.path.join(dir_cap, prefijo + "__portada.jpg")
        open(ruta_p, "wb").write(img)
        r["portada"] = guardar_captura_meta(ruta_p); r["ms_portada"] = ms_img
    except Exception as e:
        r["portada"] = None; r["errores"].append(sanear(f"portada: {e}"))
    fuentes = item.get("MediaSources") or []
    if not fuentes:
        r["veredicto"] = "🔴 sin fuente reproducible"; r["errores"].append("MediaSources vacío")
        r["ms_total"] = int((time.time() - t0) * 1000); return r
    fuente = fuentes[0]; msid = fuente["Id"]
    r["fuente"] = clasificar(item.get("Path") or item0.get("Path"), fuente.get("Protocol"), r["biblioteca"])
    r["protocolo"] = fuente.get("Protocol"); r["contenedor"] = fuente.get("Container")
    r["ruta_corta"] = ruta_corta(item.get("Path") or item0.get("Path"))
    pistas = fuente.get("MediaStreams") or item.get("MediaStreams") or []
    audios = [p for p in pistas if p.get("Type") == "Audio"]
    subs = [p for p in pistas if p.get("Type") == "Subtitle"]
    r["audios"] = [info_pista(p) for p in audios]
    r["subtitulos_pistas"] = [info_pista(p) for p in subs]
    audio, motivo = elegir_audio(audios)
    r["audio_elegido"] = info_pista(audio); r["audio_motivo"] = motivo
    dur_s = (item.get("RunTimeTicks") or 0) / 10_000_000
    r["duracion_s"] = round(dur_s)
    seg = int(min(max(dur_s * 0.1, 30), 180)) if dur_s else 60
    r["segundo_frame"] = seg
    # PlaybackInfo (arranque API, sin usuario: solo lectura)
    try:
        pb, ms_pb, _ = api(base, f"/Items/{item_id}/PlaybackInfo", token=key,
                           datos={"MediaSourceId": msid, "MaxStreamingBitrate": 20_000_000},
                           timeout=8)
        r["ms_playbackinfo"] = ms_pb
        r["playbackinfo_fuentes"] = len(pb.get("MediaSources") or [])
    except Exception as e:
        r["errores"].append(sanear(f"PlaybackInfo: {e}"))
    url = f"{base}/Videos/{item_id}/stream?MediaSourceId={msid}&Static=true"
    t_arr = time.time()
    f1 = stats_frame(url, key, seg, os.path.join(dir_cap, prefijo + "__frame.jpg"))
    r["ms_arranque"] = int((time.time() - t_arr) * 1000)
    raw1 = f1.pop("_raw", None)
    if f1.get("ok") and f1.get("negra"):
        fa = stats_frame(url, key, seg + 120, os.path.join(dir_cap, prefijo + "__frame-alt.jpg"))
        fa.pop("_raw", None)
        r["frame_reintento"] = {k: v for k, v in fa.items() if k != "captura"}
        if fa.get("ok") and not fa.get("negra"):
            f1 = fa
    r["frame"] = f1
    if f1.get("ok"):
        f2 = stats_frame(url, key, seg + 20, os.path.join(dir_cap, prefijo + "__frame2.jpg"))
        raw2 = f2.pop("_raw", None)
        r["frame2"] = {k: v for k, v in f2.items() if k != "captura"}
        if raw1 and raw2 and len(raw1) == len(raw2):
            r["avance_diff_media"] = round(sum(abs(a - b) for a, b in zip(raw1, raw2)) / len(raw1), 2)
    else:
        r["frame2"] = {"ok": False, "error": "no-aplica: primer frame falló"}
        r["errores"].append(sanear(f"frame: {(f1.get('error') or '')[-300:]}"))
    r["audio"] = audio_stats(url, key, seg) if audios else {"ok": False, "error": "sin pista de audio en MediaStreams"}
    if audios and not r["audio"].get("ok"):
        r["errores"].append(sanear(f"audio: {(r['audio'].get('error') or '')[-300:]}"))
    # subtítulos VTT real
    if subs:
        try:
            vtt, ms_vtt, _ = api(base, f"/Videos/{item_id}/{msid}/Subtitles/{subs[0]['Index']}/Stream.vtt",
                                 token=key, timeout=30, crudo=True)
            r["subtitulos"] = {"pista": info_pista(subs[0]), "ms_vtt": ms_vtt,
                               "bytes_vtt": len(vtt), "cues": vtt.decode("utf-8", "replace").count("-->")}
        except Exception as e:
            r["subtitulos"] = {"pista": info_pista(subs[0]), "error": sanear(e)}
    else:
        r["subtitulos"] = {"no_aplica": "sin pista de subtítulos"}
    ok_img = bool(f1.get("ok") and not f1.get("negra"))
    ok_aud = bool(r["audio"].get("ok") and not r["audio"].get("silencio"))
    r["reproduce"] = ok_img and ok_aud
    if r["reproduce"]:
        r["veredicto"] = "🟢 reproduce"
    elif ok_img and not audios:
        r["veredicto"] = "🟡 imagen sin pista de audio"
    elif ok_img:
        r["veredicto"] = "🟡 imagen sin audio audible"
    elif f1.get("ok") and f1.get("negra"):
        r["veredicto"] = "🔴 imagen negra medida"
    else:
        r["veredicto"] = "🔴 no reproduce"
    r["ms_total"] = int((time.time() - t0) * 1000)
    return r

if __name__ == "__main__":
    main()
