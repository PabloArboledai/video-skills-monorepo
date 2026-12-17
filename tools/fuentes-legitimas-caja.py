#!/usr/bin/env python3
"""Caja masiva de fuentes legitimas para CiverPlay.

Pega una lista de URLs (una por linea, estilo tabla) y el sistema:
  1. valida que el dominio sea de una fuente legitima/dominio publico
     conocida (lista blanca; todo lo demas se rechaza con motivo),
  2. verifica activo/inactivo por HTTP,
  3. registra en el catalogo sources/fuentes-legitimas.json
     (deduplicado; los inactivos quedan marcados no_contemplar).

NO agrega indexers de copias no autorizadas a Prowlarr/Radarr/Sonarr,
no toca lo que el usuario puso manualmente y no dispara descargas.

Uso:
  python3 tools/fuentes-legitimas-caja.py servir [--puerto 18798]
  python3 tools/fuentes-legitimas-caja.py agregar lista.txt
  echo "https://archive.org/" | python3 tools/fuentes-legitimas-caja.py agregar -
  python3 tools/fuentes-legitimas-caja.py listar
  python3 tools/fuentes-legitimas-caja.py verificar
"""
import argparse
import copy
import gzip
import threading
import csv
import html
import io
import time
import json
import os
import re
import sys
import unicodedata
import urllib.error
import urllib.request
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOGO = os.path.join(RAIZ, "sources", "fuentes-legitimas.json")
INVENTARIO = os.path.join(RAIZ, "sources", "catalogo-inventario.json")
DISENO = os.path.join(RAIZ, "sources", "diseno.json")
CONFIG = os.path.join(RAIZ, "sources", "config.json")
IDIOMA = os.path.join(RAIZ, "sources", "idioma-inventario.json")
DESCUBRIR = os.path.join(RAIZ, "sources", "descubrir-espanol.json")
CATALOGO_ES = os.path.join(RAIZ, "sources", "catalogo-espanol-oficial.json")
SYNC = os.path.join(RAIZ, "sources", "sync-estado.json")
SOLICITUDES = os.path.join(RAIZ, "sources", "solicitudes.json")
REGLA_IDIOMA = ("Audio en español obligatorio y prioritario: sin audio "
                "en español NO se marca listo; los subtítulos en "
                "español son apoyo, no sustituyen el audio.")
# Token admin: archivo 600 fuera del repo (solo ruta, nunca valor en git)
TOKEN_FILE = os.environ.get(
    "FUENTES_ADMIN_TOKEN_FILE",
    os.path.join(RAIZ, "admin-token.txt"))


_JSON_CACHE = {}
_JSON_LOCK = threading.Lock()

def leer_json(ruta, defecto):
    """JSON con caché por mtime: evita releer/parsear catálogos grandes
    en cada request (causa del 524 con servidor de un hilo)."""
    try:
        mtime = os.path.getmtime(ruta)
    except Exception:
        return copy.deepcopy(defecto)
    with _JSON_LOCK:
        hit = _JSON_CACHE.get(ruta)
        if hit and hit[0] == mtime:
            return copy.deepcopy(hit[1])
    try:
        with open(ruta, encoding="utf-8") as f:
            datos = json.load(f)
    except Exception:
        return copy.deepcopy(defecto)
    with _JSON_LOCK:
        _JSON_CACHE[ruta] = (mtime, datos)
    return copy.deepcopy(datos)


def guardar_json(ruta, datos):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)


def token_admin_ok(cabecera):
    try:
        with open(TOKEN_FILE, encoding="utf-8") as f:
            esperado = f.read().strip()
    except Exception:
        return False
    return bool(esperado) and cabecera == esperado

# dominio -> (nombre, tipo, nota de derechos)
LEGITIMAS = {
    "archive.org": ("Internet Archive", "archivo",
                    "verificar licencia por titulo (Usage)"),
    "loc.gov": ("Library of Congress", "archivo",
                "derechos por item; National Screening Room"),
    "images.nasa.gov": ("NASA Image and Video Library", "archivo",
                        "material NASA dominio publico; revisar creditos"),
    "images-api.nasa.gov": ("NASA API", "api", "sin clave"),
    "commons.wikimedia.org": ("Wikimedia Commons", "archivo",
                              "solo licencia libre/dominio publico"),
    "upload.wikimedia.org": ("Wikimedia Commons (archivos)", "archivo",
                             "licencia por archivo"),
    "europeana.eu": ("Europeana", "archivo", "derechos por item"),
    "openbeelden.nl": ("Open Beelden", "archivo",
                       "licencias abiertas por item"),
    "publicdomainreview.org": ("Public Domain Review", "catalogo",
                               "dominio publico"),
    "gutenberg.org": ("Project Gutenberg", "libros", "dominio publico"),
    "librivox.org": ("LibriVox", "audio", "dominio publico"),
    "catalog.archives.gov": ("NARA Catalog", "archivo", "dominio publico federal EEUU, verificar item"),
    "player.bfi.org.uk": ("BFI Player Free", "cine", "coleccion gratuita BFI, verificar item"),
    "ina.fr": ("INA", "archivo", "archivo audiovisual frances, verificar derechos"),
    "eso.org": ("ESO", "video", "licencia ESO CC, verificar item"),
    "coverr.co": ("Coverr", "video", "video stock gratuito, verificar licencia"),
    "mixkit.co": ("Mixkit", "video", "stock gratuito, verificar licencia"),
    "standardebooks.org": ("Standard Ebooks", "libros", "dominio publico"),
    "openlibrary.org": ("Open Library", "libros", "verificar prestamo/derechos"),
    "cervantesvirtual.com": ("Biblioteca Virtual Cervantes", "libros", "verificar item"),
    "memoriachilena.gob.cl": ("Memoria Chilena", "archivo", "verificar item"),
    "freemusicarchive.org": ("Free Music Archive", "audio", "licencia CC por pista"),
    "ccmixter.org": ("ccMixter", "audio", "licencia CC por pista"),
    "jamendo.com": ("Jamendo", "audio", "licencia por pista"),
    "rijksmuseum.nl": ("Rijksmuseum", "imagenes", "open data, verificar item"),
    "digitalcollections.nypl.org": ("NYPL Digital Collections", "imagenes", "dominio publico marcado"),
    "wellcomecollection.org": ("Wellcome Collection", "imagenes", "licencia por item"),
    "oldbookillustrations.com": ("Old Book Illustrations", "imagenes", "dominio publico"),
    "lifeofpix.com": ("Life of Pix", "imagenes", "gratuito, verificar licencia"),
    "musopen.org": ("Musopen", "musica", "musica clasica dominio publico"),
    "imslp.org": ("IMSLP", "musica", "partituras dominio publico, verificar pais"),
    "si.edu": ("Smithsonian Open Access", "imagenes", "CC0 marcado"),
    "metmuseum.org": ("Met Open Access", "imagenes", "CC0 marcado"),
    "artic.edu": ("Art Institute of Chicago", "imagenes", "CC0 marcado"),
    "hathitrust.org": ("HathiTrust", "libros", "dominio publico marcado"),
    "doaj.org": ("DOAJ", "revistas", "revistas academicas acceso abierto"),
    "unsplash.com": ("Unsplash", "imagenes", "licencia Unsplash"),
    "pexels.com": ("Pexels", "video", "licencia Pexels foto/video"),
    "pixabay.com": ("Pixabay", "imagenes", "licencia Pixabay"),
    "wikisource.org": ("Wikisource", "libros", "dominio publico/CC"),
    "biodiversitylibrary.org": ("Biodiversity Heritage Library", "libros", "dominio publico/CC"),
}

