#!/usr/bin/env python3
"""comparar.py — original vs mejorado, lado a lado, con tiempos.

Captura home y login (desktop+mobile) con el tema original (@import
CDN) y con nuestro fork mejorado (archivo local), mide ms hasta
tarjetas visibles y arma la hoja comparativa.

Uso (en Lenovo): python comparar.py --auth-db D:\\civer_media\\data\\data\\jellyfin.db
"""
import argparse
import json
import os
import sys
import time

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BASE, "..", "jellyfin-capturas"))
from capturar import autenticar, esperar_render, enmascarar  # noqa: E402

CATALOGO = os.path.join(BASE, "..", "jellyfin-personalizacion", "catalogo.json")
TEMAS = ["ultrachromic", "monochromic", "elegantfin",
         "netfin", "netflin", "jellyflix-prayag17"]
RES = [("desktop-1920", 1920, 1080, 1, False),
       ("mobile-390", 390, 844, 3, True)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", default="http://127.0.0.1:8096")
    ap.add_argument("--auth-db", required=True)
    args = ap.parse_args()
    db = json.load(open(CATALOGO, encoding="utf-8"))
    por_id = {e["id"]: e for e in db["entradas"]}
    sesion = autenticar(args.base_url, args.auth_db)
    salida = os.path.join(BASE, "comparativa")
    os.makedirs(salida, exist_ok=True)
    tiempos = {}

    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        nav = pw.chromium.launch(headless=True)
        for res_id, ancho, alto, dpr, touch in RES:
            ctx = nav.new_context(viewport={"width": ancho, "height": alto},
                                  device_scale_factor=dpr, has_touch=touch,
                                  is_mobile=touch)
            page = ctx.new_page()
            # login UI una vez
            page.goto(args.base_url + "/web/#/login",
                      wait_until="domcontentloaded")
            esperar_render(page, "input[type='password'], .card, form")
            boton = page.locator(
                "button:has-text('manual'), button:has-text('Manual')")
            if boton.count() and boton.first.is_visible():
                boton.first.click()
                page.wait_for_timeout(800)
            page.locator("input[name='username'], input#txtManualName, "
                         "input[type='text']").first.fill(sesion["username"])
            clave = page.locator("input[type='password']").first
            clave.fill(sesion["password"])
            clave.press("Enter")
            try:
                page.wait_for_url("**#/home**", timeout=30000)
            except Exception:
                page.wait_for_timeout(3000)
            for tema in TEMAS:
                e = por_id[tema]
                mejorado = open(os.path.join(BASE, tema, "tema.css"),
                                encoding="utf-8").read()
                for variante, css in [("original", e["css_import"]),
                                      ("mejorado", mejorado)]:
                    t0 = time.time()
                    page.goto(args.base_url + "/web/#/home",
                              wait_until="domcontentloaded", timeout=60000)
                    esperar_render(page, ".homeSectionsContainer .card")
                    page.add_style_tag(content=css)
                    page.wait_for_timeout(1500)
                    ms = int((time.time() - t0) * 1000)
                    enmascarar(page)
                    page.screenshot(path=os.path.join(
                        salida, f"{tema}__{variante}__home__{res_id}.png"))
                    tiempos.setdefault(tema, {})[f"{variante}-{res_id}"] = ms
                    print("OK", tema, variante, res_id, ms, "ms", flush=True)
            ctx.close()
        nav.close()
    json.dump(tiempos, open(os.path.join(BASE, "tiempos.json"), "w",
                            encoding="utf-8"), indent=1)
    print("COMPARATIVA COMPLETA")


if __name__ == "__main__":
    main()
