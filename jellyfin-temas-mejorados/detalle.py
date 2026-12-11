#!/usr/bin/env python3
"""detalle.py — detalle de película antes/después, desktop/mobile/TV.

Navega desde home clicando una tarjeta real (la ruta directa salía
negra), captura detalle base y con el fork Netflin mejorado.
Uso en Lenovo: python detalle.py --auth-db D:\\civer_media\\data\\data\\jellyfin.db
"""
import argparse
import os
import sys
import time

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BASE, "..", "jellyfin-capturas"))
from capturar import api, autenticar, esperar_render, enmascarar  # noqa: E402

RES = [("desktop-1920", 1920, 1080, 1, False, None),
       ("mobile-390", 390, 844, 3, True, None),
       ("tv-1920", 1920, 1080, 1, False,
        "Mozilla/5.0 (SMART-TV; Linux; Tizen 6.0) AppleWebKit/537.36")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", default="http://127.0.0.1:8096")
    ap.add_argument("--auth-db", required=True)
    ap.add_argument("--tema", default="netflin")
    args = ap.parse_args()
    sesion = autenticar(args.base_url, args.auth_db)
    css = open(os.path.join(BASE, args.tema, "tema.css"),
               encoding="utf-8").read()
    salida = os.path.join(BASE, "comparativa")
    os.makedirs(salida, exist_ok=True)

    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        nav = pw.chromium.launch(headless=True)
        for res_id, ancho, alto, dpr, touch, ua in RES:
            ctx = nav.new_context(viewport={"width": ancho, "height": alto},
                                  device_scale_factor=dpr, has_touch=touch,
                                  is_mobile=touch, user_agent=ua)
            page = ctx.new_page()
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
            esperar_render(page, ".homeSectionsContainer .card")
            # película real por API y ruta de detalle con serverId
            items = api(args.base_url,
                        f"/Users/{sesion['user_id']}/Items?IncludeItemTypes=Movie"
                        "&Recursive=true&Limit=1&SortBy=DateCreated&SortOrder=Descending",
                        token=sesion["token"])
            item = items["Items"][0]
            info = api(args.base_url, "/System/Info/Public")
            page.goto(args.base_url +
                      f"/web/#/details?id={item['Id']}&serverId={info['Id']}",
                      wait_until="domcontentloaded", timeout=60000)
            esperar_render(page, ".mainDetailButtons .btnPlay, .btnPlay")
            page.wait_for_timeout(2500)
            for variante, estilo in [("antes", None), ("despues", css)]:
                t0 = time.time()
                if estilo:
                    page.add_style_tag(content=estilo)
                    page.wait_for_timeout(1500)
                enmascarar(page)
                ruta = os.path.join(
                    salida, f"detalle__{variante}__{res_id}.png")
                page.screenshot(path=ruta)
                print("OK detalle", variante, res_id,
                      os.path.getsize(ruta), "B",
                      int((time.time() - t0) * 1000), "ms", page.url,
                      flush=True)
            ctx.close()
        nav.close()
    print("DETALLE COMPLETO")


if __name__ == "__main__":
    main()