# dominio -> (categoria exclusiva, pais, contenidos, plataformas perfectas)
META = {
 "archive.org": ("peliculas", "EEUU/global", "peliculas, series clasicas, libros, audio, revistas", "Radarr, Sonarr, Readarr, Lidarr, CiverPlay, Seerr"),
 "loc.gov": ("revistas-periodicos", "EEUU", "periodicos historicos, fotos, cine, mapas", "Readarr, CiverPlay"),
 "images.nasa.gov": ("imagenes", "EEUU", "foto y video espacial", "CiverPlay"),
 "images-api.nasa.gov": ("imagenes", "EEUU", "API foto/video espacial", "CiverPlay"),
 "commons.wikimedia.org": ("imagenes", "global", "imagen, audio, video licencia libre", "CiverPlay, Lidarr"),
 "upload.wikimedia.org": ("imagenes", "global", "archivos licencia libre", "CiverPlay"),
 "europeana.eu": ("catalogo-mixto", "Europa", "arte, libros, foto, audiovisual", "CiverPlay, Readarr"),
 "openbeelden.nl": ("series-tv", "Paises Bajos", "TV y cine archivo abierto", "Sonarr, Radarr, CiverPlay"),
 "publicdomainreview.org": ("catalogo-mixto", "global", "curaduria dominio publico", "CiverPlay, Readarr"),
 "gutenberg.org": ("libros", "EEUU/global", "ebooks dominio publico", "Readarr"),
 "librivox.org": ("audiolibros", "global", "audiolibros dominio publico", "Lidarr, CiverPlay"),
 "catalog.archives.gov": ("catalogo-mixto", "EEUU", "archivo federal foto/video/docs", "CiverPlay"),
 "player.bfi.org.uk": ("peliculas", "Reino Unido", "cine gratuito BFI", "Radarr, CiverPlay"),
 "ina.fr": ("series-tv", "Francia", "TV/radio archivo frances", "Sonarr, CiverPlay"),
 "eso.org": ("imagenes", "Europa/Chile", "astrofoto y video CC", "CiverPlay"),
 "coverr.co": ("peliculas", "global", "video stock gratuito", "CiverPlay"),
 "mixkit.co": ("peliculas", "global", "video stock gratuito", "CiverPlay"),
 "standardebooks.org": ("libros", "global", "ebooks dominio publico editados", "Readarr"),
 "openlibrary.org": ("libros", "global", "catalogo y prestamo libros", "Readarr"),
 "cervantesvirtual.com": ("libros", "Espana", "literatura espanola", "Readarr"),
 "memoriachilena.gob.cl": ("libros", "Chile", "patrimonio chileno libros/foto/audio", "Readarr, CiverPlay"),
 "freemusicarchive.org": ("audio-musica", "global", "musica CC", "Lidarr"),
 "ccmixter.org": ("audio-musica", "global", "musica CC/remix", "Lidarr"),
 "jamendo.com": ("audio-musica", "global", "musica licencia por pista", "Lidarr"),
 "rijksmuseum.nl": ("imagenes", "Paises Bajos", "arte open data", "CiverPlay"),
 "digitalcollections.nypl.org": ("imagenes", "EEUU", "foto/grabados dominio publico", "CiverPlay"),
 "wellcomecollection.org": ("imagenes", "Reino Unido", "ciencia/medicina imagen y libros", "CiverPlay, Readarr"),
 "oldbookillustrations.com": ("imagenes", "global", "ilustraciones libros antiguos PD", "CiverPlay"),
 "lifeofpix.com": ("imagenes", "global", "foto gratuita", "CiverPlay"),
 "musopen.org": ("audio-musica", "global", "musica clasica PD", "Lidarr"),
 "imslp.org": ("audio-musica", "global", "partituras PD", "Lidarr, Readarr"),
 "si.edu": ("imagenes", "EEUU", "Smithsonian CC0 foto/objetos", "CiverPlay"),
 "metmuseum.org": ("imagenes", "EEUU", "arte Met CC0", "CiverPlay"),
 "artic.edu": ("imagenes", "EEUU", "arte Chicago CC0", "CiverPlay"),
 "hathitrust.org": ("libros", "EEUU/global", "libros/revistas PD", "Readarr"),
 "doaj.org": ("revistas-periodicos", "global", "revistas academicas abiertas", "Readarr"),
 "unsplash.com": ("imagenes", "global", "foto stock licencia Unsplash", "CiverPlay"),
 "pexels.com": ("peliculas", "global", "foto/video stock Pexels", "CiverPlay"),
 "pixabay.com": ("imagenes", "global", "foto/video/musica Pixabay", "CiverPlay, Lidarr"),
 "wikisource.org": ("libros", "global", "textos fuente PD/CC", "Readarr"),
 "biodiversitylibrary.org": ("libros", "global", "libros/revistas biodiversidad PD", "Readarr"),
 "tubitv.com": ("peliculas", "EEUU/global", "cine y TV gratis con anuncios", "Radarr, Sonarr, CiverPlay"),
 "plutotv.com": ("series-tv", "global", "TV y cine gratis con anuncios", "Sonarr, Radarr, CiverPlay"),
 "filmpreservation.org": ("peliculas", "EEUU", "preservacion cine, peliculas restauradas", "Radarr, CiverPlay"),
 "arte.tv": ("series-tv", "Europa", "TV cultural europea gratis", "Sonarr, CiverPlay"),
 "rtve.es": ("series-tv", "Espana", "TV y radio publica espanola", "Sonarr, CiverPlay"),
 "pbs.org": ("series-tv", "EEUU", "TV publica EEUU documentales/series", "Sonarr, CiverPlay"),
 "manybooks.net": ("libros", "global", "ebooks gratis clasicos e indie", "Readarr"),
 "feedbooks.com": ("libros", "global", "ebooks dominio publico", "Readarr"),
 "ndl.iitkgp.ac.in": ("libros", "India", "biblioteca digital nacional India", "Readarr"),
 "pgdp.net": ("libros", "global", "Distributed Proofreaders, textos PD", "Readarr"),
 "gutenberg.net.au": ("libros", "Australia", "Project Gutenberg Australia PD", "Readarr"),
 "ebooksgratuits.com": ("libros", "Francia", "ebooks gratuitos en frances PD", "Readarr"),
 "rawpixel.com": ("imagenes", "global", "imagenes dominio publico/CC0", "CiverPlay"),
 "burst.shopify.com": ("imagenes", "global", "foto stock gratuita Burst", "CiverPlay"),
 "stocksnap.io": ("imagenes", "global", "foto stock CC0", "CiverPlay"),
 "gratisography.com": ("imagenes", "global", "foto gratuita", "CiverPlay"),
 "picjumbo.com": ("imagenes", "global", "foto stock gratuita", "CiverPlay"),
 "kaboompics.com": ("imagenes", "global", "foto stock gratuita", "CiverPlay"),
 "incompetech.com": ("audio-musica", "global", "musica CC Kevin MacLeod", "Lidarr"),
 "bensound.com": ("audio-musica", "global", "musica royalty-free", "Lidarr"),
 "audionautix.com": ("audio-musica", "global", "musica CC", "Lidarr"),
 "chosic.com": ("audio-musica", "global", "musica gratuita CC", "Lidarr"),
 "doabooks.org": ("libros", "global", "libros academicos acceso abierto", "Readarr"),
 "oapen.org": ("libros", "Europa", "libros academicos acceso abierto", "Readarr"),
 "arxiv.org": ("revistas-periodicos", "global", "preprints academicos abiertos", "Readarr"),
 "redalyc.org": ("revistas-periodicos", "Latinoamerica", "revistas cientificas abiertas", "Readarr"),
 "scielo.org": ("revistas-periodicos", "Latinoamerica", "revistas cientificas abiertas", "Readarr"),
 "dialnet.unirioja.es": ("revistas-periodicos", "Espana", "revistas/tesis espanolas", "Readarr"),
 "dp.la": ("catalogo-mixto", "EEUU", "Digital Public Library of America", "CiverPlay, Readarr"),
 "britishmuseum.org": ("imagenes", "Reino Unido", "coleccion British Museum CC", "CiverPlay"),
 "trove.nla.gov.au": ("catalogo-mixto", "Australia", "Trove: libros, periodicos, foto Australia", "Readarr, CiverPlay"),
 "nfb.ca": ("peliculas", "Canada", "National Film Board cine gratis", "Radarr, CiverPlay"),
 "getty.edu": ("imagenes", "EEUU", "Getty Open Content CC0", "CiverPlay"),
 "clevelandart.org": ("imagenes", "EEUU", "Cleveland Museum Open Access CC0", "CiverPlay"),
}

# Sin lista blanca: entra cualquier dominio activo por HTTP, salvo
# indexers conocidos de copias no autorizadas.
BLOQUEADOS = ("thepiratebay", "yts.", "yify", "limetorrents", "1337x",
              "rarbg", "torrentgalaxy", "nyaa.", "kickasstorrents",
              "eztv.", "torrentz", "magnetdl", "solidtorrents",
              "btdig", "torlock", "glodls", "zooqle", "skytorrents")
CATEGORIAS = ["peliculas", "series-tv", "imagenes", "libros",
              "revistas-periodicos", "audio-musica", "audiolibros",
              "catalogo-mixto"]


def meta_de(url):
    host = (urlparse(url).hostname or "").lower()
    dom = dominio_legitimo(host)
    cat, pais, cont, plat = META.get(dom) or META.get(host) or \
        META.get(fuente_raiz(url)) or \
        ("catalogo-mixto", "global", "verificar", "CiverPlay")
    return {"categoria": cat, "pais": pais, "contenidos": cont,
            "plataformas": plat}


# --- Agrupacion honesta: rutas de un mismo dominio = UNA fuente ---
SUFIJOS_DOBLES = ("gob.mx", "gob.cl", "gov.au", "gov.uk", "co.uk",
                  "org.uk", "ac.uk", "com.mx", "com.au", "edu.au",
                  "gob.es", "org.mx")

def fuente_raiz(url):
    """Dominio raiz de la fuente: archive.org/details/x y
    archive.org/details/y son la MISMA fuente con dos rutas."""
    host = (urlparse(url).hostname or "").lower()
    if host.startswith("www."):
        host = host[4:]
    conocido = dominio_legitimo(host)
    if conocido:
        raiz = conocido[4:] if conocido.startswith("www.") else conocido
        # subdominios conocidos se quedan en su dominio registrable
        partes = raiz.split(".")
        if raiz.endswith(SUFIJOS_DOBLES):
            return ".".join(partes[-3:])
        return ".".join(partes[-2:]) if len(partes) > 2 else raiz
    partes = host.split(".")
    if len(partes) >= 3 and ".".join(partes[-2:]) in SUFIJOS_DOBLES:
        return ".".join(partes[-3:])
    return ".".join(partes[-2:]) if len(partes) >= 2 else host


def agrupar(fuentes):
    """Agrupa rutas por fuente raiz. Conteo honesto: 1 fuente,
    N rutas/subcolecciones."""
    grupos = {}
    for f in fuentes:
        raiz = fuente_raiz(f["url"])
        g = grupos.setdefault(raiz, {
            "dominio": raiz, "nombre": f.get("nombre") or raiz,
            "rutas": [], "categorias": set(), "activas": 0})
        g["rutas"].append(f)
        if f.get("categoria"):
            g["categorias"].add(f["categoria"])
        if f.get("estado", "activa") == "activa" and f.get("activo"):
            g["activas"] += 1
    salida = []
    for g in grupos.values():
        g = dict(g)
        g["categorias"] = sorted(g["categorias"])
        g["total_rutas"] = len(g["rutas"])
        g["activa"] = g["activas"] > 0
        salida.append(g)
    return sorted(salida, key=lambda g: (-g["total_rutas"],
                                         g["dominio"]))


def ahora():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def cargar():
    return leer_json(CATALOGO, {"fuentes": []})


def guardar(datos):
    os.makedirs(os.path.dirname(CATALOGO), exist_ok=True)
    with open(CATALOGO, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)


def dominio_legitimo(host):
    host = (host or "").lower()
    for dom in LEGITIMAS:
        if host == dom or host.endswith("." + dom):
            return dom
    return None


def verificar_http(url, timeout=15, reintentos=3):
    """Activo si responde; 403/429 = servidor vivo que limita bots
    (alcanzable, no caido). Reintenta con espera creciente."""
    ultimo = {"activo": False, "error": "sin_intento"}
    for intento in range(max(1, reintentos)):
        req = urllib.request.Request(
            url, method="GET",
            headers={"User-Agent": "CiverPlay-fuentes/1.0 "
                                   "(+https://fuentes-hp.inea.mx)"})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                r.read(2048)
                return {"activo": r.status < 400, "http": r.status}
        except urllib.error.HTTPError as e:
            if e.code in (403, 429):
                return {"activo": True, "http": e.code,
                        "nota": "alcanzable; limita bots"}
            ultimo = {"activo": False, "http": e.code,
                      "error": f"HTTP{e.code}"}
        except Exception as e:
            ultimo = {"activo": False, "error": type(e).__name__}
        if intento < reintentos - 1:
            time.sleep(2 * (intento + 1))
    return ultimo


def auto_sanar():
    """Auto-healing continuo: re-verifica y reactiva toda fuente que
    responda, salvo las desactivadas/archivadas MANUALMENTE por clic
    (campo manual=true), que nunca se tocan. Las que sigan caidas
    quedan contempladas en reintento con contador de fallos."""
    datos = cargar()
    informe = []
    for f in datos["fuentes"]:
        if f.get("manual") and f.get("estado") in ("desactivada",
                                                   "archivada"):
            informe.append({"url": f["url"], "resultado":
                            "manual_no_tocada"})
            continue
        salud = verificar_http(f["url"])
        f.update({"activo": salud["activo"], "http": salud.get("http"),
                  "error": salud.get("error"), "nota": salud.get("nota"),
                  "verificada": ahora()})
        if salud["activo"]:
            f["estado"] = "activa"
            f["no_contemplar"] = False
            f["fallos"] = 0
            informe.append({"url": f["url"], "resultado": "activa",
                            "http": salud.get("http")})
        else:
            f["fallos"] = int(f.get("fallos") or 0) + 1
            f["no_contemplar"] = True
            f["proximo_reintento"] = "siguiente ciclo auto-sanar"
            informe.append({"url": f["url"], "resultado": "en_reintento",
                            "fallos": f["fallos"],
                            "error": salud.get("error")})
    guardar(datos)
    registrar_sync()
    return informe


def registrar_sync(motivo="fuentes"):
    """Sync al agregar/activar/desactivar/quitar fuente: marca el estado
    y lanza en segundo plano el filtro de Seerr (solo disponibles) para
    que su descubrimiento se actualice sin reiniciar nada. El proxy de
    Seerr ademas vigila este archivo por mtime como respaldo."""
    guardar_json(SYNC, {"ultima_sync": ahora(), "motivo": motivo,
                        "descubrir_items": len(cargar_descubrir())})
    if os.environ.get("SEERR_FILTRO_SYNC") == "0":
        return
    filtro = os.path.join(RAIZ, "tools", "seerr-filtro.py")
    if os.path.exists(filtro):
        try:
            import subprocess
            subprocess.Popen(
                [sys.executable, filtro, "sync", motivo],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                start_new_session=True)
        except Exception:
            pass  # el proxy re-sincroniza solo al ver el mtime nuevo

