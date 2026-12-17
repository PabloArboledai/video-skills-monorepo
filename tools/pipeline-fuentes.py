#!/usr/bin/env python3
"""Pipeline de fuentes Seerr->Radarr/Sonarr->descarga->importacion (HP One).

Solo fuentes de dominio publico verificables (Archive.org, marca CC0/PD).
No toca indexers manuales, no dispara busquedas en indexers, no descarga
copias no autorizadas. Idempotente: si el archivo ya existe con el tamano
esperado, no vuelve a descargar. Salida JSON sin secretos.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.parse
import urllib.request

HOME = os.path.expanduser("~")
ARR = os.path.join(HOME, "civerplay-arr")
DL = os.path.join(ARR, "downloads-fuentes")

# Catalogo de fuentes verificado: titulo en Radarr/Sonarr -> Archive.org PD.
CATALOGO = [
    {
        "tipo": "movie", "app": "radarr", "port": 7878, "tmdbId": 10331,
        "titulo": "Night of the Living Dead (1968)",
        "identifier": "NightOfTheLivingDead1968ColorizedGeorgeA.Romero",
        "archivo": "Night Of The Living Dead (1968 - Colorized - George A. Romero).mp4",
        "destino": "movies/Night of the Living Dead (1968)/"
                   "Night of the Living Dead (1968).mp4",
        "licencia": "CC publicdomain mark 1.0 (Archive.org)",
        "audio_idioma": "en", "audio_espanol": False,
        "subtitulos_espanol": True,
    },
    {
        "tipo": "tv", "app": "sonarr", "port": 8989, "tmdbId": 952,
        "titulo": "The Adventures of Ozzie & Harriet S04E13 The Gadget",
        "identifier": "Ozzie-Harriet--The_Gadget",
        "archivo": "OzzieHarriet0413_The_Gadget.mkv",
        "destino": "series/The Adventures of Ozzie & Harriet (1952)/Season 04/"
                   "The Adventures of Ozzie & Harriet - S04E13 - The Gadget.mkv",
        "licencia": "CC publicdomain mark 1.0 (Archive.org)",
        "audio_idioma": "en", "audio_espanol": False,
        "subtitulos_espanol": False,
    },
]


def key(app):
    txt = open(os.path.join(ARR, "config", app, "config.xml")).read()
    return re.search(r"<ApiKey>([^<]+)</ApiKey>", txt).group(1)


def api(port, app, path, method="GET", body=None):
    req = urllib.request.Request(
        f"http://127.0.0.1:{port}/api/v3{path}",
        data=json.dumps(body).encode() if body else None,
        headers={"X-Api-Key": key(app), "Content-Type": "application/json"},
        method=method)
    with urllib.request.urlopen(req, timeout=60) as x:
        raw = x.read()
        return x.status, json.loads(raw) if raw else {}


def sha256(ruta):
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


def descargar(item):
    os.makedirs(DL, exist_ok=True)
    local = os.path.join(DL, item["archivo"])
    # Tamano esperado desde metadata Archive.org (verificacion de integridad)
    meta_url = "https://archive.org/metadata/" + item["identifier"]
    with urllib.request.urlopen(meta_url, timeout=60) as x:
        meta = json.load(x)
    esperado = None
    for f in meta.get("files", []):
        if f["name"] == item["archivo"]:
            esperado = int(f["size"])
    if not esperado:
        raise RuntimeError(f"archivo no esta en metadata: {item['archivo']}")
    if os.path.exists(local) and os.path.getsize(local) == esperado:
        return local, esperado, "ya-descargado"
    url = ("https://archive.org/download/" + item["identifier"] + "/"
           + urllib.parse.quote(item["archivo"]))
    subprocess.run(["curl", "-sL", "--fail", "-C", "-", "-o", local, url],
                   check=True, timeout=1800)
    if os.path.getsize(local) != esperado:
        raise RuntimeError(f"tamano {os.path.getsize(local)} != {esperado}")
    return local, esperado, "descargado"


def main():
    salida = {"items": []}
    for item in CATALOGO:
        reg = {"titulo": item["titulo"], "licencia": item["licencia"],
               "audio_idioma": item.get("audio_idioma"),
               "audio_espanol": bool(item.get("audio_espanol")),
               "subtitulos_espanol": bool(item.get("subtitulos_espanol")),
               # Regla Ruben: sin audio espanol NO listo, subs no sustituyen
               "listo": bool(item.get("audio_espanol")),
               "fuente": "https://archive.org/details/" + item["identifier"]}
        # 1) Titulo monitoreado en Radarr/Sonarr (pedido Seerr ya aprobado)
        _, items = api(item["port"], item["app"],
                       "/movie" if item["tipo"] == "movie" else "/series")
        match = [i for i in items if i.get("tmdbId") == item["tmdbId"]]
        reg["en_arr"] = bool(match)
        if not match:
            reg["estado"] = "no-esta-en-radarr-sonarr"
            salida["items"].append(reg)
            continue
        arr_id = match[0]["id"]
        reg["arr_id"] = arr_id
        # 2) Descarga directa directa (sin indexers)
        local, tamano, como = descargar(item)
        reg.update({"descarga": como, "bytes": tamano,
                    "sha256": sha256(local)})
        # 3) Importacion: colocar en rootfolder con nombre canonico + rescan
        destino = os.path.join(ARR, item["destino"])
        os.makedirs(os.path.dirname(destino), exist_ok=True)
        if not (os.path.exists(destino)
                and os.path.getsize(destino) == tamano):
            shutil.copy2(local, destino)
            reg["importado"] = "copiado"
        else:
            reg["importado"] = "ya-estaba"
        cmd = ({"name": "RescanMovie", "movieId": arr_id}
               if item["tipo"] == "movie"
               else {"name": "RescanSeries", "seriesId": arr_id})
        st, _ = api(item["port"], item["app"], "/command", "POST", cmd)
        reg["rescan_http"] = st
        # 4) Verificar que Radarr/Sonarr reconoce el archivo
        for _ in range(18):
            time.sleep(10)
            _, items = api(item["port"], item["app"],
                           "/movie" if item["tipo"] == "movie" else "/series")
            m = [i for i in items if i["id"] == arr_id][0]
            if item["tipo"] == "movie" and m.get("hasFile"):
                reg["reconocido"] = True
                reg["sizeOnDisk"] = m.get("sizeOnDisk")
                break
            if item["tipo"] == "tv":
                _, eps = api(item["port"], item["app"],
                             f"/episode?seriesId={arr_id}")
                con = [e for e in eps if e.get("hasFile")]
                if con:
                    reg["reconocido"] = True
                    reg["episodios_con_archivo"] = [
                        f"S{e['seasonNumber']:02d}E{e['episodeNumber']:02d}"
                        for e in con]
                    break
        else:
            reg["reconocido"] = False
        reg["estado"] = ("ok" if reg.get("reconocido") and reg["listo"]
                         else "NO LISTO: sin audio en español"
                         if reg.get("reconocido") else "sin-reconocer")
        salida["items"].append(reg)
    print(json.dumps(salida, ensure_ascii=False, indent=1))
    return 0 if all(i["estado"] == "ok" for i in salida["items"]) else 1


if __name__ == "__main__":
    sys.exit(main())
