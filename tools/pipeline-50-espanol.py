#!/usr/bin/env python3
"""Pipeline 50 películas español: descarga→disco→play, con tiempos.

Corre en HP One (igual que pipeline-fuentes.py). SOLO descarga títulos
que otro frente haya verificado con derechos PD/CC claros Y pista de
audio en español verificada. Sin esa verificación el título se rechaza
con motivo exacto y NO se descarga nada.

Entrada JSON (lista o {"items": [...]}) por título:
  titulo, ano, tmdbId (opcional), url_descarga (https directa oficial),
  archivo, licencia, licencia_url, derechos_verificados: true,
  evidencia_derechos, audio_idioma: "es"|"spa",
  audio_pista_verificada: true, evidencia_audio,
  bytes_esperados (opcional), sha256_esperado (opcional)

Uso:
  pipeline-50-espanol.py validar  --entrada titulos-verificados.json
  pipeline-50-espanol.py ejecutar --entrada titulos-verificados.json \
      [--puente-cmd "python3 ~/civerplay-pipeline/puente-hp-lenovo.py"] \
      [--sin-play]

Salida: tiempos.json + TABLA-TIEMPOS.md en --salida-dir
(defecto ~/civerplay-pipeline/evidencia-50-espanol en HP One).
Credenciales solo por ruta (config.xml de Radarr, DB de CiverPlay en
Lenovo); nunca se imprimen. Sin indexers, sin DRM, nada en /tmp.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.request

HOME = os.path.expanduser("~")
ARR = os.path.join(HOME, "civerplay-arr")
DL = os.path.join(ARR, "downloads-fuentes")
REQUERIDOS = ["titulo", "ano", "url_descarga", "archivo", "licencia",
              "licencia_url", "evidencia_derechos", "evidencia_audio"]


def ahora():
    return time.strftime("%Y-%m-%d %H:%M:%S %Z")


def validar(item):
    """Devuelve lista de motivos de rechazo (vacía = descargable)."""
    motivos = []
    for campo in REQUERIDOS:
        if not item.get(campo):
            motivos.append(f"falta {campo}")
    if item.get("derechos_verificados") is not True:
        motivos.append("derechos_verificados != true "
                       "(licencia PD/CC no verificada título a título)")
    if item.get("audio_pista_verificada") is not True:
        motivos.append("audio_pista_verificada != true "
                       "(pista español no verificada; metadata no basta)")
    if str(item.get("audio_idioma", "")).lower() not in ("es", "spa"):
        motivos.append(f"audio_idioma={item.get('audio_idioma')!r} != es/spa")
    url = str(item.get("url_descarga", ""))
    if url and not url.startswith("https://"):
        motivos.append("url_descarga no es https directa")
    if item.get("descargable") is False:
        motivos.append("descargable=false (streaming oficial sin "
                       "licencia de descarga)")
    return motivos


def sha256(ruta):
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


def audio_espanol_ffprobe(ruta):
    """Pista de audio es/spa según ffprobe. Sin ffprobe o sin tag es
    = NO LISTO (la metadata del catálogo no sustituye la pista)."""
    if not shutil.which("ffprobe"):
        return False, "ffprobe no disponible en HP One"
    r = subprocess.run(
        ["ffprobe", "-v", "quiet", "-print_format", "json",
         "-show_streams", ruta], capture_output=True, text=True,
        timeout=300)
    if r.returncode != 0:
        return False, f"ffprobe rc={r.returncode}"
    idiomas = []
    for s in json.loads(r.stdout).get("streams", []):
        if s.get("codec_type") == "audio":
            idiomas.append((s.get("tags") or {}).get("language", "und"))
    ok = any(i.lower() in ("es", "spa") for i in idiomas)
    return ok, f"pistas audio ffprobe: {idiomas}"


def radarr_rescan(tmdb_id):
    cfg = open(os.path.join(ARR, "config", "radarr", "config.xml")).read()
    key = re.search(r"<ApiKey>([^<]+)</ApiKey>", cfg).group(1)
    def api(path, method="GET", body=None):
        req = urllib.request.Request(
            f"http://127.0.0.1:7878/api/v3{path}",
            data=json.dumps(body).encode() if body else None,
            headers={"X-Api-Key": key,
                     "Content-Type": "application/json"}, method=method)
        with urllib.request.urlopen(req, timeout=60) as x:
            raw = x.read()
            return x.status, json.loads(raw) if raw else {}
    _, pelis = api("/movie")
    match = [p for p in pelis if p.get("tmdbId") == tmdb_id]
    if not match:
        return "no-esta-en-radarr (pedido Seerr pendiente)"
    st, _ = api("/command", "POST",
                {"name": "RescanMovie", "movieId": match[0]["id"]})
    for _ in range(18):
        time.sleep(10)
        _, pelis = api("/movie")
        m = [p for p in pelis if p["id"] == match[0]["id"]][0]
        if m.get("hasFile"):
            return f"hasFile=true sizeOnDisk={m.get('sizeOnDisk')} rescan={st}"
    return f"rescan={st} sin hasFile tras 180 s"


REMOTO_PLAY = r"""
import json, sqlite3, sys, urllib.request
titulo = titulo_in  # inyectado por verificar_play_lenovo
db = sqlite3.connect(r"file:D:\civer_media\data\data\jellyfin.db?mode=ro",
                     uri=True, timeout=10)