def procesar_lineas(lineas, verificar=True):
    datos = cargar()
    existentes = {f["url"] for f in datos["fuentes"]}
    resultados = []
    for cruda in lineas:
        linea = cruda.strip().strip(",;")
        if not linea or linea.startswith("#"):
            continue
        # acepta "https://archive.org/ 2" o "nombre | url"
        m = re.search(r"https?://[^\s|]+", linea)
        if not m:
            resultados.append({"entrada": linea, "estado": "rechazada",
                               "motivo": "sin URL"})
            continue
        url = m.group(0).rstrip(").,")
        host = (urlparse(url).hostname or "").lower()
        if any(b in host for b in BLOQUEADOS):
            resultados.append({
                "entrada": url, "estado": "rechazada",
                "motivo": "indexer conocido de copias no autorizadas"})
            continue
        dom = dominio_legitimo(host)
        if url in existentes:
            resultados.append({"entrada": url, "estado": "duplicada"})
            continue
        nombre, tipo, nota = LEGITIMAS.get(
            dom, (host, "catalogo-mixto",
                  "fuente agregada por usuario/agente; verificar derechos"))
        salud = verificar_http(url) if verificar else {"activo": None}
        fuente = {"url": url, "nombre": nombre, "tipo": tipo,
                  "estado": "activa",
                  "derechos": nota, "activo": salud["activo"],
                  "http": salud.get("http"), "error": salud.get("error"),
                  "no_contemplar": salud["activo"] is False,
                  "agregada": ahora(), "verificada": ahora(),
                  **meta_de(url)}
        datos["fuentes"].append(fuente)
        existentes.add(url)
        resultados.append({"entrada": url, "estado": "agregada",
                           "activo": salud["activo"],
                           "http": salud.get("http")})
    guardar(datos)
    registrar_sync()
    return resultados


def accion(url, verbo):
    """activar/desactivar/archivar/quitar una fuente del catalogo."""
    datos = cargar()
    for i, f in enumerate(datos["fuentes"]):
        if f["url"] == url:
            if verbo == "quitar":
                datos["fuentes"].pop(i)
            elif verbo in ("activar", "desactivar", "archivar"):
                f["estado"] = {"activar": "activa",
                               "desactivar": "desactivada",
                               "archivar": "archivada"}[verbo]
                # clic humano manda: auto-sanar nunca reactiva manuales
                f["manual"] = verbo in ("desactivar", "archivar")
                f["no_contemplar"] = f["estado"] != "activa" or \
                    f.get("activo") is False
            else:
                return {"url": url, "estado": "error",
                        "motivo": "verbo desconocido"}
            guardar(datos)
            registrar_sync(motivo=f"accion-{verbo}")
            return {"url": url, "accion": verbo, "estado": "ok"}
    return {"url": url, "estado": "no_encontrada"}


def diagnostico():
    datos = cargar()
    fuentes = datos["fuentes"]
    for f in fuentes:
        meta = meta_de(f["url"])
        for k, v in meta.items():
            f.setdefault(k, v)
        # categoria guardada generica se corrige con la metadata real
        if f.get("categoria") in (None, "catalogo-mixto") and \
                meta["categoria"] != "catalogo-mixto":
            f["categoria"] = meta["categoria"]
    grupos = agrupar(fuentes)
    inventario = cargar_inventario()
    return {
        # conteo honesto: fuentes unicas (dominio raiz) vs rutas
        "fuentes_unicas": len(grupos),
        "rutas_total": len(fuentes),
        "activas_unicas": sum(1 for g in grupos if g["activa"]),
        "grupos": [{k: v for k, v in g.items() if k != "rutas"}
                   | {"rutas": [r["url"] for r in g["rutas"]]}
                   for g in grupos],
        "total": len(fuentes),
        "activas": sum(1 for f in fuentes
                       if f.get("estado", "activa") == "activa"
                       and f.get("activo")),
        "inactivas_no_contemplar": [f["url"] for f in fuentes
                                    if f.get("no_contemplar")],
        "desactivadas": [f["url"] for f in fuentes
                         if f.get("estado") == "desactivada"],
        "archivadas": [f["url"] for f in fuentes
                       if f.get("estado") == "archivada"],
        "manuales_no_tocadas": [f["url"] for f in fuentes
                                if f.get("manual")],
        "en_reintento": [{"url": f["url"], "fallos": f.get("fallos", 0),
                          "error": f.get("error")} for f in fuentes
                         if f.get("no_contemplar")
                         and not f.get("manual")],
        "inventario_items": len(inventario),
        "regla_idioma": REGLA_IDIOMA,
        "inventario_listos_audio_espanol": sum(
            1 for i in inventario if i.get("listo")),
        "inventario_no_listos_sin_audio_espanol": sum(
            1 for i in inventario if not i.get("listo")),
        # categorias: fuentes unicas por tipo (no rutas infladas)
        "categorias": {c: sum(1 for g in grupos
                               if c in g["categorias"])
                       for c in CATEGORIAS},
        "categorias_rutas": {c: sum(1 for f in fuentes
                                     if f.get("categoria") == c)
                             for c in CATEGORIAS},
        "fuentes": fuentes,
    }


def cargar_inventario():
    items = []
    if os.path.exists(INVENTARIO):
        try:
            with open(INVENTARIO, encoding="utf-8") as fh:
                items = json.load(fh).get("items", [])
        except Exception:
            items = []
    # Marca de idioma: listo SOLO con audio en español (regla Rubén)
    marcas = {m.get("titulo", "").lower(): m
              for m in leer_json(IDIOMA, {}).get("items", [])}
    for i in items:
        m = marcas.get(str(i.get("titulo", "")).lower(), {})
        i.setdefault("audio_idioma", m.get("audio_idioma", "sin-verificar"))
        i.setdefault("audio_espanol", bool(m.get("audio_espanol")))
        i.setdefault("subtitulos_espanol",
                     bool(m.get("subtitulos_espanol")))
        i["listo"] = bool(i.get("audio_espanol"))
        i["estado_idioma"] = ("listo: audio español" if i["listo"]
                              else "NO LISTO: sin audio en español")
    return items


def _norm(texto):
    """Minúsculas sin acentos: «pelicula» encuentra «Película»."""
    s = unicodedata.normalize("NFKD", str(texto or ""))
    return "".join(c for c in s if not unicodedata.combining(c)).lower()


TIPOS_DESCUBRIR = ("pelicula", "serie", "sin-clasificar")
DIALECTOS_AUDIO = ("latino", "castellano", "generico", "sin-verificar")
# Ranking de audio: latino primero (preferencia Rubén), luego castellano,
# genérico y al final sin verificar. Aplica dentro de listos/pendientes.
_RANGO_DIALECTO = {d: n for n, d in enumerate(DIALECTOS_AUDIO)}
_TIPO_MAPA = {
    "pelicula": "pelicula", "movie": "pelicula", "film": "pelicula",
    "cine": "pelicula", "largometraje": "pelicula",
    "serie": "serie", "series": "serie", "tv": "serie",
    "television": "serie", "tv-series": "serie", "show": "serie",
}
_DIALECTO_LATINO = {
    "latino", "latam", "espanol-latino", "audio-latino", "es-419",
    "es-mx", "es-ar", "es-co", "es-cl", "es-pe", "es-ve", "es-ec",
    "es-gt", "es-cu", "es-bo", "es-do", "es-hn", "es-py", "es-sv",
    "es-ni", "es-cr", "es-pa", "es-uy", "es-pr",
}
_DIALECTO_CASTELLANO = {
    "castellano", "espana", "espanol-castellano", "audio-castellano",
    "castilian", "es-es",
}
_DIALECTO_GENERICO = {"es", "spa", "esp", "espanol", "spanish",
                      "generico"}


def _valor_norm(valor):
    return _norm(valor).strip().replace("_", "-").replace(" ", "-")


def _tipo_de(item):
    """Tipo SOLO desde campo explícito (tipo/type/mediatype).

    Sin campo explícito el ítem queda 'sin-clasificar': el título
    («La Película», «Temporada 2») y el criterio de cosecha del
    catálogo no prueban el tipo de cada ítem, y no se inventa.
    """
    for campo in ("tipo", "type", "mediatype"):
        v = _valor_norm(item.get(campo, ""))
        if v in _TIPO_MAPA:
            return _TIPO_MAPA[v]
    return "sin-clasificar"


def _dialecto_declarado(item):
    """Dialecto que declara la metadata (audio_dialecto/dialecto/
    idioma/audio_idioma), sin que eso pruebe la pista real."""
    for campo in ("audio_dialecto", "dialecto", "idioma",
                  "audio_idioma"):
        v = _valor_norm(item.get(campo, ""))
        if not v:
            continue
        if v in _DIALECTO_LATINO:
            return "latino"
        if v in _DIALECTO_CASTELLANO:
            return "castellano"
        if v in _DIALECTO_GENERICO or v.startswith("es-"):
            return "generico"
    return "sin-verificar"


def enriquecer_descubrir(item):
    """Estado honesto por título.

    La licencia que declara quien subió el ítem a Archive.org NO prueba
    derechos (hay subidas de terceros con licencia CC falsa) y
    language=spa NO prueba la pista de audio. Solo se habilita
    «Solicitar» con derechos_verificados y audio_pista_verificada
    explícitos en el dato; por defecto ambos son False.

    audio_dialecto efectivo: sin pista verificada es 'sin-verificar'
    aunque la metadata declare latino/castellano/genérico (eso queda
    en audio_dialecto_declarado); los subtítulos nunca cuentan como
    audio. Con pista verificada y sin dialecto declarado: 'generico'.
    """
    i = dict(item)
    i["derechos_verificados"] = bool(i.get("derechos_verificados"))
    i["audio_pista_verificada"] = bool(i.get("audio_pista_verificada"))
    i["tipo"] = _tipo_de(item)
    declarado = _dialecto_declarado(item)
    i["audio_dialecto_declarado"] = declarado
    if not i["audio_pista_verificada"]:
        i["audio_dialecto"] = "sin-verificar"
    elif declarado == "sin-verificar":
        i["audio_dialecto"] = "generico"
    else:
        i["audio_dialecto"] = declarado
    i["listo"] = i["derechos_verificados"] and i["audio_pista_verificada"]
    i["solicitar_habilitado"] = i["listo"]
    # Catalogo oficial ES: seleccionable y reproducible en enlace oficial
    # aunque no sea descargable a disco (sin licencia de descarga).
    i["seleccionable"] = bool(i.get("url"))
    i["ver_oficial"] = i.get("url", "")
    i["descargable"] = bool(i.get("descargable")) and i["listo"]
    faltan = []
    if not i["derechos_verificados"]:
        faltan.append("derechos sin verificar")
    if not i["audio_pista_verificada"]:
        faltan.append("pista de audio en español sin verificar")
    i["motivo_no_listo"] = "; ".join(faltan)
    return i


def _items_descubrir_crudos():
    items = list(leer_json(DESCUBRIR, {}).get("items", []))
    claves = {(i.get("titulo"), i.get("url")) for i in items}
    for i in leer_json(CATALOGO_ES, {}).get("items", []):
        clave = (i.get("titulo"), i.get("url"))
        if clave not in claves:
            items.append(i); claves.add(clave)
    return items


def cargar_descubrir(q="", decada="", estado="", fuente="",
                     tipo="", audio=""):
    items = [enriquecer_descubrir(i) for i in _items_descubrir_crudos()]
    if q:
        tokens = _norm(q).split()
        items = [i for i in items
                 if all(t in _norm(i.get("titulo", "")) for t in tokens)]
    if decada:
        try:
            d = int(decada)
            items = [i for i in items
                     if isinstance(i.get("ano"), int)
                     and d <= i["ano"] < d + 10]
        except (TypeError, ValueError):
            pass
    if estado == "listos":
        items = [i for i in items if i["listo"]]
    elif estado == "pendientes":
        items = [i for i in items if not i["listo"]]
    if fuente:
        items = [i for i in items
                 if _norm(fuente) in _norm(i.get("fuente", ""))]
    # tipo=pelicula|serie solo devuelve clasificados como tal;
    # sin-clasificar nunca se cuela en ninguno de los dos.
    if tipo in TIPOS_DESCUBRIR:
        items = [i for i in items if i["tipo"] == tipo]
    if audio in DIALECTOS_AUDIO:
        items = [i for i in items if i["audio_dialecto"] == audio]
    # Listos primero; dentro de cada grupo, audio latino > castellano
    # > genérico > sin verificar; luego año reciente (sin año al final).
    items.sort(key=lambda i: (not i["listo"],
                              _RANGO_DIALECTO[i["audio_dialecto"]],
                              -(i["ano"] if isinstance(i.get("ano"), int)
                                else -1)))
    return items


