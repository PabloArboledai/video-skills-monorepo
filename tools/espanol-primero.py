#!/usr/bin/env python3
"""Espanol primero: audio en espanol obligatorio, subtitulos es de apoyo.

Regla Rubén 2026-12-16: sin audio en español NO se marca listo, aunque
tenga subtítulos. Corre en HP One. Sin imprimir secretos: llaves solo
por ruta (~/llaves/proveedores-keys.json).

Uso:
  espanol-primero.py estado
  espanol-primero.py subtitulos-es   # OpenSubtitles es -> .es.srt junto al video
  espanol-primero.py bazarr          # levanta/configura Bazarr perfil es
  espanol-primero.py marcar          # inventario idioma + NFO, listo solo audio es
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import urllib.parse
import urllib.request

HOME = os.path.expanduser("~")
ARR = os.path.join(HOME, "civerplay-arr")
LLAVES = os.path.join(HOME, "llaves", "proveedores-keys.json")

TITULOS = [
    {"titulo": "Night of the Living Dead (1968)", "imdb": "0063350",
     "carpeta": "movies/Night of the Living Dead (1968)",
     "video": "Night of the Living Dead (1968).mp4",
     "audio_idioma": "en", "audio_espanol": False,
     "version_espanol_pd": "sin licencia verificable del doblaje en "
                           "Archive.org (language=spa, licenseurl vacio)"},
    {"titulo": "The Adventures of Ozzie & Harriet S04E13", "imdb": None,
     "carpeta": "series/The Adventures of Ozzie & Harriet (1952)/Season 04",
     "video": "The Adventures of Ozzie & Harriet - S04E13 - The Gadget.mkv",
     "audio_idioma": "en", "audio_espanol": False,
     "version_espanol_pd": "no localizada"},
]


def llaves():
    with open(LLAVES, encoding="utf-8-sig") as fh:
        return json.load(fh)


def listo(item):
    """Listo SOLO con audio en español. Subtítulos no sustituyen."""
    return bool(item.get("audio_espanol"))


def estado_titulo(item):
    carpeta = os.path.join(ARR, item["carpeta"])
    video = os.path.join(carpeta, item["video"])
    subs = sorted(f for f in os.listdir(carpeta)
                  if f.endswith((".es.srt", ".spa.srt"))) \
        if os.path.isdir(carpeta) else []
    return {"titulo": item["titulo"], "audio_idioma": item["audio_idioma"],
            "audio_espanol": item["audio_espanol"],
            "subtitulos_espanol": subs,
            "video_bytes": os.path.getsize(video)
            if os.path.exists(video) else None,
            "listo": listo(item),
            "estado": "listo" if listo(item)
            else "NO LISTO: sin audio en español",
            "version_espanol_pd": item["version_espanol_pd"]}


def opensubtitles_es(item):
    """Busca y descarga subtítulo es vía API oficial OpenSubtitles."""
    k = llaves()
    base = "https://api.opensubtitles.com/api/v1"
    cab = {"Api-Key": k["opensubtitles_api_key"],
           "User-Agent": "CiverPlay v1.0", "Accept": "application/json",
           "Content-Type": "application/json"}

    def pedir(url, datos=None, token=None):
        h = dict(cab)
        if token:
            h["Authorization"] = "Bearer " + token
        req = urllib.request.Request(
            url, data=json.dumps(datos).encode() if datos else None,
            headers=h, method="POST" if datos else "GET")
        with urllib.request.urlopen(req, timeout=60) as x:
            return x.status, json.load(x)

    q = urllib.parse.urlencode({"imdb_id": item["imdb"], "languages": "es",
                                "type": "movie"})
    st, d = pedir(f"{base}/subtitles?{q}")
    candidatos = d.get("data", [])
    if not candidatos:
        return {"titulo": item["titulo"], "http": st, "total": 0}
    # Preferir release simple/23.976, mayor download_count como desempate
    mejor = max(candidatos, key=lambda c: c["attributes"]
                .get("download_count", 0))
    file_id = mejor["attributes"]["files"][0]["file_id"]
    _, login = pedir(f"{base}/login",
                     {"username": k["opensubtitles_user"],
                      "password": k["opensubtitles_pass"]})
    _, dl = pedir(f"{base}/download", {"file_id": file_id},
                  token=login["token"])
    destino = os.path.join(ARR, item["carpeta"],
                           os.path.splitext(item["video"])[0] + ".es.srt")
    req = urllib.request.Request(
        dl["link"], headers={"User-Agent": "CiverPlay v1.0"})
    with urllib.request.urlopen(req, timeout=120) as x:
        datos = x.read()
    with open(destino, "wb") as fh:
        fh.write(datos)
    texto = datos.decode("utf-8", "replace")
    return {"titulo": item["titulo"], "total_es": d.get("total_count"),
            "release": mejor["attributes"].get("release"),
            "descargas": mejor["attributes"].get("download_count"),
            "archivo": os.path.basename(destino), "bytes": len(datos),
            "sha256": hashlib.sha256(datos).hexdigest(),
            "lineas_srt": texto.count("-->"),
            "restantes_cuota": dl.get("remaining")}


def bazarr():
    """Levanta Bazarr con mounts correctos y perfil español.

    Reversible: contenedor viejo se renombra, volumen config se reusa
    con respaldo previo. Credenciales se leen de rutas, nunca se imprimen.
    """
    salida = {}

    def correr(cmd, check=False):
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        return r.returncode, (r.stdout + r.stderr).strip()

    rc, out = correr(["docker", "ps", "-a", "--format",
                      "{{.Names}} {{.Status}}"])
    salida["antes"] = [l for l in out.splitlines() if "bazarr" in l]
    if "civerplay-bazarr" not in out:
        if re.search(r"^bazarr ", out, re.M):
            correr(["docker", "rename", "bazarr",
                    "bazarr-legacy-20261216"])
            salida["renombrado"] = "bazarr -> bazarr-legacy-20261216"
        rc, out = correr([
            "docker", "run", "-d", "--name", "civerplay-bazarr",
            "--restart", "unless-stopped", "-p", "6767:6767",
            "-e", "PUID=1000", "-e", "PGID=1000",
            "-e", "TZ=America/Ciudad_Juarez",
            "-v", "civer-media-stack_bazarr_config:/config",
            "-v", os.path.join(ARR, "movies") + ":/movies",
            "-v", os.path.join(ARR, "series") + ":/series",
            "lscr.io/linuxserver/bazarr:latest"])
        salida["run_rc"] = rc
        salida["run"] = out[-200:]
    else:
        correr(["docker", "start", "civerplay-bazarr"])
    # Esperar API
    import time
    for _ in range(30):
        try:
            with urllib.request.urlopen(
                    "http://127.0.0.1:6767/", timeout=10) as x:
                salida["http"] = x.status
                break
        except Exception:
            time.sleep(5)
    rc, out = correr(["docker", "ps", "--format",
                      "{{.Names}} {{.Status}} {{.Ports}}"])
    salida["despues"] = [l for l in out.splitlines() if "bazarr" in l]
    salida["config"] = configurar_bazarr()
    return salida


def configurar_bazarr():
    """Perfil español + OpenSubtitles + Radarr/Sonarr en config.yaml.

    Respaldo previo, valores solo de rutas de llaves/config *arr.
    Reinicia el contenedor para aplicar. Reversible con el respaldo.
    """
    import shutil
    ruta = ("/var/lib/docker/volumes/civer-media-stack_bazarr_config"
            "/_data/config/config.yaml")
    try:
        import yaml
    except ImportError:
        return {"error": "pyyaml no disponible en host"}
    k = llaves()
    with open(ruta, encoding="utf-8") as fh:
        d = yaml.safe_load(fh) or {}
    shutil.copy2(ruta, ruta + ".bak-20261216-espanol")
    g = d.setdefault("general", {})
    g.update({"use_radarr": True, "use_sonarr": True,
              "enabled_providers": ["opensubtitlescom"],
              "movie_default_enabled": True, "serie_default_enabled": True,
              "default_und_audio_lang": "es"})
    d.setdefault("opensubtitlescom", {}).update(
        {"username": k["opensubtitles_user"],
         "password": k["opensubtitles_pass"], "use_hash": True})
    for app, puerto in (("radarr", 7878), ("sonarr", 8989)):
        cfg = open(os.path.join(ARR, "config", app, "config.xml")).read()
        d.setdefault(app, {}).update(
            {"ip": "host.docker.internal", "port": puerto, "ssl": False,
             "apikey": re.search(r"<ApiKey>([^<]+)</ApiKey>", cfg).group(1)})
    with open(ruta, "w", encoding="utf-8") as fh:
        yaml.safe_dump(d, fh, allow_unicode=True)
    subprocess.run(["docker", "restart", "civerplay-bazarr"],
                   capture_output=True, timeout=180)
    import time
    http = None
    for _ in range(30):
        try:
            with urllib.request.urlopen("http://127.0.0.1:6767/",
                                        timeout=10) as x:
                http = x.status
                break
        except Exception:
            time.sleep(5)
    return {"perfil_idioma": "es", "provider": "opensubtitlescom",
            "radarr_sonarr": True, "http_tras_reinicio": http,
            "respaldo": "config.yaml.bak-20261216-espanol"}


def marcar():
    """Marca idioma en inventario + NFO junto al video. Listo=audio es."""
    items = [estado_titulo(i) for i in TITULOS]
    for item, est in zip(TITULOS, items):
        carpeta = os.path.join(ARR, item["carpeta"])
        if os.path.isdir(carpeta):
            nfo = os.path.join(
                carpeta, os.path.splitext(item["video"])[0] + ".nfo")
            with open(nfo, "w", encoding="utf-8") as fh:
                fh.write(
                    '<?xml version="1.0" encoding="UTF-8"?>\n<movie>\n'
                    f'  <title>{item["titulo"]}</title>\n'
                    f'  <language>{item["audio_idioma"]}</language>\n'
                    '  <tag>audio-espanol:'
                    f'{"si" if est["audio_espanol"] else "no"}</tag>\n'
                    '  <tag>subtitulos-espanol:'
                    f'{"si" if est["subtitulos_espanol"] else "no"}</tag>\n'
                    f'  <tag>estado:{"listo" if est["listo"] else "no-listo-sin-audio-espanol"}</tag>\n'
                    '</movie>\n')
            est["nfo"] = os.path.basename(nfo)
    destino = os.path.join(HOME, "civerplay-fuentes", "sources",
                           "idioma-inventario.json")
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    with open(destino, "w", encoding="utf-8") as fh:
        json.dump({"regla": "audio en español obligatorio; sin audio es "
                            "no se marca listo (subtítulos no sustituyen)",
                   "items": items}, fh, ensure_ascii=False, indent=1)
    return {"regla": "sin audio español = NO LISTO", "items": items,
            "inventario": destino}


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "estado"
    if cmd == "estado":
        res = {"regla": "audio español obligatorio",
               "items": [estado_titulo(i) for i in TITULOS]}
    elif cmd == "subtitulos-es":
        res = [opensubtitles_es(i) for i in TITULOS if i["imdb"]]
    elif cmd == "bazarr":
        res = bazarr()
    elif cmd == "marcar":
        res = marcar()
    elif cmd == "todo":
        res = {"subtitulos": [opensubtitles_es(i) for i in TITULOS
                              if i["imdb"]],
               "bazarr": bazarr(), "marcar": marcar()}
    else:
        print(__doc__)
        return 2
    print(json.dumps(res, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
