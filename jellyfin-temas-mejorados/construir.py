#!/usr/bin/env python3
"""construir.py — forks mejorados propios de los temas Jellyfin.

Por cada tema: descarga su CSS y resuelve la cadena de @import
recursivamente, lo deja en UN archivo local (cero CDN, cero peticiones
encadenadas), y añade nuestra capa UX (foco visible, táctil móvil,
contraste, blur caro reducido en pantallas chicas). Licencia y
atribución del autor original se conservan en la cabecera.

Uso (en Lenovo): python construir.py [--temas ultrachromic,netfin]
Salida: <tema>/tema.css + <tema>/ORIGEN.md + medicion.json
"""
import argparse
import json
import os
import re
import time
import urllib.request
from datetime import datetime

BASE = os.path.dirname(os.path.abspath(__file__))
CATALOGO = os.path.join(BASE, "..", "jellyfin-personalizacion", "catalogo.json")
TEMAS_DEFECTO = ["ultrachromic", "monochromic", "elegantfin",
                 "netfin", "netflin", "jellyflix-prayag17"]

CAPA_UX = """
/* ===== Capa UX CiverPlay (mejoras propias, 2026-12-11) ===== */
/* Foco visible para teclado y control de TV */
:focus-visible { outline: 3px solid #e8b33d !important; outline-offset: 2px; }
.card:focus-visible, .emby-button:focus-visible { border-radius: 8px; }
/* Estados claros */
.card:hover .cardBox { transform: translateY(-2px); }
.cardBox { transition: transform .15s ease; }
/* Táctil móvil: objetivos mínimos 44px */
@media (max-width: 700px) {
  .emby-button, .headerButton, .navMenuOption { min-height: 44px; }
  .cardText { font-size: .95em; line-height: 1.35; }
  /* blur caro fuera en móvil: mismo look, menos GPU */
  .backgroundContainer, .backdropContainer { filter: none !important; }
  * { backdrop-filter: none !important; -webkit-backdrop-filter: none !important; }
}
/* Legibilidad: texto secundario con contraste suficiente */
.cardText-secondary, .itemMiscInfo, .overview { color: #d7d7d7 !important; }
/* Menos movimiento si el usuario lo pide */
@media (prefers-reduced-motion: reduce) {
  * { animation: none !important; transition: none !important; }
}
/* Detalle estilo Netflix (orden Rubén 2026-12-11 12:07): Play GRANDE
   blanco con texto, protagonista y primero; familia sin explicación */
.mainDetailButtons { display: flex; flex-wrap: wrap; gap: .6em; align-items: center; }
.mainDetailButtons .btnPlay, .mainDetailButtons .btnResume {
  background: #fff !important; color: #000 !important;
  font-size: 1.35em !important; font-weight: 700;
  padding: .55em 1.5em !important; border-radius: 6px !important;
  min-height: 56px; order: -1;
}
.mainDetailButtons .btnPlay::after { content: " Reproducir"; }
.mainDetailButtons .btnResume::after { content: " Reanudar"; }
.mainDetailButtons .btnPlay .material-icons,
.mainDetailButtons .btnResume .material-icons { font-size: 1.5em; }
.mainDetailButtons .emby-button:not(.btnPlay):not(.btnResume) {
  background: rgba(109,109,110,.7) !important; color: #fff !important;
  border-radius: 6px !important; min-height: 48px; padding: .4em 1.1em !important;
}
.detailPageContent .itemName, .detailLogo { font-size: 2.6em; }
.detailPageContent .overview { font-size: 1.1em; line-height: 1.5; max-width: 42em; }
@media (max-width: 700px) {
  .mainDetailButtons .btnPlay, .mainDetailButtons .btnResume {
    width: 100%; justify-content: center; font-size: 1.5em !important;
  }
}
/* OSD del reproductor: controles grandes y legibles */
.videoOsdBottom .emby-button { min-width: 48px; min-height: 48px; }
"""


def descargar(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=30) as r:
        datos = r.read().decode("utf-8", "replace")
    return datos, int((time.time() - t0) * 1000)