def resumen_descubrir(mostrados):
    total = [enriquecer_descubrir(i) for i in _items_descubrir_crudos()]
    return {
        "total_catalogo": len(total),
        "mostrados": len(mostrados),
        # Conteo honesto: 1 fuente única aunque haya 50 títulos/rutas.
        "fuentes_unicas": len({i.get("fuente", "") for i in mostrados}),
        "listos": sum(1 for i in mostrados if i["listo"]),
        "pendientes": sum(1 for i in mostrados if not i["listo"]),
        "solicitar_habilitado": sum(
            1 for i in mostrados if i["solicitar_habilitado"]),
        "seleccionables": sum(1 for i in mostrados if i["seleccionable"]),
        "descargables_disco": sum(1 for i in mostrados if i["descargable"]),
        "solo_enlace_oficial": sum(
            1 for i in mostrados if i["seleccionable"] and not i["descargable"]),
        "con_ano": sum(1 for i in mostrados
                       if isinstance(i.get("ano"), int)),
        "sin_ano": sum(1 for i in mostrados
                       if not isinstance(i.get("ano"), int)),
        "fuentes": sorted({i.get("fuente", "") for i in mostrados
                           if i.get("fuente")}),
        "por_tipo": {t: sum(1 for i in mostrados if i["tipo"] == t)
                     for t in TIPOS_DESCUBRIR},
        "por_audio_dialecto": {
            d: sum(1 for i in mostrados if i["audio_dialecto"] == d)
            for d in DIALECTOS_AUDIO},
    }

def disponibilidad(titulo):
    """Búsqueda por título sin acentos y por tokens, con el mismo
    resumen honesto de /api/descubrir (listos/pendientes/fuentes)."""
    tokens = _norm(titulo).split()
    hits = [i for i in cargar_descubrir()
            if tokens
            and all(t in _norm(i.get("titulo", "")) for t in tokens)]
    return {"titulo": titulo, "disponible_en_indexer": bool(hits),
            "resultados": hits, "resumen": resumen_descubrir(hits),
            "sync": leer_json(SYNC, {})}

def exportar_csv():
    salida = io.StringIO()
    w = csv.writer(salida)
    w.writerow(["nombre", "url", "categoria", "pais", "contenidos",
                "plataformas", "estado", "activo", "http", "manual",
                "derechos"])
    for f in cargar()["fuentes"]:
        m = meta_de(f["url"])
        w.writerow([f.get("nombre"), f.get("url"), m["categoria"],
                    m["pais"], m["contenidos"], m["plataformas"],
                    f.get("estado", "activa"), f.get("activo"),
                    f.get("http"), bool(f.get("manual")),
                    f.get("derechos")])
    return salida.getvalue()


OPENAPI = {
 "openapi": "3.0.0",
 "info": {"title": "CiverPlay Fuentes / Indexers API", "version": "2.1", "contact": {"name": "Agentes CiverPlay", "url": "https://fuentes-hp.inea.mx/api/docs"},
          "description": "API publica sin clave para personas y agentes: "
                         "fuentes por categoria, estado, inventario y "
                         "agregar en masa. Sin lista blanca; solo se "
                         "rechazan indexers de copias no autorizadas."},
 "servers": [{"url": "https://fuentes-hp.inea.mx"}],
 "paths": {
  "/api/fuentes": {
   "get": {"summary": "Listar fuentes (?cat=libros)",
           "responses": {"200": {"description": "JSON fuentes"}}},
   "post": {"summary": "Agregar fuentes en masa",
            "requestBody": {"content": {"application/json": {"schema": {
             "type": "object", "properties": {"urls": {
              "type": "array", "items": {"type": "string"}}}}}}},
            "responses": {"200": {"description": "resultados por URL"}}}},
  "/api/descubrir": {"get": {"summary": "Descubrir en espanol: ?q= (sin acentos) &decada=1930 &estado=listos|pendientes &fuente= &tipo=pelicula|serie|sin-clasificar &audio=latino|castellano|generico|sin-verificar ; orden listos, audio latino>castellano>generico>sin-verificar; resumen honesto; solicitar solo con derechos+audio verificados",
           "parameters": [
            {"name": "q", "in": "query", "schema": {"type": "string"}, "description": "Titulo, sin acentos, por tokens"},
            {"name": "decada", "in": "query", "schema": {"type": "integer", "example": 1930}},
            {"name": "estado", "in": "query", "schema": {"type": "string", "enum": ["listos", "pendientes"]}},
            {"name": "fuente", "in": "query", "schema": {"type": "string"}, "description": "Fuente presente en el catalogo (ej. Internet Archive)"},
            {"name": "tipo", "in": "query", "schema": {"type": "string", "enum": ["pelicula", "serie", "sin-clasificar"]}, "description": "Solo clasificados como tal; sin tipo explicito = sin-clasificar"},
            {"name": "audio", "in": "query", "schema": {"type": "string", "enum": ["latino", "castellano", "generico", "sin-verificar"]}, "description": "Dialecto efectivo; sin pista verificada = sin-verificar, subtitulos no cuentan"}],
           "responses": {"200": {"description": "OK"}}}},
  "/api/disponibilidad": {"get": {"summary": "Disponibilidad por titulo (?titulo=, sin acentos, por tokens) con resumen honesto listos/pendientes/fuentes_unicas",
           "parameters": [{"name": "titulo", "in": "query", "required": True, "schema": {"type": "string"}}],
           "responses": {"200": {"description": "OK"}}}},
  "/api/sync": {"get": {"summary": "Estado sincronizacion tiempo real fuentes->descubrir/Seerr", "responses": {"200": {"description": "OK"}}}},
  "/api/categorias": {"get": {"summary": "Conteo por categoria",
                              "responses": {"200": {"description": "OK"}}}},
  "/api/estado": {"get": {"summary": "Diagnostico completo",
                          "responses": {"200": {"description": "OK"}}}},
  "/api/inventario": {"get": {"summary": "Inventario catalogo (?q=)",
                              "responses": {"200": {"description": "OK"}}}},
  "/api/admin/accion": {"post": {"summary": "Admin: activar/desactivar/archivar/quitar (X-Admin-Token)",
                                 "responses": {"200": {"description": "OK"}}}},
  "/api/admin/diseno": {"get": {"summary": "Admin: leer diseno", "responses": {"200": {"description": "OK"}}},
                        "put": {"summary": "Admin: redisenar sitio (titulo, css_extra)", "responses": {"200": {"description": "OK"}}}},
  "/api/admin/config": {"get": {"summary": "Admin: leer config", "responses": {"200": {"description": "OK"}}},
                        "put": {"summary": "Admin: guardar config", "responses": {"200": {"description": "OK"}}}},
  "/api/admin/codigo": {"get": {"summary": "Admin: leer codigo fuente", "responses": {"200": {"description": "OK"}}},
                        "put": {"summary": "Admin: editar codigo (valida sintaxis, respaldo)", "responses": {"200": {"description": "OK"}}}},
  "/api/tests": {"get": {"summary": "Pruebas automatizadas del servidor (salud, OpenAPI, categorias, inventario, robots, admin 401)",
                            "tags": ["CI/CD"],
                            "responses": {"200": {"description": "OK con resultados por prueba"}}}},
  "/ayuda-cicd": {"get": {"summary": "Ayuda CI/CD para agentes: runbook revivir/sanar, estado de pruebas",
                            "tags": ["CI/CD"],
                            "responses": {"200": {"description": "HTML ayuda"}}}},
  "/api/admin/auto-sanar": {"post": {"summary": "Admin: auto-sanar fuentes (X-Admin-Token)", "tags": ["Admin"],
                            "responses": {"200": {"description": "OK"}}}},
  "/exportar.json": {"get": {"summary": "Exportar JSON", "tags": ["Exportar"],
                            "responses": {"200": {"description": "JSON"}}}},
  "/exportar.csv": {"get": {"summary": "Exportar CSV", "tags": ["Exportar"],
                            "responses": {"200": {"description": "CSV"}}}},
  "/api/admin/diagnostico": {"get": {"summary": "Admin: diagnostico completo + tests + regla idioma (X-Admin-Token)", "tags": ["Admin"],
                            "responses": {"200": {"description": "OK"}, "401": {"description": "sin token"}}}},
  "/api/admin/fuentes": {"post": {"summary": "Admin: agregar fuentes en masa {urls:[...]} (X-Admin-Token)", "tags": ["Admin"],
                            "responses": {"200": {"description": "resultados"}, "401": {"description": "sin token"}}}},
  "/api/admin/inventario": {"get": {"summary": "Admin: inventario con idioma/listo (X-Admin-Token)", "tags": ["Admin"],
                            "responses": {"200": {"description": "OK"}}}},
  "/api/admin/inventario/idioma": {"post": {"summary": "Admin: marcar idioma {titulo,audio_idioma,audio_espanol,subtitulos_espanol}; listo solo audio es", "tags": ["Admin"],
                            "responses": {"200": {"description": "OK"}}}},
  "/api/admin/solicitar": {"post": {"summary": "Admin: registrar solicitud {titulo,tipo,ano} sin acceso a servidores; devuelve enlace Seerr", "tags": ["Admin"],
                            "responses": {"200": {"description": "OK"}}}},
  "/api/admin/solicitudes": {"get": {"summary": "Admin: listar solicitudes registradas", "tags": ["Admin"],
                            "responses": {"200": {"description": "OK"}}}}}}