key = db.execute("SELECT AccessToken FROM ApiKeys LIMIT 1").fetchone()[0]
H = {"Authorization": 'MediaBrowser Token="' + key + '"'}
rows = db.execute(
    "SELECT Id,Name,Path FROM BaseItems WHERE Path LIKE ? "
    "AND (Name LIKE ? OR Path LIKE ?) LIMIT 10",
    ("F:\\Peliculas\\%", "%" + titulo + "%",
     "%" + titulo + "%")).fetchall()
salida = {"encontrados_disco": len(rows)}
if rows:
    iid, name, path = rows[0]
    salida["name"] = name
    salida["path"] = path
    # StreamType: 0=Audio, 1=Video (enum Jellyfin MediaStreamType)
    salida["audio"] = [r[0] for r in db.execute(
        "SELECT Language FROM MediaStreamInfos WHERE ItemId=? "
        "AND StreamType=0", (iid,)).fetchall()]
    r = urllib.request.Request(
        "http://127.0.0.1:8096/Videos/" + str(iid) +
        "/stream?static=true",
        headers={**H, "Range": "bytes=0-1023"})
    with urllib.request.urlopen(r, timeout=60) as x:
        salida["play_http"] = x.status
        salida["play_bytes"] = len(x.read(1024))
print(json.dumps(salida, ensure_ascii=False))
"""


def verificar_play_lenovo(titulo, intentos=12, espera_s=30):
    # Código remoto como -c; el título viaja por stdin en JSON.
    # Reintenta: el escaneo post-puente tarda en indexar el título nuevo.
    ultimo = {"error": "sin intentos"}
    for n in range(1, intentos + 1):
        r = subprocess.run(
            ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=15",
             "Usuario@192.168.1.86", "python", "-X", "utf8", "-"],
            # cmd.exe rompe -c multilínea: código por stdin
            input=f"titulo_in = {titulo!r}\n" + REMOTO_PLAY,
            capture_output=True, text=True, timeout=300)
        if r.returncode != 0:
            ultimo = {"error": (r.stderr or r.stdout).strip()[-300:]}
        else:
            ultimo = json.loads(r.stdout.strip().splitlines()[-1])
            if ultimo.get("play_http") == 206:
                ultimo["intentos"] = n
                return ultimo
        if n < intentos:
            time.sleep(espera_s)
    ultimo["intentos"] = intentos
    return ultimo


def ejecutar_titulo(item, args):
    reg = {"titulo": item["titulo"], "ano": item["ano"],
           "licencia": item["licencia"], "fases_s": {}, "inicio": ahora()}
    t0 = time.monotonic()

    def fase(nombre, fn):
        t = time.monotonic()
        try:
            res = fn()
        finally:
            reg["fases_s"][nombre] = round(time.monotonic() - t, 2)
        return res

    os.makedirs(DL, exist_ok=True)
    local = os.path.join(DL, item["archivo"])

    def descargar():
        if (item.get("bytes_esperados") and os.path.exists(local)
                and os.path.getsize(local) == item["bytes_esperados"]):
            return "ya-descargado"
        subprocess.run(["curl", "-sL", "--fail", "-C", "-",
                        "-A", "CiverPlay-PD-pipeline/1.0 "
                              "(descarga PD/CC verificada)",
                        "--retry", "8", "--retry-delay", "15",
                        "--retry-all-errors",
                        "-o", local, item["url_descarga"]],
                       check=True, timeout=7200)
        return "descargado"
    reg["descarga"] = fase("descarga", descargar)
    reg["bytes"] = os.path.getsize(local)
    if item.get("bytes_esperados") and reg["bytes"] != item["bytes_esperados"]:
        raise RuntimeError(f"bytes {reg['bytes']} != {item['bytes_esperados']}")
    reg["sha256"] = fase("sha256", lambda: sha256(local))
    if item.get("sha256_esperado") and reg["sha256"] != item["sha256_esperado"]:
        raise RuntimeError("sha256 no coincide con el esperado")
    if reg["fases_s"]["descarga"] > 0:
        reg["descarga_MBps"] = round(
            reg["bytes"] / 1e6 / reg["fases_s"]["descarga"], 2)

    ok_audio, detalle = fase("audio_ffprobe",
                             lambda: audio_espanol_ffprobe(local))
    reg["audio_detalle_original"] = detalle
    if not ok_audio and item.get("etiquetar_audio_spa") is True:
        # Commons transcodifica sin tag de idioma (und/eng por defecto).
        # Solo si la voz en español ya se verificó por transcripción de
        # muestra (evidencia_audio): se corrige el metadato con remux
        # -c copy (sin recodificar); el original descargado se conserva.
        raiz, ext = os.path.splitext(local)
        remux = raiz + ".spa" + ext

        def etiquetar():
            if os.path.exists(remux) and os.path.getsize(remux) > 0:
                return "ya-etiquetado"
            subprocess.run(
                ["ffmpeg", "-v", "error", "-i", local, "-map", "0",
                 "-c", "copy", "-metadata:s:a:0", "language=spa",
                 "-y", remux], check=True, timeout=3600)
            return "remux-spa"
        reg["remux"] = fase("remux_spa", etiquetar)
        local = remux
        reg["bytes_final"] = os.path.getsize(local)
        ok_audio, detalle = fase(
            "audio_ffprobe_spa", lambda: audio_espanol_ffprobe(local))
    reg["audio_espanol_pista"] = ok_audio
    reg["audio_detalle"] = detalle
    if not ok_audio:
        reg["estado"] = "NO LISTO: sin pista audio español verificada"
        reg["total_s"] = round(time.monotonic() - t0, 2)
        return reg

    carpeta = f"{item['titulo']} ({item['ano']})"
    destino = os.path.join(ARR, "movies", carpeta,
                           f"{carpeta}{os.path.splitext(item['archivo'])[1]}")

    def importar():
        os.makedirs(os.path.dirname(destino), exist_ok=True)
        if not (os.path.exists(destino) and os.path.getsize(destino)
                == reg.get("bytes_final", reg["bytes"])):
            shutil.copy2(local, destino)
            return "copiado a movies/"
        return "ya-estaba en movies/"
    reg["importado"] = fase("importar", importar)
    reg["destino_hp"] = destino
    if item.get("tmdbId"):
        reg["radarr"] = fase("radarr_rescan",
                             lambda: radarr_rescan(item["tmdbId"]))
    if args.puente_cmd:
        reg["puente_rc"] = fase("puente", lambda: subprocess.run(
            args.puente_cmd, shell=True, timeout=7200).returncode)
    if not args.sin_play:
        reg["play_lenovo"] = fase(
            "play_civerplay",
            lambda: verificar_play_lenovo(item["titulo"]))
        play = reg["play_lenovo"]
        audio_ok = any(str(a).lower() in ("es", "spa")
                       for a in play.get("audio", []))
        reg["listo"] = bool(play.get("play_http") == 206 and audio_ok)
    else:
        reg["listo"] = False
    reg["estado"] = "LISTO" if reg.get("listo") else \
        "NO LISTO: play/audio en Lenovo sin verificar"
    reg["total_s"] = round(time.monotonic() - t0, 2)
    reg["fin"] = ahora()
    return reg


def tabla_md(resultado):
    lineas = [
        "# Pipeline 50 español — tiempos por título y total",
        f"\nGenerado: {resultado['generado']} · modo: {resultado['modo']} · "
        f"entrada: `{resultado['entrada']}`",
        f"\n**Verificados descargables: {resultado['descargables']} / "
        f"{resultado['total_entrada']}** · LISTO (play 206 + audio es): "
        f"{resultado['listos']} · tiempo total medido: "
        f"{resultado['total_s']} s\n",
        "| # | Título | Estado | Descarga s | MB/s | Remux s | "
        "Importar s | Puente s | Play s | Total s | Bytes |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for i, r in enumerate(resultado["items"], 1):
        f = r.get("fases_s", {})
        lineas.append(
            f"| {i} | {r.get('titulo','?')} ({r.get('ano','?')}) | "
            f"{r.get('estado','')} | {f.get('descarga','—')} | "
            f"{r.get('descarga_MBps','—')} | {f.get('importar','—')} | "
            f"{f.get('puente','—')} | {f.get('play_civerplay','—')} | "
            f"{r.get('total_s','—')} | {r.get('bytes','—')} |")
        if r.get("motivos_rechazo"):
            lineas.append(f"| | ↳ rechazo: {'; '.join(r['motivos_rechazo'])} "
                          "| | | | | | | | |")
    if resultado["descargables"] == 0:
        lineas += ["\n## Bloqueador exacto\n",
                   "0 títulos con derechos PD/CC verificados + pista de "
                   "audio español verificada. No se descargó nada: sin "
                   "esa verificación sería bajar copias sin derechos "
                   "claros o sin audio español (NO LISTO por regla de "
                   "Rubén). En cuanto otro frente entregue la lista con "
                   "el esquema del docstring, `ejecutar` descarga, "
                   "importa, sincroniza por puente y verifica play 206 "
                   "+ audio es midiendo cada fase."]
    return "\n".join(lineas) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("modo", choices=["validar", "ejecutar"])
    ap.add_argument("--entrada", required=True)
    ap.add_argument("--salida-dir",
                    default=os.path.join(HOME, "civerplay-pipeline",
                                         "evidencia-50-espanol"))
    ap.add_argument("--puente-cmd", default="")
    ap.add_argument("--sin-play", action="store_true")
    args = ap.parse_args()

    t_total = time.monotonic()
    datos = json.load(open(args.entrada, encoding="utf-8"))
    items = datos if isinstance(datos, list) else datos.get("items", [])
    resultado = {"generado": ahora(), "modo": args.modo,
                 "entrada": args.entrada, "total_entrada": len(items),
                 "items": []}
    descargables = []
    for item in items:
        t = time.monotonic()
        motivos = validar(item)
        reg = {"titulo": item.get("titulo"), "ano": item.get("ano"),
               "fases_s": {"validar": round(time.monotonic() - t, 4)},
               "motivos_rechazo": motivos,
               "estado": "RECHAZADO" if motivos else "VERIFICADO"}
        resultado["items"].append(reg)
        if not motivos:
            descargables.append((item, reg))
    resultado["descargables"] = len(descargables)

    if args.modo == "ejecutar":
        for item, reg in descargables:
            try:
                hecho = ejecutar_titulo(item, args)
            except Exception as e:  # un título no frena a los demás
                hecho = {"titulo": item["titulo"], "ano": item["ano"],
                         "estado": f"ERROR: {e}", "fases_s": {}}
            reg.update(hecho)
    resultado["listos"] = sum(1 for r in resultado["items"]
                              if r.get("estado") == "LISTO")
    resultado["total_s"] = round(time.monotonic() - t_total, 2)

    os.makedirs(args.salida_dir, exist_ok=True)
    with open(os.path.join(args.salida_dir, "tiempos.json"), "w",
              encoding="utf-8") as f:
        json.dump(resultado, f, ensure_ascii=False, indent=1)
    with open(os.path.join(args.salida_dir, "TABLA-TIEMPOS.md"), "w",
              encoding="utf-8") as f:
        f.write(tabla_md(resultado))
    print(json.dumps({k: resultado[k] for k in
                      ("generado", "modo", "total_entrada", "descargables",
                       "listos", "total_s")}, ensure_ascii=False))
    print(f"tabla: {os.path.join(args.salida_dir, 'TABLA-TIEMPOS.md')}")
    # 0 descargables = bloqueador de derechos/audio, no fallo del script
    return 0 if resultado["descargables"] else 2


if __name__ == "__main__":
    sys.exit(main())
