#!/usr/bin/env python3
"""prueba_reproduccion.py — prueba película por película de CiverPlay.

Corre EN Lenovo (http://127.0.0.1:8096). Por película: captura detalle,
reproducción real (frame ffmpeg desde HLS con luminancia medida + audio
volumedetect + avance entre frames), captura reproductor/OSD por
Playwright headless, subtítulos on/off, cambio de pista de audio,
botones, tiempos y errores exactos. Estado reanudable en JSONL:
resultados.jsonl (veredictos), cola.jsonl (orden), cola-reparacion.jsonl
(fallidas con causa). Ningún valor secreto se imprime ni se guarda;
la sesión web reusa capturar.autenticar (usuario dedicado "capturas").

Uso (en Lenovo, salida en D:, nunca C:):
  python prueba_reproduccion.py --inventario --salida D:\\civerplay-prueba-reproduccion
  python prueba_reproduccion.py --cola --salida D:\\civerplay-prueba-reproduccion
  python prueba_reproduccion.py --lote --cantidad 10 --incluir-avengers --salida D:\\civerplay-prueba-reproduccion
  python prueba_reproduccion.py --item-id <id> --salida D:\\civerplay-prueba-reproduccion
"""
import argparse
import hashlib
import json
import os
import re
import sqlite3
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone, timedelta

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)
from capturar import autenticar, esperar_render  # noqa: E402

MST = timezone(timedelta(hours=-7))
FFMPEG = os.environ.get("FFMPEG", r"D:\Jellyfin\ffmpeg\ffmpeg.exe")


def ahora():
    return datetime.now(MST).strftime("%Y-%m-%d %H:%M:%S MST")


def api(base, ruta, token=None, datos=None, metodo=None, timeout=25, crudo=False):
    req = urllib.request.Request(base + ruta, method=metodo or ("POST" if datos is not None else "GET"))
    if datos is not None:
        req.data = json.dumps(datos).encode()
        req.add_header("Content-Type", "application/json")
    cab = ('MediaBrowser Client="CiverPlay Prueba Reproduccion", '
           'Device="headless", DeviceId="prueba-repro", Version="1.0"')
    if token:
        cab += f', Token="{token}"'
    req.add_header("Authorization", cab)
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=timeout) as r:
        cuerpo = r.read()
        ms = int((time.time() - t0) * 1000)
        if crudo:
            return cuerpo, ms, r.status
        return (json.loads(cuerpo) if cuerpo else {}), ms, r.status


def key_desde_db(ruta_db):
    con = sqlite3.connect(f"file:{ruta_db}?mode=ro", uri=True)
    try:
        fila = con.execute(
            "SELECT AccessToken FROM ApiKeys WHERE AccessToken IS NOT NULL LIMIT 1").fetchone()
        return fila[0] if fila else None
    finally:
        con.close()


def slug(texto):
    return re.sub(r"[^a-z0-9]+", "-", (texto or "sin-titulo").lower()).strip("-")[:60]


def guardar_captura_meta(ruta):
    datos = open(ruta, "rb").read()
    return {"archivo": os.path.basename(ruta), "ruta": ruta,
            "sha256": hashlib.sha256(datos).hexdigest(), "bytes": len(datos)}


def sanear(texto):
    return re.sub(r'Token="[^"]*"', 'Token="<redacted>"', str(texto))


def ffmpeg(args, timeout=120):
    t0 = time.time()
    try:
        p = subprocess.run([FFMPEG, "-hide_banner", "-loglevel", "info"] + args,
                           capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=timeout)
    except subprocess.TimeoutExpired:
        class P:  # timeout = fallo registrado, nunca tumba la película
            returncode = -1
            stdout = ""
            stderr = f"ffmpeg timeout {timeout}s"
        p = P()
    return p, int((time.time() - t0) * 1000)