PAGINA_API_DOCS = """<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="index,follow">
<title>Fuentes / Indexers — API para agentes (Swagger)</title>
<link rel="stylesheet" href="https://unpkg.com/swagger-ui-dist@5/swagger-ui.css">
<style>body{margin:0;background:#10141d;color:#e8ecf4;font:16px/1.6 system-ui}
main{max-width:1060px;margin:0 auto;padding:24px 18px}code{color:#7cc7ff}
pre{background:#0d1119;border:1px solid #2b3548;border-radius:14px;padding:14px;overflow-x:auto}
a{color:#7cc7ff}.swagger-ui{background:#f7f8fa;border-radius:16px;padding:8px}</style></head><body><main>
<h1>API de Fuentes / Indexers para agentes</h1>
<p>Swagger UI profesional: prueba cada endpoint desde aqui. Lectura y agregar fuentes sin clave, CORS abierto. Admin (diseno/config/codigo/acciones) con cabecera <code>X-Admin-Token</code> (token en HP One <code>~/civerplay-fuentes/admin-token.txt</code>, 600).</p>
<p><a href="/ayuda-cicd">Ayuda CI/CD: pruebas, revivir y sanar</a> · <a href="/api/tests">Correr pruebas automatizadas</a> · <a href="/api/openapi.json">OpenAPI JSON</a> · <a href="/">Volver</a></p>
<div id="swagger-ui"></div>
<h2>Ejemplos curl</h2><pre>curl https://fuentes-hp.inea.mx/api/categorias
curl "https://fuentes-hp.inea.mx/api/fuentes?cat=peliculas"
curl https://fuentes-hp.inea.mx/api/estado
curl https://fuentes-hp.inea.mx/api/tests
curl -X POST https://fuentes-hp.inea.mx/api/fuentes -H "Content-Type: application/json" -d '{"urls":["https://archive.org/"]}'
curl -X POST https://fuentes-hp.inea.mx/api/admin/auto-sanar -H "X-Admin-Token: $TOKEN"
curl https://fuentes-hp.inea.mx/api/admin/diagnostico -H "X-Admin-Token: $TOKEN"
curl -X POST https://fuentes-hp.inea.mx/api/admin/fuentes -H "X-Admin-Token: $TOKEN" -H "Content-Type: application/json" -d '{"urls":["https://archive.org/"]}'
curl -X POST https://fuentes-hp.inea.mx/api/admin/solicitar -H "X-Admin-Token: $TOKEN" -H "Content-Type: application/json" -d '{"titulo":"Ejemplo","tipo":"pelicula"}'
curl -X POST https://fuentes-hp.inea.mx/api/admin/inventario/idioma -H "X-Admin-Token: $TOKEN" -H "Content-Type: application/json" -d '{"titulo":"Ejemplo","audio_idioma":"es","audio_espanol":true}'</pre>
<p><strong>Regla de idioma:</strong> audio en español obligatorio y prioritario. Sin audio en español un título NO se marca listo; subtítulos en español son apoyo, no sustituyen. Agentes externos (Manus y otros) administran todo por esta API con token, sin acceso a los servidores: fuentes, inventario, solicitar, diagnóstico, diseño y config.</p>
<h2>CLI (backend)</h2><pre>python3 tools/fuentes-legitimas-caja.py diagnostico
python3 tools/fuentes-legitimas-caja.py agregar lista.txt
python3 tools/fuentes-legitimas-caja.py verificar
python3 tools/fuentes-legitimas-caja.py auto-sanar
python3 tools/fuentes-legitimas-caja.py servir --puerto 18798</pre>
</main>
<script src="https://unpkg.com/swagger-ui-dist@5/swagger-ui-bundle.js"></script>
<script>window.onload=()=>{SwaggerUIBundle({url:"/api/openapi.json",dom_id:"#swagger-ui",deepLinking:true})}</script>
</body></html>"""

def correr_tests():
    d = diagnostico()
    pruebas = []
    def ok(nombre, cond, detalle=""):
        pruebas.append({"prueba": nombre, "ok": bool(cond), "detalle": detalle})
    ok("diagnostico_total", d["total"] > 0, f"total={d['total']} activas={d['activas']}")
    ok("categorias", bool(d["categorias"]), str(d["categorias"]))
    ok("openapi_valido", OPENAPI.get("openapi") == "3.0.0" and "/api/tests" in OPENAPI["paths"])
    ok("robots_allow", "Google-Extended" in ROBOTS and "Disallow" not in ROBOTS)
    ok("inventario", isinstance(cargar_inventario(), list), f"items={d['inventario_items']}")
    ok("admin_sin_token_rechaza", not token_admin_ok(""))
    ok("exportar_csv", exportar_csv().startswith("nombre,url"))
    ok("regla_idioma_audio_espanol",
       all(i.get("listo") == bool(i.get("audio_espanol"))
           for i in cargar_inventario()),
       "listo solo con audio es")
    ok("admin_api_ampliada",
       all(r in OPENAPI["paths"] for r in (
           "/api/admin/diagnostico", "/api/admin/fuentes",
           "/api/admin/inventario", "/api/admin/inventario/idioma",
           "/api/admin/solicitar", "/api/admin/solicitudes")))
    ok("agrupacion_raiz", fuente_raiz(
        "https://archive.org/details/prelinger") == "archive.org"
        and fuente_raiz("https://archive.org/details/classic_tv")
        == "archive.org"
        and d["fuentes_unicas"] <= d["rutas_total"],
        f"unicas={d['fuentes_unicas']} rutas={d['rutas_total']}")
    return {"ok": all(p["ok"] for p in pruebas), "pruebas": pruebas,
            "fuentes_unicas": d["fuentes_unicas"],
            "rutas_total": d["rutas_total"],
            "total": d["total"], "activas": d["activas"]}


PAGINA_AYUDA_CICD = """<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Fuentes — Ayuda CI/CD para agentes</title>
<style>body{margin:0;background:#10141d;color:#e8ecf4;font:16px/1.6 system-ui}
main{max-width:900px;margin:0 auto;padding:28px 18px}code{color:#7cc7ff}
pre{background:#0d1119;border:1px solid #2b3548;border-radius:14px;padding:14px;overflow-x:auto}a{color:#7cc7ff}</style>
</head><body><main><h1>Ayuda CI/CD para agentes</h1>
<p>Estado y pruebas: <a href="/api/tests">/api/tests</a> · <a href="/api/estado">/api/estado</a> · <a href="/api/docs">Swagger</a></p>
<h2>Flujo seguro (GitOps)</h2><pre>1. Editar en repo, CI local verde: bash ci-local.sh
2. Commit + push con recibo (ls-remote == HEAD)
3. Pull/clone en HP One ~/civerplay-fuentes, respaldo previo
4. Reiniciar servicio, verificar publico 200 x5 + /api/tests ok
5. Si falla: revertir al respaldo, nunca dejar roto</pre>
<h2>Revivir / sanar</h2><pre>curl https://fuentes-hp.inea.mx/api/tests
curl -X POST https://fuentes-hp.inea.mx/api/admin/auto-sanar -H "X-Admin-Token: $TOKEN"
# En HP One: watchdog cada 2 min levanta el servicio; auto-healing cada 15 min
# Manual con clic nunca se toca; caidas quedan en reintento</pre>
<h2>Problemas frecuentes</h2><ul>
<li>502/1033: tunel o servicio caido; watchdog lo levanta, verificar /api/estado.</li>
<li>Fuente no contemplar: respondio mal; auto-healing reintenta, o boton Activar.</li>
<li>Admin 401: falta X-Admin-Token (ruta 600 en HP One).</li></ul>
<p><a href="/">Volver</a></p></main></body></html>"""


ROBOTS = """# CiverPlay Fuentes - acceso abierto para personas, buscadores e IA
User-agent: *
Allow: /

User-agent: Google-Extended
Allow: /

User-agent: GPTBot
Allow: /

User-agent: OAI-SearchBot
Allow: /

User-agent: ChatGPT-User
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: Claude-User
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: CCBot
Allow: /

Sitemap: https://fuentes-hp.inea.mx/sitemap.xml
"""


_PAGINA_CACHE = {}
_PAGINA_LOCK = threading.Lock()

def _sig_archivos(*rutas):
    sig = []
    for r in rutas:
        try:
            sig.append(os.path.getmtime(r))
        except Exception:
            sig.append(0)
    return tuple(sig)

def _pagina_cache(clave, construir):
    """Caché de página renderizada 60 s, invalidada por mtime de datos.
    Sin esto cada visita recalculaba diagnóstico+agrupación de ~1.861
    fuentes en HP One saturado y Cloudflare devolvía 524."""
    ahora_mono = time.monotonic()
    with _PAGINA_LOCK:
        hit = _PAGINA_CACHE.get(clave)
        if hit and ahora_mono - hit[0] < 60:
            return hit[1]
    html_pagina = construir()
    with _PAGINA_LOCK:
        if len(_PAGINA_CACHE) > 64:
            _PAGINA_CACHE.clear()
        _PAGINA_CACHE[clave] = (ahora_mono, html_pagina)
    return html_pagina

def pagina(salida="", cat="", pagina_num=1, por_pagina=50):
    if salida:
        return _pagina_sin_cache(salida, cat, pagina_num, por_pagina)
    clave = ("pagina", cat, pagina_num, por_pagina,
             _sig_archivos(CATALOGO, INVENTARIO, DISENO, IDIOMA))
    return _pagina_cache(clave, lambda: _pagina_sin_cache(
        salida, cat, pagina_num, por_pagina))