def resolver(url, vistos, registro, profundidad=0):
    """Devuelve CSS con @import resueltos en línea."""
    if url in vistos or profundidad > 6:
        return ""
    vistos.add(url)
    css, ms = descargar(url)
    registro.append({"url": url, "bytes": len(css.encode()), "ms": ms})
    def reemplazo(m):
        destino = m.group(1) or m.group(2)
        if destino.startswith("//"):
            destino = "https:" + destino
        elif not destino.startswith("http"):
            destino = urllib.request.urljoin(url, destino)
        return resolver(destino, vistos, registro, profundidad + 1)
    patron = re.compile(r"@import\s+(?:url\(\s*['\"]?([^'\")]+)['\"]?\s*\)|['\"]([^'\"]+)['\"])\s*;?")
    return patron.sub(reemplazo, css)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--temas", default=",".join(TEMAS_DEFECTO))
    args = ap.parse_args()
    db = json.load(open(CATALOGO, encoding="utf-8"))
    por_id = {e["id"]: e for e in db["entradas"]}
    medicion = {}
    for tema_id in args.temas.split(","):
        e = por_id[tema_id]
        m = re.search(r"url\(['\"]?(https?://[^'\")]+)", e["css_import"])
        url = m.group(1)
        registro = []
        t0 = time.time()
        try:
            css = resolver(url, set(), registro)
        except Exception as ex:
            medicion[tema_id] = {"error": f"{type(ex).__name__}: {ex}",
                                 "url": url}
            print(tema_id, "ERROR", ex, flush=True)
            continue
        ms_cadena = int((time.time() - t0) * 1000)
        cabecera = (
            f"/* {e['nombre']} — fork mejorado CiverPlay\n"
            f" * Autor original: {e.get('autor') or 'ver repo'} | "
            f"Licencia: {e.get('licencia') or 'ver repo'} | "
            f"Repo: {e.get('repo_github')}\n"
            f" * Origen CSS: {url}\n"
            f" * Cambios nuestros: cadena @import resuelta en un solo "
            f"archivo local (sin CDN), capa UX CiverPlay al final.\n"
            f" * Generado: {datetime.now().isoformat(timespec='seconds')} */\n")
        final = cabecera + css + CAPA_UX
        carpeta = os.path.join(BASE, tema_id)
        os.makedirs(carpeta, exist_ok=True)
        open(os.path.join(carpeta, "tema.css"), "w", encoding="utf-8").write(final)
        open(os.path.join(carpeta, "ORIGEN.md"), "w", encoding="utf-8").write(
            f"# {e['nombre']} — fork mejorado\n\n"
            f"- Autor original: {e.get('autor')}\n- Licencia: {e.get('licencia')}\n"
            f"- Repo upstream: {e.get('repo_github')}\n- CSS origen: {url}\n"
            f"- Sincronizar upstream: re-correr `construir.py --temas {tema_id}`; "
            f"nuestra capa UX vive al final de tema.css y se reaplica sola.\n")
        medicion[tema_id] = {
            "peticiones_cadena": len(registro),
            "bytes_cadena": sum(r["bytes"] for r in registro),
            "ms_descarga_cadena": ms_cadena,
            "bytes_mejorado": len(final.encode()),
            "peticiones_mejorado": 1,
            "archivos": registro}
        print(tema_id, medicion[tema_id]["peticiones_cadena"], "peticiones -> 1 |",
              medicion[tema_id]["bytes_cadena"], "B cadena |",
              medicion[tema_id]["bytes_mejorado"], "B mejorado |",
              ms_cadena, "ms cadena", flush=True)
    json.dump(medicion, open(os.path.join(BASE, "medicion.json"), "w",
                             encoding="utf-8"), ensure_ascii=False, indent=1)
    ok=[k for k,v in medicion.items() if "error" not in v]
    print("CONSTRUIDOS", len(ok), "ERRORES", len(medicion)-len(ok))


if __name__ == "__main__":
    main()