def stats_frame(url_hls, token, segundo, ruta_jpg, timeout=30):
    """Frame real desde HLS: jpg + luminancia media/desviación medidas."""
    cab = f'Authorization: MediaBrowser Token="{token}"\r\n'
    p, ms = ffmpeg(["-headers", cab, "-ss", str(segundo), "-i", url_hls,
                    "-frames:v", "1", "-vf", "scale=640:-2", "-q:v", "4",
                    "-y", ruta_jpg], timeout=timeout)
    if p.returncode != 0 or not os.path.exists(ruta_jpg):
        return {"ok": False, "ms": ms, "error": (p.stderr or "")[-400:]}
    p2, _ = ffmpeg(["-i", ruta_jpg, "-vf", "scale=160:90,format=gray",
                    "-f", "rawvideo", "-"], timeout=15)
    raw = p2.stdout.encode("latin1", "ignore") if isinstance(p2.stdout, str) else p2.stdout
    # subprocess text mode corrupts binary; re-run bytes mode for stats
    pb = subprocess.run([FFMPEG, "-hide_banner", "-loglevel", "error", "-i", ruta_jpg,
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


def audio_stats(url_hls, token, segundo, timeout=30):
    cab = f'Authorization: MediaBrowser Token="{token}"\r\n'
    p, ms = ffmpeg(["-headers", cab, "-ss", str(segundo), "-i", url_hls,
                    "-t", "8", "-vn", "-af", "volumedetect", "-f", "null", "-"],
                   timeout=timeout)
    m_media = re.search(r"mean_volume:\s*(-?[\d.]+) dB", p.stderr or "")
    m_max = re.search(r"max_volume:\s*(-?[\d.]+) dB", p.stderr or "")
    if not m_media:
        return {"ok": False, "ms": ms, "error": (p.stderr or "")[-400:]}
    return {"ok": True, "ms": ms, "mean_volume_db": float(m_media.group(1)),
            "max_volume_db": float(m_max.group(1)) if m_max else None,
            "silencio": float(m_media.group(1)) <= -60}


def url_hls(base, item_id, msid, audio_idx, sub_idx, start_s=0):
    q = urllib.parse.urlencode({
        "StartTimeTicks": int(start_s * 10_000_000),
        "MediaSourceId": msid, "AudioStreamIndex": audio_idx,
        "SubtitleStreamIndex": sub_idx if sub_idx is not None else -1,
        "VideoCodec": "h264", "AudioCodec": "aac",
        "TranscodingMaxAudioChannels": 2, "SegmentContainer": "ts",
        "MinSegments": 1, "BreakOnNonKeyFrames": "True",
        "PlaySessionId": "prueba-repro-" + item_id[:8]})
    return f"{base}/Videos/{item_id}/master.m3u8?{q}"


def elegir_audio(pistas):
    """Español latino por defecto; luego español; luego default del servidor."""
    def es_latino(p):
        txt = ((p.get("Title") or "") + " " + (p.get("DisplayTitle") or "")).lower()
        return "latino" in txt or "latin" in txt
    def es_espanol(p):
        return (p.get("Language") or "").lower() in ("spa", "es", "esp", "spanish")
    for filtro, motivo in [(lambda p: es_espanol(p) and es_latino(p), "español-latino"),
                           (es_espanol, "español"),
                           (lambda p: p.get("IsDefault"), "default-servidor")]:
        for p in pistas:
            if filtro(p):
                return p, motivo
    return (pistas[0], "primera-pista") if pistas else (None, "sin-audio")


def info_pista(p):
    if not p:
        return None
    return {"index": p.get("Index"), "idioma": p.get("Language"),
            "titulo": p.get("Title") or p.get("DisplayTitle"),
            "codec": p.get("Codec"), "default": bool(p.get("IsDefault"))}


class Probador:
    def __init__(self, base, ruta_db, salida, sin_ui=False, via="hls"):
        self.sin_ui = sin_ui
        self.via = via
        self.base = base
        self.salida = salida
        self.dir_capturas = os.path.join(salida, "capturas")
        os.makedirs(self.dir_capturas, exist_ok=True)
        self.key = key_desde_db(ruta_db)
        if not self.key:
            raise SystemExit("sin API key en DB (ruta: " + ruta_db + ")")
        self.sesion = autenticar(base, ruta_db)
        if not self.sesion:
            raise SystemExit("sin sesión web (autenticar devolvió None)")
        self.token = self.sesion["token"]
        self.uid = self.sesion["user_id"]
        self.page = None
        self.browser = None
        self.pw = None

    def abrir_navegador(self):
        from playwright.sync_api import sync_playwright
        self.pw = sync_playwright().start()
        self.browser = self.pw.chromium.launch(headless=True)
        ctx = self.browser.new_context(viewport={"width": 1280, "height": 720})
        self.page = ctx.new_page()
        self.page.set_default_timeout(12000)
        self.page.set_default_navigation_timeout(35000)
        page = self.page
        page.goto(self.base + "/web/#/login", wait_until="domcontentloaded", timeout=35000)
        esperar_render(page, "input[type='password'], .card, form")
        boton = page.locator("button:has-text('manual'), button:has-text('Manual')")
        if boton.count() and boton.first.is_visible():
            boton.first.click()
            page.wait_for_timeout(800)
        page.locator("input[name='username'], input#txtManualName, input[type='text']").first.fill(self.sesion["username"])
        clave = page.locator("input[type='password']").first
        clave.fill(self.sesion["password"])
        clave.press("Enter")
        try:
            page.wait_for_url("**#/home**", timeout=30000)
        except Exception:
            page.wait_for_timeout(3000)
        esperar_render(page, ".homeSectionsContainer, .sectionTitle, .card")

    def reautenticar(self, base, ruta_db):
        """Sesión invalidada (401): otra corrida rotó la clave del usuario
        capturas. Nueva sesión + navegador nuevo, sin tocar configuración."""
        self.sesion = autenticar(base, ruta_db)
        self.token = self.sesion["token"]
        self.uid = self.sesion["user_id"]
        try:
            if self.browser:
                self.browser.close()
            if self.pw:
                self.pw.stop()
        except Exception:
            pass
        self.abrir_navegador()

    def cerrar(self):
        try:
            if self.browser:
                self.browser.close()
            if self.pw:
                self.pw.stop()
        except Exception:
            pass

    def probar_ui(self, item, prefijo):
        """Detalle + reproductor + botones por Playwright headless."""
        # página nueva por película: sin fuga de reproductor/título anterior
        ctx = self.page.context
        page = ctx.new_page()
        page.set_default_timeout(12000)
        page.set_default_navigation_timeout(35000)
        self.page.close()
        self.page = page
        r = {"botones": {}, "errores": []}
        t0 = time.time()
        page.goto(f"{self.base}/web/#/details?id={item['Id']}",
                  wait_until="domcontentloaded", timeout=35000)
        esperar_render(page, ".detailPagePrimaryContainer, .itemName, .btnPlay")
        try:
            page.wait_for_function(
                "(t) => (document.querySelector('.itemName')||{}).textContent === t",
                arg=item.get("Name"), timeout=15000)
        except Exception:
            pass
        page.wait_for_timeout(1200)
        r["ms_abrir_detalle"] = int((time.time() - t0) * 1000)
        r["overlay_perfiles"] = page.evaluate(
            "() => document.body.innerText.includes('Quién está viendo')")
        if r["overlay_perfiles"]:
            ruta_ov = os.path.join(self.dir_capturas, prefijo + "__overlay-perfiles.jpg")
            page.screenshot(path=ruta_ov, type="jpeg", quality=70)
            r["captura_overlay"] = guardar_captura_meta(ruta_ov)
            page.evaluate("""() => { const b = [...document.querySelectorAll('button')]
              .find(e => e.textContent.includes('Continuar')); if (b) b.click(); }""")
            page.wait_for_timeout(1500)
        ruta = os.path.join(self.dir_capturas, prefijo + "__detalle.jpg")
        page.screenshot(path=ruta, type="jpeg", quality=70)
        r["captura_detalle"] = guardar_captura_meta(ruta)
        r["titulo_en_pantalla"] = page.evaluate(
            "() => (document.querySelector('.itemName')||{}).textContent || null")
        # favorito en detalle (presencia; la prueba funcional va por API reversible)
        r["botones"]["favorito_detalle_visible"] = page.evaluate(
            "() => !!document.querySelector('.btnUserRating,.btnFavorite,[data-action=\"favorite\"]')")
        # reproducir
        t_play = time.time()
        clic = page.evaluate("""() => {
          const b = document.querySelector('.mainDetailButtons .btnPlay, .btnPlay');
          if (!b) return false; b.click(); return true; }""")
        r["botones"]["play_detalle"] = bool(clic)
        if not clic:
            r["errores"].append("sin botón play en detalle")
            return r
        # esperar video + avance
        estado = None
        for _ in range(15):
            page.wait_for_timeout(1000)
            estado = page.evaluate("""() => { const v = document.querySelector('video');
              if (!v) return null;
              return {t: v.currentTime, paused: v.paused, ready: v.readyState,
                      error: v.error ? v.error.message : null,
                      vol: v.volume, muted: v.muted}; }""")
            if estado and estado["t"] and estado["t"] > 0.5:
                break
            if estado and estado.get("error"):
                break
        r["ms_arranque_ui"] = int((time.time() - t_play) * 1000)
        r["video_ui"] = estado
        ruta_rep = os.path.join(self.dir_capturas, prefijo + "__reproductor.jpg")
        try:
            page.mouse.move(640, 360)
            page.wait_for_timeout(600)
            page.screenshot(path=ruta_rep, type="jpeg", quality=70)
            r["captura_reproductor"] = guardar_captura_meta(ruta_rep)
        except Exception as e:
            r["errores"].append(f"captura reproductor: {e}")
        # botones OSD
        def clic_sel(sel):
            try:
                return bool(page.evaluate("""(s) => { const b = document.querySelector(s);
                  if (!b) return false; b.click(); return true; }""", sel))
            except Exception as e:
                return f"error: {e}"
        def video_js(expr):
            try:
                return page.evaluate(f"() => {{ const v=document.querySelector('video'); return v ? ({expr}) : null; }}")
            except Exception as e:
                return f"error: {e}"
        b = r["botones"]
        b["pausa"] = clic_sel(".btnPause")
        page.wait_for_timeout(700)
        b["pausa_estado"] = video_js("v.paused")
        b["play_reanudar"] = clic_sel(".btnPlayPause, .btnPause, .btnPlay")
        page.wait_for_timeout(700)
        b["reanudar_estado"] = video_js("!v.paused")
        t_antes = video_js("v.currentTime")
        b["adelantar"] = clic_sel(".btnFastForward")
        page.wait_for_timeout(1200)
        t_despues = video_js("v.currentTime")
        b["adelantar_delta_s"] = (round(t_despues - t_antes, 2)
                                  if isinstance(t_antes, (int, float)) and isinstance(t_despues, (int, float)) else None)
        b["retroceder"] = clic_sel(".btnRewind")
        page.wait_for_timeout(1200)
        t_retro = video_js("v.currentTime")
        b["retroceder_delta_s"] = (round(t_retro - t_despues, 2)
                                   if isinstance(t_retro, (int, float)) and isinstance(t_despues, (int, float)) else None)
        b["volumen"] = video_js("(v.volume = 0.5, v.volume)")
        b["mute"] = clic_sel(".btnMute")
        page.wait_for_timeout(400)
        b["mute_estado"] = video_js("v.muted")
        if b["mute_estado"] is True:
            clic_sel(".btnMute")
        b["subtitulos_boton"] = clic_sel(".btnSubtitles")
        page.wait_for_timeout(800)
        r["menu_subtitulos"] = page.evaluate(
            "() => [...document.querySelectorAll('.actionSheetItem, .dialog .listItem')].map(e => e.textContent.trim()).slice(0, 12)")
        # activar primera pista de subtítulos (no Apagar/Off) y capturar visible
        r["subtitulos_ui_on"] = page.evaluate("""() => {
          const items = [...document.querySelectorAll('.actionSheetItem, .dialog .listItem')];
          const it = items.find(e => !/apagar|off|ninguno/i.test(e.textContent));
          if (!it) return false; it.click(); return it.textContent.trim(); }""")
        page.wait_for_timeout(2500)
        r["subtitulo_visible_texto"] = page.evaluate(
            "() => { const s = document.querySelector('.videoSubtitles, .subtitleContainer');"
            " return s ? s.textContent.trim().slice(0, 200) : null; }")
        try:
            ruta_sub = os.path.join(self.dir_capturas, prefijo + "__subtitulos-on.jpg")
            page.mouse.move(640, 360)
            page.screenshot(path=ruta_sub, type="jpeg", quality=70)
            r["captura_subtitulos_on"] = guardar_captura_meta(ruta_sub)
        except Exception as e:
            r["errores"].append(f"captura subtitulos-on: {e}")
        # desactivar
        clic_sel(".btnSubtitles")
        page.wait_for_timeout(800)
        r["subtitulos_ui_off"] = page.evaluate("""() => {
          const items = [...document.querySelectorAll('.actionSheetItem, .dialog .listItem')];
          const it = items.find(e => /apagar|off|ninguno/i.test(e.textContent));
          if (!it) return false; it.click(); return it.textContent.trim(); }""")
        page.wait_for_timeout(1200)
        try:
            ruta_sub_off = os.path.join(self.dir_capturas, prefijo + "__subtitulos-off.jpg")
            page.screenshot(path=ruta_sub_off, type="jpeg", quality=70)
            r["captura_subtitulos_off"] = guardar_captura_meta(ruta_sub_off)
        except Exception as e:
            r["errores"].append(f"captura subtitulos-off: {e}")
        page.keyboard.press("Escape")
        page.wait_for_timeout(400)
        b["audio_boton"] = clic_sel(".btnAudio")
        page.wait_for_timeout(800)
        r["menu_audio"] = page.evaluate(
            "() => [...document.querySelectorAll('.actionSheetItem, .dialog .listItem')].map(e => e.textContent.trim()).slice(0, 12)")
        # cambiar a otra pista de audio si hay ≥2 y capturar menú/estado
        if len(r.get("menu_audio") or []) >= 2:
            r["audio_ui_cambio"] = page.evaluate("""() => {
              const items = [...document.querySelectorAll('.actionSheetItem, .dialog .listItem')];
              const sel = items.findIndex(e => e.classList.contains('selected')
                || e.querySelector('.check, .material-icons'));
              const destino = items[(sel + 1) % items.length] || items[1];
              if (!destino) return false; destino.click();
              return destino.textContent.trim(); }""")
            page.wait_for_timeout(2500)
            r["video_tras_cambio_audio"] = video_js(
                "({t: v.currentTime, paused: v.paused, ready: v.readyState})")
            try:
                ruta_aud = os.path.join(self.dir_capturas, prefijo + "__audio-cambio.jpg")
                page.mouse.move(640, 360)
                page.screenshot(path=ruta_aud, type="jpeg", quality=70)
                r["captura_audio_cambio"] = guardar_captura_meta(ruta_aud)
            except Exception as e:
                r["errores"].append(f"captura audio-cambio: {e}")
        page.keyboard.press("Escape")
        page.wait_for_timeout(400)
        b["pantalla_completa"] = clic_sel(".btnFullscreen")
        page.wait_for_timeout(800)
        b["pantalla_completa_estado"] = page.evaluate("() => !!document.fullscreenElement")
        if b["pantalla_completa_estado"]:
            page.evaluate("() => document.exitFullscreen()")
            page.wait_for_timeout(400)
        ruta_osd = os.path.join(self.dir_capturas, prefijo + "__osd.jpg")
        try:
            page.mouse.move(640, 650)
            page.wait_for_timeout(500)
            page.screenshot(path=ruta_osd, type="jpeg", quality=70)
            r["captura_osd"] = guardar_captura_meta(ruta_osd)
        except Exception as e:
            r["errores"].append(f"captura osd: {e}")
        r["osd_botones_clases"] = page.evaluate(
            "() => [...document.querySelectorAll('button')].map(b => b.className).filter(c => /btn/.test(c)).slice(0, 40)")
        b["salir"] = clic_sel(".btnExit, .btnBack, .videoOsdBottom .btnExit")
        if not b["salir"]:
            page.keyboard.press("Escape")
            page.wait_for_timeout(600)
            b["salir"] = "escape"
        page.wait_for_timeout(1000)
        r["url_tras_salir"] = page.url.split("#")[-1]
        return r

    def probar(self, item_id):
        t_inicio = time.time()
        item, ms_detalle_api, _ = api(
            self.base, f"/Users/{self.uid}/Items/{item_id}?Fields=MediaStreams,MediaSources,Path", token=self.token)
        nombre = item.get("Name") or item_id
        prefijo = f"{slug(nombre)}-{item.get('ProductionYear') or 's-a'}-{item_id[:8]}"
        r = {"id": item_id, "titulo": nombre, "ano": item.get("ProductionYear"),
             "tipo": item.get("Type"), "fecha": ahora(),
             "ms_detalle_api": ms_detalle_api, "errores": []}
        # portada real por API (evidencia honesta: póster, no captura UI)
        try:
            img, ms_img, _ = api(
                self.base,
                f"/Items/{item_id}/Images/Primary?maxWidth=640&quality=80",
                token=self.token, crudo=True, timeout=15)
            ruta_poster = os.path.join(self.dir_capturas, prefijo + "__portada.jpg")
            with open(ruta_poster, "wb") as f:
                f.write(img)
            r["captura_portada_api"] = guardar_captura_meta(ruta_poster)
            r["ms_portada_api"] = ms_img
        except Exception as e:
            r["errores"].append(sanear(f"portada API: {e}"))
        fuentes = item.get("MediaSources") or []
        if not fuentes:
            r["veredicto"] = "🔴 sin fuente reproducible"
            r["errores"].append("MediaSources vacío")
            return r
        fuente = fuentes[0]
        r["fuente"] = {k: fuente.get(k) for k in ("Container","SupportsDirectPlay","SupportsDirectStream","SupportsTranscoding","Protocol","Type")}
        r["ruta_extension"] = os.path.splitext(item.get("Path") or "")[1]
        msid = fuente["Id"]
        pistas = fuente.get("MediaStreams") or []
        audios = [p for p in pistas if p.get("Type") == "Audio"]
        subs = [p for p in pistas if p.get("Type") == "Subtitle"]
        videos = [p for p in pistas if p.get("Type") == "Video"]
        r["video_pista"] = info_pista(videos[0]) if videos else None
        r["audios"] = [info_pista(p) for p in audios]
        r["subtitulos_pistas"] = [info_pista(p) for p in subs]
        audio, motivo = elegir_audio(audios)
        r["audio_elegido"] = info_pista(audio)
        r["audio_motivo"] = motivo
        default_srv = next((p for p in audios if p.get("IsDefault")), None)
        r["audio_default_servidor"] = info_pista(default_srv)
        if audio and default_srv and audio["Index"] != default_srv["Index"]:
            r["hallazgo"] = "default del servidor no es la pista elegida (latino/español)"
        dur_s = (item.get("RunTimeTicks") or 0) / 10_000_000
        r["duracion_s"] = round(dur_s)
        seg = int(min(max(dur_s * 0.1, 30), 180)) if dur_s else 60
        sub_idx = subs[0]["Index"] if subs else None
        audio_idx = audio["Index"] if audio else 1
        hls = url_hls(self.base, item_id, msid, audio_idx, sub_idx, start_s=seg)
        hls2 = url_hls(self.base, item_id, msid, audio_idx, sub_idx, start_s=seg + 20)
        # PlaybackInfo (arranque medido por API)
        try:
            pb, ms_pb, _ = api(self.base, f"/Items/{item_id}/PlaybackInfo",
                               token=self.token, datos={
                                   "UserId": self.uid,
                                   "MediaSourceId": msid,
                                   "AudioStreamIndex": audio["Index"] if audio else None,
                                   "SubtitleStreamIndex": sub_idx,
                                   "MaxStreamingBitrate": 20_000_000}, timeout=20 if audios else 5)
            r["ms_playbackinfo"] = ms_pb
            r["playbackinfo_fuentes"] = len(pb.get("MediaSources") or [])
        except Exception as e:
            r["errores"].append(sanear(f"PlaybackInfo: {e}"))
        # frames reales + avance
        t0 = time.time()
        if self.via in ("ambas", "directo"):
            url_directa0 = (f"{self.base}/Videos/{item_id}/stream"
                            f"?MediaSourceId={msid}&Static=true")
            fd0 = stats_frame(url_directa0, self.token, seg,
                              os.path.join(self.dir_capturas, prefijo + "__frame-directo.jpg"),
                              timeout=30 if audios else 8)
            raw_d = fd0.pop("_raw", None)
            r["frame_directo"] = fd0
            r["audio_directo"] = audio_stats(url_directa0, self.token, seg) if audios else {"ok": False, "error": "sin pista de audio"}
        directo_ok = bool((r.get("frame_directo") or {}).get("ok")
                          and (r.get("audio_directo") or {}).get("ok"))
        if directo_ok and self.via in ("ambas", "directo"):
            f1 = {"ok": False, "error": "HLS no-aplica: directo ya reproduce"}
        elif not audios and self.via in ("ambas", "directo"):
            f1 = {"ok": False, "error": "HLS no-aplica: sin audio, evidencia por directo"}
        else:
            f1 = stats_frame(hls, self.token, 2,
                             os.path.join(self.dir_capturas, prefijo + "__frame.jpg"),
                             timeout=30 if audios else 8)
        r["ms_primer_frame"] = int((time.time() - t0) * 1000)
        if not f1.get("ok") and self.via == "hls":
            url_directa = (f"{self.base}/Videos/{item_id}/stream"
                           f"?MediaSourceId={msid}&Static=true")
            fd = stats_frame(url_directa, self.token, seg,
                             os.path.join(self.dir_capturas, prefijo + "__frame-directo.jpg"))
            fd.pop("_raw", None)
            r["frame_fallback_directo"] = {k: v for k, v in fd.items() if k != "captura"}
            if fd.get("ok"):
                fd["via"] = "direct-stream"
                f1 = fd
        raw1 = f1.pop("_raw", None)
        r["frame"] = f1
        if f1.get("ok") and f1.get("negra"):
            for seg_alt in (int(dur_s*0.35) if dur_s else 600, int(dur_s*0.6) if dur_s else 1200):
                fa = stats_frame(url_hls(self.base, item_id, msid, audio_idx, sub_idx, start_s=seg_alt), self.token, 2,
                                 os.path.join(self.dir_capturas, prefijo + f"__frame-{seg_alt}.jpg"))
                fa.pop("_raw", None)
                r.setdefault("frames_reintento", []).append({"segundo": seg_alt, **{k: v for k, v in fa.items() if k != "captura"}})
                if fa.get("ok") and not fa.get("negra"):
                    r["frame"] = fa
                    f1 = fa
                    break
        if directo_ok and self.via in ("ambas", "directo"):
            f2 = stats_frame(url_directa0, self.token, seg + 20,
                             os.path.join(self.dir_capturas, prefijo + "__frame2-directo.jpg"))
            raw1 = raw_d
        elif f1.get("ok"):
            f2 = stats_frame(hls2, self.token, 2,
                             os.path.join(self.dir_capturas, prefijo + "__frame2.jpg"))
        else:
            f2 = {"ok": False, "error": "frame2 no-aplica: primer frame fallo (avance no medible)"}
        raw2 = f2.pop("_raw", None)
        r["frame2"] = {k: v for k, v in f2.items() if k != "captura"}
        if raw1 and raw2 and len(raw1) == len(raw2):
            r["avance_diff_media"] = round(
                sum(abs(a - b) for a, b in zip(raw1, raw2)) / len(raw1), 2)
        r["audio"] = ({"ok": False, "error": "HLS no-aplica: directo ya reproduce"}
                      if directo_ok and self.via in ("ambas", "directo")
                      else audio_stats(hls, self.token, 2) if audios
                      else {"ok": False, "error": "sin pista de audio en MediaStreams"})
        if audios and not r["audio"].get("ok") and self.via == "hls":
            url_directa = (f"{self.base}/Videos/{item_id}/stream"
                           f"?MediaSourceId={msid}&Static=true")
            ad = audio_stats(url_directa, self.token, seg)
            r["audio_fallback_directo"] = ad
            if ad.get("ok"):
                ad["via"] = "direct-stream"
                r["audio"] = ad
        # cambio de idioma: otra pista por HLS y verificar audio presente
        otras = [p for p in audios if audio and p["Index"] != audio["Index"]]
        if otras:
            alt = otras[0]
            hls_alt = url_hls(self.base, item_id, msid, alt["Index"], sub_idx, start_s=seg)
            r["cambio_idioma"] = {"a_pista": info_pista(alt),
                                  "audio_tras_cambio": audio_stats(hls_alt, self.token, 2)}
        else:
            r["cambio_idioma"] = {"no_aplica": "una sola pista de audio"}
        # subtítulos: VTT real con cues
        if subs:
            try:
                vtt, ms_vtt, _ = api(
                    self.base,
                    f"/Videos/{item_id}/{msid}/Subtitles/{subs[0]['Index']}/Stream.vtt",
                    token=self.token, crudo=True, timeout=30)
                texto = vtt.decode("utf-8", "replace")
                r["subtitulos"] = {"pista": info_pista(subs[0]), "ms_vtt": ms_vtt,
                                   "bytes_vtt": len(vtt),
                                   "cues": texto.count("-->")}
            except Exception as e:
                r["subtitulos"] = {"pista": info_pista(subs[0]), "error": str(e)}
        else:
            r["subtitulos"] = {"no_aplica": "sin pista de subtítulos"}
        # favorito reversible por API (restaura estado original)
        try:
            era_fav = bool((item.get("UserData") or {}).get("IsFavorite"))
            api(self.base, f"/Users/{self.uid}/FavoriteItems/{item_id}",
                token=self.token, metodo="DELETE" if era_fav else "POST")
            item2, _, _ = api(self.base, f"/Users/{self.uid}/Items/{item_id}", token=self.token)
            cambio = bool((item2.get("UserData") or {}).get("IsFavorite")) != era_fav
            api(self.base, f"/Users/{self.uid}/FavoriteItems/{item_id}",
                token=self.token, metodo="POST" if era_fav else "DELETE")
            r["favorito_api"] = {"ok": cambio, "restaurado": True, "era_favorito": era_fav}
        except Exception as e:
            r["favorito_api"] = {"ok": False, "error": str(e)}
        # UI
        if self.sin_ui:
            r["ui"] = {"no_probada": "modo --sin-ui (RAM Lenovo <1,5 GB); "
                       "detalle/botones/subtítulos visibles pendientes de UI"}
            r["veredicto_ui"] = "🟠 UI no probada (sin-ui)"
        try:
            if not self.sin_ui:
                r["ui"] = self.probar_ui(item, prefijo)
        except Exception as e:
            r["errores"].append(sanear(f"UI: {e}"))
            r["ui"] = {"error": str(e)}
        # veredicto
        reproduce_hls = bool(f1.get("ok") and not f1.get("negra")
                             and r["audio"].get("ok") and not r["audio"].get("silencio"))
        fd = r.get("frame_directo") or {}
        ad = r.get("audio_directo") or {}
        reproduce_directo = bool(fd.get("ok") and not fd.get("negra")
                                 and ad.get("ok") and not ad.get("silencio"))
        r["reproduce_hls"] = reproduce_hls
        r["reproduce_directo"] = reproduce_directo if self.via in ("ambas", "directo") else None
        reproduce = reproduce_hls or reproduce_directo
        r["reproduce"] = reproduce
        r["via_que_reproduce"] = ("hls" if reproduce_hls else
                                  "directo" if reproduce_directo else None)
        if reproduce and not r.get("hallazgo"):
            r["veredicto"] = "🟢 reproduce"
        elif reproduce:
            r["veredicto"] = "🟡 reproduce con hallazgo"
        elif f1.get("ok") and f1.get("negra"):
            r["veredicto"] = "🔴 imagen negra"
        else:
            r["veredicto"] = "🔴 no reproduce"
        r["ms_total"] = int((time.time() - t_inicio) * 1000)
        return r


def leer_jsonl(ruta):
    if not os.path.exists(ruta):
        return []
    return [json.loads(l) for l in open(ruta, encoding="utf-8-sig") if l.strip()]


def agregar_jsonl(ruta, obj):
    with open(ruta, "a", encoding="utf-8") as f:
        f.write(json.dumps(obj, ensure_ascii=False) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", default="http://127.0.0.1:8096")
    ap.add_argument("--db", default=r"D:\civer_media\data\data\jellyfin.db")
    ap.add_argument("--salida", required=True)
    ap.add_argument("--inventario", action="store_true")
    ap.add_argument("--cola", action="store_true")
    ap.add_argument("--lote", action="store_true")
    ap.add_argument("--cantidad", type=int, default=10)
    ap.add_argument("--incluir-avengers", action="store_true")
    ap.add_argument("--item-id", default=None)
    ap.add_argument("--ids", default=None, help="ids separados por coma")
    ap.add_argument("--sin-ui", action="store_true",
                    help="sin navegador (RAM baja): API+frame+audio+VTT")
    ap.add_argument("--via", choices=["hls", "directo", "ambas"], default="hls")
    ap.add_argument("--clasificar", type=int, default=0,
                    help="escanear N películas por metadatos buscando "
                         "subtítulos/multi-audio y .strm vs local")
    ap.add_argument("--forzar-lock", action="store_true")
    ap.add_argument("--paralelo", type=int, default=1,
                    help="hilos API sin-ui (token compartido, un lock); UI siempre 1")
    args = ap.parse_args()
    if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    os.makedirs(args.salida, exist_ok=True)
    key = key_desde_db(args.db)
    if not key:
        raise SystemExit("sin API key en DB: " + args.db)
    base = args.base_url

    if args.inventario:
        info, _, _ = api(base, "/System/Info/Public")
        conteos, _, _ = api(base, "/Items/Counts", token=key)
        pelis, ms, _ = api(base, "/Items?IncludeItemTypes=Movie&Recursive=true&Limit=0",
                           token=key)
        series, _, _ = api(base, "/Items?IncludeItemTypes=Series&Recursive=true&Limit=0",
                           token=key)
        usuarios, _, _ = api(base, "/Users", token=key)
        avengers, _, _ = api(base, "/Items?SearchTerm=" + urllib.parse.quote("Avengers") +
                             "&IncludeItemTypes=Movie&Recursive=true&Limit=20"
                             "&Fields=ProductionYear,Path", token=key)
        inv = {"fecha": ahora(), "servidor": info.get("ServerName"),
               "version": info.get("Version"), "id": info.get("Id"),
               "conteos": conteos,
               "peliculas_total": pelis.get("TotalRecordCount"), "ms_conteo": ms,
               "series_total": series.get("TotalRecordCount"),
               "usuarios": [u.get("Name") for u in usuarios],
               "avengers": [{"id": i["Id"], "titulo": i.get("Name"),
                             "ano": i.get("ProductionYear")} for i in avengers.get("Items", [])]}
        with open(os.path.join(args.salida, "inventario.json"), "w", encoding="utf-8") as f:
            json.dump(inv, f, ensure_ascii=False, indent=1)
        print(json.dumps(inv, ensure_ascii=False, indent=1))
        return

    if args.cola:
        ruta_cola = os.path.join(args.salida, "cola.jsonl")
        if os.path.exists(ruta_cola):
            os.remove(ruta_cola)
        total = None
        desde = 0
        while total is None or desde < total:
            res, _, _ = api(base, "/Items?IncludeItemTypes=Movie&Recursive=true"
                            f"&StartIndex={desde}&Limit=500&SortBy=SortName"
                            "&EnableImages=false&EnableUserData=false", token=key)
            total = res.get("TotalRecordCount") or 0
            items = res.get("Items") or []
            if not items:
                break
            for i in items:
                agregar_jsonl(ruta_cola, {"id": i["Id"], "titulo": i.get("Name"),
                                          "ano": i.get("ProductionYear")})
            desde += len(items)
            print(f"cola {desde}/{total}")
        print(f"COLA OK {desde} películas -> {ruta_cola}")
        return

    if args.clasificar:
        # Solo API key, sin autenticar usuario capturas (no rota su clave).
        candidatos, con_subs, multi_audio, exts = [], 0, 0, {}
        escaneadas = 0
        desde = 0
        t0 = time.time()
        while escaneadas < args.clasificar:
            limite = min(100, args.clasificar - escaneadas)
            res, ms, _ = api(
                base, "/Items?IncludeItemTypes=Movie&Recursive=true"
                f"&StartIndex={desde}&Limit={limite}&SortBy=SortName"
                "&Fields=Path,MediaStreams&EnableImages=false"
                "&EnableUserData=false", token=key, timeout=45)
            items = res.get("Items") or []
            if not items:
                break
            for i in items:
                pistas = i.get("MediaStreams") or []
                audios = [p for p in pistas if p.get("Type") == "Audio"]
                subs = [p for p in pistas if p.get("Type") == "Subtitle"]
                ext = os.path.splitext(i.get("Path") or "")[1].lower() or "(sin ext)"
                exts[ext] = exts.get(ext, 0) + 1
                if subs:
                    con_subs += 1
                if len(audios) >= 2:
                    multi_audio += 1
                if subs or len(audios) >= 2:
                    candidatos.append({
                        "id": i["Id"], "titulo": i.get("Name"),
                        "ano": i.get("ProductionYear"), "ext": ext,
                        "audios": [info_pista(p) for p in audios],
                        "subtitulos": [info_pista(p) for p in subs]})
            escaneadas += len(items)
            desde += len(items)
            print(f"clasificar {escaneadas}/{args.clasificar} "
                  f"candidatos={len(candidatos)} pagina_ms={ms}")
            if len([c for c in candidatos
                    if c["subtitulos"] and len(c["audios"]) >= 2]) >= 10:
                break
        clasif = {"fecha": ahora(), "escaneadas": escaneadas,
                  "con_subtitulos": con_subs, "multi_audio": multi_audio,
                  "extensiones": exts, "ms_total": int((time.time() - t0) * 1000),
                  "candidatos": candidatos[:50]}
        with open(os.path.join(args.salida, "clasificacion.json"), "w",
                  encoding="utf-8") as f:
            json.dump(clasif, f, ensure_ascii=False, indent=1)
        print(json.dumps({k: clasif[k] for k in
                          ("escaneadas", "con_subtitulos", "multi_audio",
                           "extensiones", "ms_total")}, ensure_ascii=False))
        for c in candidatos[:15]:
            print("CANDIDATO", c["id"][:8], c["titulo"], c["ano"], c["ext"],
                  "audios=", len(c["audios"]), "subs=", len(c["subtitulos"]))
        return

    # Lock único: dos probadores rotan la clave capturas y se invalidan.
    ruta_lock = os.path.join(args.salida, "probador.lock")
    if os.path.exists(ruta_lock) and not args.forzar_lock:
        raise SystemExit("LOCK presente (otro probador?): " + ruta_lock +
                         " — verificar proceso antes de --forzar-lock")
    with open(ruta_lock, "w", encoding="utf-8") as f:
        f.write(json.dumps({"pid": os.getpid(), "fecha": ahora(),
                            "sin_ui": args.sin_ui, "via": args.via}))
    probador = Probador(base, args.db, args.salida,
                        sin_ui=args.sin_ui, via=args.via)
    try:
        if not args.sin_ui:
            probador.abrir_navegador()
        if args.ids:
            ids = [x.strip() for x in args.ids.split(",") if x.strip()]
        elif args.item_id:
            ids = [args.item_id]
        else:
            cola = leer_jsonl(os.path.join(args.salida, "cola.jsonl"))
            hechos = {r["id"] for r in leer_jsonl(
                os.path.join(args.salida, "resultados.jsonl"))}
            ids = []
            if args.incluir_avengers:
                av, _, _ = api(base, "/Items?SearchTerm=Avengers&IncludeItemTypes=Movie"
                               "&Recursive=true&Limit=20", token=key)
                for i in av.get("Items", []):
                    if i.get("ProductionYear") == 2012 and i["Id"] not in hechos:
                        ids.append(i["Id"])
                        break
            for entrada in cola:
                if len(ids) >= args.cantidad:
                    break
                if entrada["id"] not in hechos and entrada["id"] not in ids:
                    ids.append(entrada["id"])
        print(f"LOTE {len(ids)} películas, inicio {ahora()} paralelo={args.paralelo} sin_ui={args.sin_ui}")
        if args.paralelo > 1 and args.sin_ui:
            from concurrent.futures import ThreadPoolExecutor, as_completed
            def _una(item_id):
                try:
                    return probador.probar(item_id)
                except Exception as e:
                    return {"id": item_id, "fecha": ahora(), "veredicto": "🔴 error de prueba",
                            "reproduce": False, "errores": [sanear(e)]}
            with ThreadPoolExecutor(max_workers=args.paralelo) as ex:
                futs = {ex.submit(_una, i): i for i in ids}
                for n, fut in enumerate(as_completed(futs), 1):
                    r = fut.result()
                    agregar_jsonl(os.path.join(args.salida, "resultados.jsonl"), r)
                    if not r.get("reproduce"):
                        agregar_jsonl(os.path.join(args.salida, "cola-reparacion.jsonl"), {
                            "id": r["id"], "titulo": r.get("titulo"), "ano": r.get("ano"),
                            "veredicto": r.get("veredicto"), "errores": r.get("errores"),
                            "fecha": ahora(), "frente_dueno_sugerido": "reproduccion/ventanas 087073f2"})
                    print(f"[{n}/{len(ids)}] {r.get('veredicto')} {r.get('titulo')} "
                          f"({r.get('ano')}) total={r.get('ms_total')}ms errores={r.get('errores')}", flush=True)
            ids = []
        for n, item_id in enumerate(ids, 1):
            try:
                r = probador.probar(item_id)
            except Exception as e:
                if "401" in str(e):
                    print(f"401 en {item_id[:8]}: re-autenticando y reintentando")
                    probador.reautenticar(base, args.db)
                    try:
                        r = probador.probar(item_id)
                    except Exception as e2:
                        r = {"id": item_id, "fecha": ahora(), "veredicto": "🔴 error de prueba",
                             "reproduce": False, "errores": [sanear(e2)]}
                    agregar_jsonl(os.path.join(args.salida, "resultados.jsonl"), r)
                    print(f"[{n}/{len(ids)}] {r.get('veredicto')} {r.get('titulo')}")
                    continue
                r = {"id": item_id, "fecha": ahora(), "veredicto": "🔴 error de prueba",
                     "reproduce": False, "errores": [sanear(e)]}
            agregar_jsonl(os.path.join(args.salida, "resultados.jsonl"), r)
            if not r.get("reproduce"):
                agregar_jsonl(os.path.join(args.salida, "cola-reparacion.jsonl"), {
                    "id": r["id"], "titulo": r.get("titulo"), "ano": r.get("ano"),
                    "veredicto": r.get("veredicto"), "errores": r.get("errores"),
                    "fecha": ahora(), "frente_dueno_sugerido": "reproduccion/ventanas 087073f2"})
            print(f"[{n}/{len(ids)}] {r.get('veredicto')} {r.get('titulo')} "
                  f"({r.get('ano')}) arranque_frame={r.get('ms_primer_frame')}ms "
                  f"total={r.get('ms_total')}ms errores={r.get('errores')}")
    finally:
        probador.cerrar()
        try:
            os.remove(ruta_lock)
        except OSError:
            pass
    print("FIN", ahora())


if __name__ == "__main__":
    main()