def _pagina_sin_cache(salida="", cat="", pagina_num=1, por_pagina=50):
    datos = diagnostico()
    chips = "".join(
        f'<a href="/?cat={c}"><button class="mini" type="button">'
        f'{c} ({datos["categorias"].get(c, 0)})</button></a>'
        for c in CATEGORIAS)
    grupos_todos = []
    for g in agrupar(datos["fuentes"]):
        rutas = [f for f in g["rutas"]
                 if not cat or f.get("categoria") == cat]
        if cat and not rutas:
            continue
        grupos_todos.append((g, rutas))
    total_paginas = max(1, (len(grupos_todos) + por_pagina - 1) // por_pagina)
    pagina_num = min(max(1, pagina_num), total_paginas)
    ini = (pagina_num - 1) * por_pagina
    grupos_pagina = grupos_todos[ini:ini + por_pagina]
    def _link_pag(n, texto):
        q = f"/?p={n}" + (f"&cat={cat}" if cat else "")
        return f'<a href="{q}"><button class="mini" type="button">{texto}</button></a>'
    nav_paginas = ('<nav class="acciones" aria-label="Paginación fuentes">'
        + (_link_pag(pagina_num - 1, "← Anterior") if pagina_num > 1 else "")
        + f'<span class="ayuda">Página {pagina_num} de {total_paginas} · '
          f'{len(grupos_todos)} fuentes · {por_pagina} por página</span>'
        + (_link_pag(pagina_num + 1, "Siguiente →") if pagina_num < total_paginas else "")
        + '</nav>')
    filas = ""
    for g, rutas in grupos_pagina:
        activa = any(f.get("estado", "activa") == "activa"
                     and f.get("activo") for f in rutas)
        salud = "Activa" if activa else "No contemplar"
        clase = "ok" if activa else "off"
        detalle = ""
        for f in rutas:
            url = html.escape(f["url"], quote=True)
            botones = "".join(
                f'<form method="post" action="/accion">'
                f'<input type="hidden" name="url" value="{url}">'
                f'<button class="mini" name="verbo" value="{v}">{v}</button></form>'
                for v in ("activar", "desactivar", "archivar", "quitar"))
            detalle += (
                f'<div class="ruta"><a href="{url}">{html.escape(f["url"])}</a>'
                f'<span class="tipo">{html.escape(f.get("categoria", ""))} · '
                f'{html.escape(f.get("pais", ""))} · '
                f'{html.escape(f.get("estado", "activa"))}'
                f'{" · HTTP " + str(f["http"]) if f.get("http") else ""}</span>'
                f'<span class="tipo">{html.escape(f.get("contenidos", ""))}</span>'
                f'<span class="tipo">Perfecta para: '
                f'{html.escape(f.get("plataformas", ""))}</span>'
                f'<div class="acciones">{botones}</div></div>')
        filas += (
            f'<tr><td><strong>{html.escape(g["nombre"])}</strong>'
            f'<span class="tipo">{html.escape(g["dominio"])}</span></td>'
            f'<td><strong>{len(rutas)} ruta(s)</strong>'
            f'<span class="tipo">tipos: {html.escape(", ".join(g["categorias"]))}</span>'
            f'<details><summary>Ver rutas / subcolecciones</summary>'
            f'{detalle}</details></td>'
            f'<td><span class="badge {clase}">{salud}</span></td></tr>')
    salida_html = (f'<section class="resultado"><h2>Resultado</h2>'
                   f'<pre>{html.escape(salida)}</pre></section>') if salida else ""
    return f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="description" content="Fuentes e indexers para CiverPlay: agrega listas, verifica activas e inactivas y administra el catálogo.">
<title>{html.escape(str(leer_json(DISENO, {}).get("titulo", "CiverPlay — Fuentes / Indexers")))}</title>
<style>{leer_json(DISENO, {}).get("css_extra", "")}</style>
<style>
:root{{--bg:#10141d;--panel:#171d29;--panel2:#1d2535;--texto:#e8ecf4;
--suave:#aeb8ca;--borde:#2b3548;--acento:#e3b341;--acento2:#7cc7ff;
--ok:#62d69a;--off:#f0a35e}}
*{{box-sizing:border-box}}body{{margin:0;background:radial-gradient(900px 500px at 80% -10%,#26334d 0,var(--bg) 55%);color:var(--texto);font:16px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif}}
main{{max-width:1060px;margin:0 auto;padding:28px 18px 56px}}
.hero{{padding:28px 0 18px}}.marca{{color:var(--acento);font-weight:800;letter-spacing:.08em;text-transform:uppercase;font-size:.82rem}}
h1{{font-size:clamp(2rem,6vw,3.4rem);line-height:1.05;margin:.25em 0}}h2{{margin:0 0 14px}}
.lede{{color:var(--suave);max-width:720px;font-size:1.08rem}}
.stats{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:20px 0}}
.stat,.card{{background:color-mix(in srgb,var(--panel) 92%,transparent);border:1px solid var(--borde);border-radius:18px;box-shadow:0 14px 36px #0005}}
.stat{{padding:16px}}.stat b{{display:block;font-size:1.8rem;color:var(--acento2)}}.stat span{{color:var(--suave)}}
.card{{padding:22px;margin:16px 0}}textarea{{width:100%;min-height:190px;resize:vertical;border:1px solid var(--borde);border-radius:14px;background:#0d1119;color:var(--texto);padding:14px;font:15px/1.5 ui-monospace,Consolas,monospace}}
textarea:focus,button:focus-visible,a:focus-visible{{outline:3px solid var(--acento2);outline-offset:2px}}
.botones{{display:flex;flex-wrap:wrap;gap:10px;margin-top:14px}}
button{{border:0;border-radius:999px;padding:12px 20px;font-weight:750;cursor:pointer;background:var(--acento);color:#201804}}
button.secundario{{background:var(--panel2);color:var(--texto);border:1px solid var(--borde)}}
.ayuda{{color:var(--suave);font-size:.94rem}}code{{color:var(--acento2)}}
.tabla{{overflow-x:auto}}table{{width:100%;border-collapse:collapse;min-width:760px}}
th,td{{text-align:left;vertical-align:top;padding:13px 10px;border-bottom:1px solid var(--borde)}}
th{{color:var(--suave);font-size:.82rem;text-transform:uppercase;letter-spacing:.06em}}
a{{color:var(--acento2);overflow-wrap:anywhere}}.tipo{{display:block;color:var(--suave);font-size:.86rem;margin-top:3px}}
.badge{{display:inline-block;border-radius:999px;padding:3px 10px;font-size:.84rem;font-weight:750}}
.badge.ok{{background:#173b2a;color:var(--ok)}}.badge.off{{background:#3d2b18;color:var(--off)}}
.acciones{{display:flex;flex-wrap:wrap;gap:6px}}.ruta{{padding:10px 0;border-bottom:1px dashed var(--borde)}}details summary{{cursor:pointer;color:var(--acento2);margin-top:6px}}button.mini{{padding:6px 10px;font-size:.82rem;background:var(--panel2);color:var(--texto);border:1px solid var(--borde);text-transform:capitalize}}
pre{{white-space:pre-wrap;overflow-wrap:anywhere;background:#0d1119;border:1px solid var(--borde);border-radius:14px;padding:14px;color:#cfe3ff}}
.filtros{{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px;align-items:end;margin:14px 0}}
.filtros label{{display:block;color:var(--suave);font-size:.86rem;margin-bottom:5px}}
.filtros input,.filtros select{{width:100%;border:1px solid var(--borde);border-radius:12px;background:#0d1119;color:var(--texto);padding:11px 12px;font:inherit}}
.tarjetas{{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:14px;margin-top:16px}}
.tarjeta{{background:var(--panel2);border:1px solid var(--borde);border-radius:16px;padding:16px;display:flex;flex-direction:column;gap:8px}}
.tarjeta h3{{margin:0;font-size:1.02rem;line-height:1.3;overflow-wrap:anywhere}}
.tarjeta .meta{{color:var(--suave);font-size:.88rem}}
.tarjeta .acciones{{margin-top:auto}}
button:disabled{{opacity:.45;cursor:not-allowed}}
@media(max-width:640px){{.filtros{{grid-template-columns:1fr}}}}
footer{{color:var(--suave);text-align:center;padding-top:18px}}
@media(max-width:640px){{main{{padding:18px 12px 40px}}.card{{padding:16px}}button{{width:100%}}.acciones button{{width:auto}}}}
</style></head><body><main>
<header class="hero"><div class="marca">CiverPlay · Catálogo abierto</div>
<h1>Fuentes / Indexers</h1>
<nav class="acciones" aria-label="Administración Rubén">
<a href="/"><button class="mini" type="button">Inicio admin</button></a>
<a href="/inventario"><button class="mini" type="button">Inventario</button></a>
<a href="/descubrir"><button class="mini" type="button">Catálogo backend</button></a>
<a href="/api/docs"><button class="mini" type="button">API Swagger</button></a>
<a href="https://jellyseerr-hp.inea.mx"><button class="mini" type="button">Seerr (familia pide)</button></a>
<a href="https://civerplay.com"><button class="mini" type="button">CiverPlay (familia ve)</button></a>
</nav>
<p class="ayuda">Acceso de administración para Rubén: esta página es el backend. La familia solo usa Seerr para pedir y CiverPlay para ver.</p>
<p class="lede"><strong>Audio en español obligatorio:</strong> sin audio en español nada se marca listo; los subtítulos son apoyo. Pega una lista de fuentes. El sistema comprueba si cada una está activa y la registra para aprovecharla en CiverPlay. Las inactivas quedan marcadas «no contemplar».</p>
<div class="stats"><div class="stat"><b>{datos["fuentes_unicas"]}</b><span>fuentes únicas (dominio raíz)</span></div>
<div class="stat"><b>{datos["rutas_total"]}</b><span>rutas / subcolecciones</span></div>
<div class="stat"><b>{datos["activas_unicas"]}</b><span>fuentes activas</span></div>
<div class="stat"><b>{len(datos["inactivas_no_contemplar"])}</b><span>no contemplar</span></div></div></header>
<section class="card"><h2>Agregar en masa</h2>
<form method="post" action="/agregar">
<label for="lista">Una URL por línea</label>
<textarea id="lista" name="lista" placeholder="https://archive.org/&#10;https://archive.org/details/prelinger&#10;https://www.loc.gov/&#10;https://images.nasa.gov/"></textarea>
<div class="botones"><button type="submit">Agregar todas</button></div></form>
<form method="post" action="/verificar"><div class="botones">
<button class="secundario" type="submit">Verificar todas</button></div></form>
<p class="ayuda">También acepta líneas como <code>https://archive.org/ 2</code>.</p></section>
{salida_html}
<section class="card"><h2>Diagnóstico y auto-solución</h2>
<p class="ayuda">El sistema se auto-sana en cada ciclo: re-verifica con reintentos y reactiva toda fuente que responda. Solo quedan fuera las que <strong>tú desactives o archives con clic</strong>; esas nunca se tocan. Las caídas quedan contempladas en reintento con contador de fallos.</p>
<div class="stats"><div class="stat"><b>{len(datos["en_reintento"])}</b><span>en reintento</span></div>
<div class="stat"><b>{len(datos["manuales_no_tocadas"])}</b><span>manuales (no se tocan)</span></div>
<div class="stat"><b>{datos["inventario_items"]}</b><span>ítems en inventario</span></div></div>
<form method="post" action="/auto-sanar"><div class="botones">
<button type="submit">Auto-sanar ahora</button></div></form>
<div class="botones"><a href="/exportar.csv"><button class="secundario" type="button">Exportar CSV</button></a>
<a href="/exportar.json"><button class="secundario" type="button">Exportar JSON</button></a>
<span class="ayuda">Backend de plataformas: el catálogo alimenta Seerr y CiverPlay. La familia solo usa Seerr para pedir y CiverPlay para ver.</span></div></section>
<section class="card"><h2>Fuentes por tipo</h2>
<div class="acciones"><a href="/"><button class="mini" type="button">todas</button></a>{chips}</div>
<p class="ayuda">Conteo honesto: las rutas de un mismo dominio (ej. archive.org/details/…) son <strong>una sola fuente</strong> con varias subcolecciones, no fuentes diferentes. Los filtros cuentan fuentes únicas por tipo.</p></section>
<section class="card"><h2>Todas las fuentes (agrupadas por dominio raíz)</h2><div class="tabla"><table>
<thead><tr><th>Fuente (dominio raíz)</th><th>Rutas / subcolecciones</th><th>Estado</th></tr></thead>
<tbody>{filas}</tbody></table></div>{nav_paginas}</section>
<footer>Acceso público para personas, buscadores y asistentes de IA · <a href="/robots.txt">robots.txt</a> · <a href="/api/docs">API Swagger</a> · <a href="/ayuda-cicd">Ayuda CI/CD</a> · <a href="/api/estado">API de estado</a></footer>
</main></body></html>"""


def pagina_inventario(q=""):
    items = cargar_inventario()
    if q:
        ql = q.lower()
        items = [i for i in items
                 if ql in (i.get("titulo", "") + str(i.get("ano", ""))
                            ).lower()]
    filas = ""
    for i in items[:200]:
        titulo = html.escape(str(i.get("titulo", "")))
        url = html.escape(i.get("url", ""), quote=True)
        buscar = html.escape(
            "https://jellyseerr-hp.inea.mx/search?query="
            + urllib.request.quote(str(i.get("titulo", ""))), quote=True)
        filas += (f'<tr><td><strong>{titulo}</strong>'
                  f'<span class="tipo">Audio: {html.escape(str(i.get("audio_idioma","sin-verificar")))}'
                  f' · {"LISTO" if i.get("listo") else "NO LISTO: sin audio en español"}'
                  f' · Subtítulos es: {"sí" if i.get("subtitulos_espanol") else "no"}</span>'
                  f'<span class="tipo">{html.escape(str(i.get("ano") or ""))}'
                  f' · {html.escape(i.get("coleccion", ""))}</span></td>'
                  f'<td>{html.escape(i.get("coleccion", ""))}</td>'
                  f'<td>{html.escape(i.get("licencia", "verificar"))}</td>'
                  f'<td><div class="acciones"><a href="{buscar}">'
                  f'<button class="mini" type="button">Solicitar en Seerr'
                  f'</button></a></div></td></tr>')
    return pagina().replace(
        "<section class=\"card\"><h2>Diagnóstico",
        f'''<section class="card"><h2>Inventario del catálogo ({len(items)} ítems)</h2>
<form method="get" action="/inventario"><label>Buscar título o año</label>
<textarea name="q" style="min-height:52px" placeholder="Night of the Living Dead">{html.escape(q)}</textarea>
<div class="botones"><button type="submit">Buscar</button></div></form>
<div class="tabla"><table><thead><tr><th>Título</th><th>Fuente</th><th>Licencia</th><th>Acción</th></tr></thead>
<tbody>{filas}</tbody></table></div>
<p class="ayuda">Catálogo cosechado por API pública de Archive.org, con pausa entre llamadas. Exportar: <a href="/api/inventario">JSON</a>.</p></section>
<section class="card"><h2>Diagnóstico''', 1)


def pagina_descubrir(q="", decada="", estado="", fuente="",
                     tipo="", audio="", pagina_num=1, por_pagina=60):
    clave = ("descubrir", q, decada, estado, fuente, tipo, audio,
             pagina_num, por_pagina,
             _sig_archivos(CATALOGO, INVENTARIO, DISENO, DESCUBRIR,
                           CATALOGO_ES))
    return _pagina_cache(clave, lambda: _pagina_descubrir_sin_cache(
        q, decada, estado, fuente, tipo, audio, pagina_num, por_pagina))

def _pagina_descubrir_sin_cache(q="", decada="", estado="", fuente="",
                     tipo="", audio="", pagina_num=1, por_pagina=60):
    items = cargar_descubrir(q, decada, estado, fuente, tipo, audio)
    r = resumen_descubrir(items)
    catalogo = cargar_descubrir()
    decadas = sorted({(i["ano"] // 10) * 10
                      for i in catalogo
                      if isinstance(i.get("ano"), int)}, reverse=True)
    opc_dec = '<option value="">Todas las décadas</option>' + "".join(
        f'<option value="{d}"{" selected" if str(d) == str(decada) else ""}>'
        f'Años {d}</option>' for d in decadas)
    opc_est = "".join(
        f'<option value="{v}"{" selected" if v == estado else ""}>{t}</option>'
        for v, t in (("", "Todos"), ("listos", "Listos (verificados)"),
                     ("pendientes", "Pendientes de verificar")))
    opc_tipo = "".join(
        f'<option value="{v}"{" selected" if v == tipo else ""}>{t}</option>'
        for v, t in (("", "Películas y series"),
                     ("pelicula", "Películas"), ("serie", "Series"),
                     ("sin-clasificar", "Sin clasificar")))
    fuentes_catalogo = sorted({i.get("fuente", "") for i in catalogo
                               if i.get("fuente")})
    opc_fuente = '<option value="">Todas las fuentes</option>' + "".join(
        f'<option value="{html.escape(f, quote=True)}"'
        f'{" selected" if f == fuente else ""}>{html.escape(f)}</option>'
        for f in fuentes_catalogo)
    opc_audio = "".join(
        f'<option value="{v}"{" selected" if v == audio else ""}>{t}</option>'
        for v, t in (("", "Todo audio"),
                     ("latino", "Audio latino"),
                     ("castellano", "Audio castellano"),
                     ("generico", "Audio español genérico"),
                     ("sin-verificar", "Audio sin verificar")))
    total_paginas = max(1, (len(items) + por_pagina - 1) // por_pagina)
    pagina_num = min(max(1, pagina_num), total_paginas)
    ini = (pagina_num - 1) * por_pagina
    tarjetas = ""
    for i in items[ini:ini + por_pagina]:
        titulo = html.escape(str(i.get("titulo", "")))
        ano = i.get("ano") if isinstance(i.get("ano"), int) else "año sin dato"
        if i["solicitar_habilitado"]:
            boton = (f'<a href="{html.escape(i.get("seerr", ""), quote=True)}">'
                     '<button type="button">Solicitar en Seerr</button></a>')
            badge = '<span class="badge ok">LISTO</span>'
        else:
            boton = ('<button type="button" disabled '
                     f'title="{html.escape(i["motivo_no_listo"], quote=True)}">'
                     'Solicitar (pendiente verificar)</button>')
            badge = '<span class="badge off">NO LISTO</span>'
        tipo_txt = {"pelicula": "Película", "serie": "Serie",
                    "sin-clasificar": "Sin clasificar"}[i["tipo"]]
        audio_txt = {"latino": "latino", "castellano": "castellano",
                     "generico": "español genérico",
                     "sin-verificar": "sin verificar"}[i["audio_dialecto"]]
        tarjetas += (
            f'<article class="tarjeta"><h3>{titulo}</h3>'
            f'<div class="meta">{ano} · {tipo_txt} · '
            f'{html.escape(str(i.get("fuente", "")))}'
            f'<br>Audio: {audio_txt}'
            f'{" (pista verificada)" if i["audio_pista_verificada"] else " (metadata, pista sin verificar)"}'
            f'<br>Licencia declarada, derechos sin verificar</div>'
            f'<div>{badge}</div>'
            f'<div class="meta">{html.escape(i["motivo_no_listo"])}</div>'
            f'<div class="acciones">{boton}</div></article>')
    if not tarjetas:
        tarjetas = '<p class="ayuda">Sin resultados con esos filtros.</p>'
    seccion = (
        '<section class="card"><h2>Admin oculto · Catálogo backend en español '
        f'({r["mostrados"]} de {r["total_catalogo"]} títulos · '
        f'{r["fuentes_unicas"]} fuente(s) única(s))</h2>'
        '<p class="ayuda">Solo títulos que están en nuestras fuentes. '
        'Conteo honesto: títulos y rutas no son fuentes; la fuente única '
        'se cuenta por dominio raíz. «Solicitar» se habilita solo con '
        'derechos verificados y pista de audio en español verificada; '
        f'seleccionables en Seerr/CiverPlay: {r["seleccionables"]}, '
        f'descargables a disco: {r["descargables_disco"]}, '
        f'hoy habilitados: {r["solicitar_habilitado"]}, '
        f'pendientes: {r["pendientes"]}.</p>'
        '<form class="filtros" method="get" action="/descubrir">'
        '<div><label for="q">Buscar título (sin acentos también)</label>'
        f'<input id="q" type="search" name="q" value="{html.escape(q, quote=True)}" '
        'placeholder="Ej.: frankenstein, pelicula, albañiles"></div>'
        f'<div><label for="decada">Década</label><select id="decada" '
        f'name="decada">{opc_dec}</select></div>'
        f'<div><label for="estado">Estado</label><select id="estado" '
        f'name="estado">{opc_est}</select></div>'
        f'<div><label for="tipo">Tipo</label><select id="tipo" '
        f'name="tipo">{opc_tipo}</select></div>'
        f'<div><label for="fuente">Fuente</label><select id="fuente" '
        f'name="fuente">{opc_fuente}</select></div>'
        f'<div><label for="audio">Audio</label><select id="audio" '
        f'name="audio">{opc_audio}</select></div>'
        '<button type="submit">Buscar</button></form>'
        f'<p class="ayuda">Página {pagina_num} de {total_paginas} · {por_pagina} por página. '
        + (f'<a href="/descubrir?p={pagina_num - 1}">← Anterior</a> ' if pagina_num > 1 else '')
        + (f'<a href="/descubrir?p={pagina_num + 1}">Siguiente →</a>' if pagina_num < total_paginas else '')
        + f'</p><div class="tarjetas">{tarjetas}</div></section>')
    return pagina().replace(
        "<section class=\"card\"><h2>Diagnóstico",
        seccion + "<section class=\"card\"><h2>Diagnóstico", 1)

class Manejador(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    timeout = 30

    def _responder(self, cuerpo, tipo="text/html; charset=utf-8", codigo=200):
        if isinstance(cuerpo, str):
            cuerpo = cuerpo.encode()
        # gzip: la página admin baja de MBs a decenas de KB en móvil
        codificacion = None
        if len(cuerpo) > 1024 and "gzip" in self.headers.get(
                "Accept-Encoding", ""):
            cuerpo = gzip.compress(cuerpo, compresslevel=6)
            codificacion = "gzip"
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(cuerpo)))
        if codificacion:
            self.send_header("Content-Encoding", codificacion)
            self.send_header("Vary", "Accept-Encoding")
        if self.command == "GET" and codigo == 200:
            self.send_header("Cache-Control",
                             "public, max-age=30, stale-while-revalidate=120")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods",
                         "GET, POST, PUT, HEAD, OPTIONS")
        self.send_header("Access-Control-Allow-Headers",
                         "Content-Type, X-Admin-Token")
        self.end_headers()
        self.wfile.write(cuerpo)

    def _redirect303(self, destino="/?ok=1"):
        # PRG: tras POST de formulario, 303 a GET para que recargar
        # nunca pida "confirmar reenvío" (ERR_CACHE_MISS en móvil)
        self.send_response(303)
        self.send_header("Location", destino)
        self.send_header("Cache-Control", "no-store")
        self.end_headers()

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods",
                         "GET, POST, PUT, HEAD, OPTIONS")
        self.send_header("Access-Control-Allow-Headers",
                         "Content-Type, X-Admin-Token")
        self.end_headers()

    def do_GET(self):
        if self.path.startswith("/robots.txt"):
            self._responder(ROBOTS, "text/plain; charset=utf-8")
        elif self.path.startswith("/sitemap.xml"):
            self._responder(
                '<?xml version="1.0" encoding="UTF-8"?>'
                '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                '<url><loc>https://fuentes-hp.inea.mx/</loc></url></urlset>',
                "application/xml; charset=utf-8")
        elif self.path.startswith("/exportar.csv"):
            self._responder(exportar_csv(), "text/csv; charset=utf-8")
        elif self.path.startswith("/exportar.json"):
            self._responder(json.dumps(cargar(), ensure_ascii=False,
                                       indent=1), "application/json")
        elif self.path.startswith("/api/descubrir"):
            qs = parse_qs(urlparse(self.path).query)
            items = cargar_descubrir(qs.get("q", [""])[0],
                                     qs.get("decada", [""])[0],
                                     qs.get("estado", [""])[0],
                                     qs.get("fuente", [""])[0],
                                     qs.get("tipo", [""])[0],
                                     qs.get("audio", [""])[0])
            self._responder(json.dumps(
                {"items": items, "resumen": resumen_descubrir(items),
                 "sync": leer_json(SYNC, {})},
                ensure_ascii=False, indent=1), "application/json")
        elif self.path.startswith("/api/disponibilidad"):
            t = parse_qs(urlparse(self.path).query).get("titulo", [""])[0]
            self._responder(json.dumps(disponibilidad(t), ensure_ascii=False, indent=1), "application/json")
        elif self.path.startswith("/api/sync"):
            self._responder(json.dumps(leer_json(SYNC, {}), ensure_ascii=False), "application/json")
        elif self.path.startswith("/descubrir"):
            qs = parse_qs(urlparse(self.path).query)
            self._responder(pagina_descubrir(
                qs.get("q", [""])[0], qs.get("decada", [""])[0],
                qs.get("estado", [""])[0], qs.get("fuente", [""])[0],
                qs.get("tipo", [""])[0], qs.get("audio", [""])[0],
                pagina_num=int(qs.get("p", ["1"])[0] or 1)
                if (qs.get("p", ["1"])[0] or "1").isdigit() else 1))
        elif self.path.startswith("/api/inventario"):
            q = parse_qs(urlparse(self.path).query).get("q", [""])[0]
            items = cargar_inventario()
            if q:
                items = [i for i in items
                         if q.lower() in str(i.get("titulo", "")).lower()]
            self._responder(json.dumps({"items": items},
                                       ensure_ascii=False, indent=1),
                            "application/json")
        elif self.path.startswith("/inventario"):
            q = parse_qs(urlparse(self.path).query).get("q", [""])[0]
            self._responder(pagina_inventario(q))
        elif self.path.startswith("/api/admin/"):
            if not token_admin_ok(self.headers.get("X-Admin-Token", "")):
                self._responder(json.dumps({"error": "token admin requerido"}),
                                "application/json", 401)
            elif self.path.startswith("/api/admin/diagnostico"):
                self._responder(json.dumps(
                    {"diagnostico": diagnostico(),
                     "tests": correr_tests(), "regla_idioma": REGLA_IDIOMA},
                    ensure_ascii=False, indent=1), "application/json")
            elif self.path.startswith("/api/admin/inventario"):
                self._responder(json.dumps(
                    {"regla_idioma": REGLA_IDIOMA,
                     "items": cargar_inventario()},
                    ensure_ascii=False, indent=1), "application/json")
            elif self.path.startswith("/api/admin/solicitudes"):
                self._responder(json.dumps(
                    leer_json(SOLICITUDES, {"solicitudes": []}),
                    ensure_ascii=False, indent=1), "application/json")
            elif self.path.startswith("/api/admin/diseno"):
                self._responder(json.dumps(leer_json(DISENO, {}),
                                           ensure_ascii=False, indent=1),
                                "application/json")
            elif self.path.startswith("/api/admin/config"):
                self._responder(json.dumps(leer_json(CONFIG, {}),
                                           ensure_ascii=False, indent=1),
                                "application/json")
            elif self.path.startswith("/api/admin/codigo"):
                with open(os.path.abspath(__file__), encoding="utf-8") as fh:
                    codigo = fh.read()
                self._responder(json.dumps(
                    {"archivo": "tools/fuentes-legitimas-caja.py",
                     "bytes": len(codigo), "codigo": codigo},
                    ensure_ascii=False), "application/json")
            else:
                self._responder(json.dumps(
                    {"admin": True, "endpoints": [
                        "POST /api/admin/accion", "POST /api/admin/auto-sanar",
                        "GET /api/admin/diagnostico",
                        "POST /api/admin/fuentes",
                        "GET /api/admin/inventario",
                        "POST /api/admin/inventario/idioma",
                        "POST /api/admin/solicitar",
                        "GET /api/admin/solicitudes",
                        "GET|PUT /api/admin/diseno", "GET|PUT /api/admin/config",
                        "GET|PUT /api/admin/codigo"]},
                    ensure_ascii=False, indent=1), "application/json")
        elif self.path.startswith("/api/openapi.json"):
            self._responder(json.dumps(OPENAPI, ensure_ascii=False,
                                       indent=1), "application/json")
        elif self.path.startswith("/api/categorias"):
            self._responder(json.dumps(
                {"categorias": diagnostico()["categorias"]},
                ensure_ascii=False, indent=1), "application/json")
        elif self.path.startswith("/api/fuentes"):
            cat = parse_qs(urlparse(self.path).query).get("cat", [""])[0]
            fuentes = diagnostico()["fuentes"]
            if cat:
                fuentes = [f for f in fuentes
                           if f.get("categoria") == cat]
            grupos = agrupar(fuentes)
            self._responder(json.dumps(
                {"fuentes_unicas": len(grupos),
                 "rutas_total": len(fuentes),
                 "grupos": [{k: v for k, v in g.items() if k != "rutas"}
                            | {"rutas": [r["url"] for r in g["rutas"]]}
                            for g in grupos],
                 "fuentes": fuentes},
                ensure_ascii=False, indent=1), "application/json")
        elif self.path.startswith("/api/tests"):
            self._responder(json.dumps(correr_tests(), ensure_ascii=False, indent=1), "application/json")
        elif self.path.startswith("/ayuda-cicd"):
            self._responder(PAGINA_AYUDA_CICD)
        elif self.path.startswith("/api/docs"):
            self._responder(PAGINA_API_DOCS)
        elif self.path.startswith("/api/"):
            self._responder(json.dumps(diagnostico(), ensure_ascii=False,
                                       indent=1), "application/json")
        else:
            qs = parse_qs(urlparse(self.path).query)
            cat = qs.get("cat", [""])[0]
            p = qs.get("p", ["1"])[0] or "1"
            self._responder(pagina(cat=cat,
                                   pagina_num=int(p) if p.isdigit() else 1))

    def do_HEAD(self):
        # rastreadores/IA usan HEAD: responder como GET sin cuerpo
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        crudo_total = self.rfile.read(n).decode("utf-8", "replace")
        datos = parse_qs(crudo_total)
        if self.path.startswith("/api/admin/"):
            if not token_admin_ok(self.headers.get("X-Admin-Token", "")):
                self._responder(json.dumps({"error": "token admin requerido"}),
                                "application/json", 401)
                return
            try:
                obj = json.loads(crudo_total or "{}")
            except Exception:
                obj = {}
            if self.path.startswith("/api/admin/fuentes"):
                urls = obj.get("urls") or [obj.get("url", "")]
                res = {"resultados": procesar_lineas(
                    [u for u in urls if u])}
            elif self.path.startswith("/api/admin/inventario/idioma"):
                datos_idioma = leer_json(IDIOMA, {"items": []})
                marca = {"titulo": obj.get("titulo", ""),
                         "audio_idioma": obj.get("audio_idioma",
                                                 "sin-verificar"),
                         "audio_espanol": bool(obj.get("audio_espanol")),
                         "subtitulos_espanol": bool(
                             obj.get("subtitulos_espanol"))}
                marca["listo"] = marca["audio_espanol"]
                marca["estado"] = ("listo" if marca["listo"] else
                                   "NO LISTO: sin audio en español")
                datos_idioma["items"] = [
                    m for m in datos_idioma.get("items", [])
                    if m.get("titulo", "").lower()
                    != marca["titulo"].lower()] + [marca]
                datos_idioma["regla"] = REGLA_IDIOMA
                guardar_json(IDIOMA, datos_idioma)
                res = marca
            elif self.path.startswith("/api/admin/solicitar"):
                titulo = str(obj.get("titulo", "")).strip()
                datos_sol = leer_json(SOLICITUDES, {"solicitudes": []})
                sol = {"titulo": titulo, "tipo": obj.get("tipo", "pelicula"),
                       "ano": obj.get("ano"), "estado": "registrada",
                       "audio_espanol_obligatorio": True,
                       "enlace_seerr": "https://jellyseerr-hp.inea.mx"
                       "/search?query=" + urllib.request.quote(titulo),
                       "creada": ahora()}
                datos_sol["solicitudes"] = (
                    datos_sol.get("solicitudes", []) + [sol])[-500:]
                guardar_json(SOLICITUDES, datos_sol)
                res = sol
            elif self.path.startswith("/api/admin/accion"):
                res = accion(obj.get("url", ""), obj.get("verbo", ""))
            elif self.path.startswith("/api/admin/auto-sanar"):
                res = {"resultados": auto_sanar()}
            elif self.path.startswith("/api/admin/diagnostico"):
                self._responder(json.dumps(
                    {"diagnostico": diagnostico(),
                     "tests": correr_tests(), "regla_idioma": REGLA_IDIOMA},
                    ensure_ascii=False, indent=1), "application/json")
            elif self.path.startswith("/api/admin/inventario"):
                self._responder(json.dumps(
                    {"regla_idioma": REGLA_IDIOMA,
                     "items": cargar_inventario()},
                    ensure_ascii=False, indent=1), "application/json")
            elif self.path.startswith("/api/admin/solicitudes"):
                self._responder(json.dumps(
                    leer_json(SOLICITUDES, {"solicitudes": []}),
                    ensure_ascii=False, indent=1), "application/json")
            elif self.path.startswith("/api/admin/diseno"):
                guardar_json(DISENO, obj)
                res = {"diseno": obj, "estado": "guardado"}
            elif self.path.startswith("/api/admin/config"):
                guardar_json(CONFIG, obj)
                res = {"config": obj, "estado": "guardado"}
            elif self.path.startswith("/api/admin/codigo"):
                nuevo = obj.get("codigo", "")
                compile(nuevo, "fuentes-legitimas-caja.py", "exec")
                ruta = os.path.abspath(__file__)
                with open(ruta + ".bak-api", "w", encoding="utf-8") as fh:
                    fh.write(open(ruta, encoding="utf-8").read())
                with open(ruta, "w", encoding="utf-8") as fh:
                    fh.write(nuevo)
                res = {"estado": "codigo_guardado_con_respaldo",
                       "bytes": len(nuevo),
                       "nota": "reiniciar servicio para aplicar"}
            else:
                res = {"error": "endpoint admin desconocido"}
            self._responder(json.dumps(res, ensure_ascii=False, indent=1),
                            "application/json")
            return
        elif self.path.startswith("/api/fuentes"):
            crudo = datos.get("lista", [""])[0]
            if not crudo:
                try:
                    obj = json.loads(crudo_total)
                    urls = obj.get("urls") or [obj.get("url", "")]
                    crudo = "\n".join(urls)
                except Exception:
                    crudo = crudo_total
            res = procesar_lineas(crudo.splitlines())
            self._responder(json.dumps({"resultados": res},
                                       ensure_ascii=False, indent=1),
                            "application/json")
            return
        elif self.path.startswith("/auto-sanar"):
            res = auto_sanar()
        elif self.path.startswith("/accion"):
            res = accion(datos.get("url", [""])[0],
                         datos.get("verbo", [""])[0])
        elif self.path.startswith("/verificar"):
            for f in cargar()["fuentes"]:
                salud = verificar_http(f["url"])
                accion_salud = salud
                d = cargar()
                for g in d["fuentes"]:
                    if g["url"] == f["url"]:
                        g.update({"activo": accion_salud["activo"],
                                  "http": accion_salud.get("http"),
                                  "error": accion_salud.get("error"),
                                  "verificada": ahora()})
                        g["no_contemplar"] = \
                            g.get("estado", "activa") != "activa" or \
                            g["activo"] is False
                guardar(d)
            res = diagnostico()
        else:
            lista = datos.get("lista", [""])[0]
            res = procesar_lineas(lista.splitlines())
        # Formularios HTML: siempre PRG 303 -> GET (sin ERR_CACHE_MISS)
        self._redirect303("/?ok=1")

    def do_PUT(self):
        self.do_POST()

    def log_message(self, *a):
        pass


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("servir")
    s.add_argument("--puerto", type=int, default=18798)
    s.add_argument("--host", default="127.0.0.1")
    a = sub.add_parser("agregar")
    a.add_argument("archivo", help="archivo con lista, o - para stdin")
    a.add_argument("--sin-verificar", action="store_true")
    sub.add_parser("listar")
    sub.add_parser("verificar")
    sub.add_parser("diagnostico")
    sub.add_parser("auto-sanar")
    sub.add_parser("tests")
    sub.add_parser("exportar-csv")
    for verbo in ("activar", "desactivar", "archivar", "quitar"):
        p = sub.add_parser(verbo)
        p.add_argument("url")
    args = ap.parse_args()

    if args.cmd == "servir":
        print(f"Caja en http://{args.host}:{args.puerto}/ (Ctrl+C)")
        servidor = ThreadingHTTPServer((args.host, args.puerto), Manejador)
        servidor.daemon_threads = True
        servidor.request_queue_size = 128
        servidor.serve_forever()
    elif args.cmd in ("activar", "desactivar", "archivar", "quitar"):
        print(json.dumps(accion(args.url, args.cmd), ensure_ascii=False))
    elif args.cmd == "tests":
        print(json.dumps(correr_tests(), ensure_ascii=False, indent=1))
    elif args.cmd == "auto-sanar":
        print(json.dumps(auto_sanar(), ensure_ascii=False, indent=1))
    elif args.cmd == "exportar-csv":
        print(exportar_csv())
    elif args.cmd == "diagnostico":
        print(json.dumps(diagnostico(), ensure_ascii=False, indent=1))
    elif args.cmd == "agregar":
        texto = sys.stdin.read() if args.archivo == "-" else \
            open(args.archivo, encoding="utf-8").read()
        res = procesar_lineas(texto.splitlines(),
                              verificar=not args.sin_verificar)
        print(json.dumps(res, ensure_ascii=False, indent=1))
    elif args.cmd == "listar":
        print(json.dumps(cargar(), ensure_ascii=False, indent=1))
    elif args.cmd == "verificar":
        datos = cargar()
        for f in datos["fuentes"]:
            salud = verificar_http(f["url"])
            f.update({"activo": salud["activo"], "http": salud.get("http"),
                      "error": salud.get("error"),
                      "no_contemplar": salud["activo"] is False,
                      "verificada": ahora()})
            print(f"{'ACTIVA ' if f['activo'] else 'INACTIVA'} "
                  f"{f['url']} http={f['http']}")
        guardar(datos)


if __name__ == "__main__":
    main()
