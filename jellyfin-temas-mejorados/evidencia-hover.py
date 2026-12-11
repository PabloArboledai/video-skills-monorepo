#!/usr/bin/env python3
"""evidencia-hover.py — hover sobre portada, fragmento reproduciéndose."""
import argparse
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BASE, "..", "jellyfin-capturas"))
from capturar import api, autenticar, esperar_render, enmascarar  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--base-url", default="http://127.0.0.1:8096")
ap.add_argument("--auth-db", required=True)
args = ap.parse_args()
sesion = autenticar(args.base_url, args.auth_db)

from playwright.sync_api import sync_playwright  # noqa: E402
with sync_playwright() as pw:
    nav = pw.chromium.launch(headless=True)
    ctx = nav.new_context(viewport={"width": 1920, "height": 1080})
    page = ctx.new_page()
    page.goto(args.base_url + "/web/#/login", wait_until="domcontentloaded")
    esperar_render(page, "input[type='password'], .card, form")
    boton = page.locator("button:has-text('manual'), button:has-text('Manual')")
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
    page.wait_for_timeout(3000)
    vistas = api(args.base_url, f"/Users/{sesion['user_id']}/Views",
                 token=sesion["token"])["Items"]
    pelis = next(v for v in vistas if v.get("CollectionType") == "movies")
    info = api(args.base_url, "/System/Info/Public")
    page.goto(args.base_url +
              f"/web/#/list?parentId={pelis['Id']}&serverId={info['Id']}",
              wait_until="domcontentloaded", timeout=60000)
    esperar_render(page, ".card .cardImageContainer")
    page.wait_for_timeout(8000)
    print("url:", page.url)
    print("tarjetas totales:", page.evaluate(
        "() => document.querySelectorAll('.card').length"))
    page.screenshot(path=os.path.join(BASE, "evidencia-preview",
                                      "hover-antes.png"))
    print("tarjetas visibles:", page.evaluate(
        "() => [...document.querySelectorAll('.card .cardImageContainer')]"
        ".filter(c => c.offsetParent).length"))
    page.on("console", lambda m: print("CONSOLE", m.type, m.text[:200]))
    print("atributos tarjetas:", page.evaluate(
        "() => [...document.querySelectorAll('.card')].slice(0, 20)"
        ".map(c => c.className + '|' + (c.dataset.type || '') + '|' +"
        " (c.dataset.id || '').slice(0, 8))"))
    for indice in [0, 2, 4]:
        caja = page.evaluate(
            "(i) => { const cs = [...document.querySelectorAll("
            "'.card .cardImageContainer')].filter("
            "c => c.offsetParent && c.getBoundingClientRect().top > 80);"
            " const r = cs[i].getBoundingClientRect();"
            " return {x: r.x + r.width / 2, y: r.y + r.height / 2}; }",
            indice)
        print("hover en", caja)
        page.mouse.move(caja["x"], caja["y"])
        page.wait_for_timeout(8000)
        hay = page.evaluate(
            "() => document.querySelectorAll('video').length")
        print("tarjeta", indice, "videos:", hay, flush=True)
        if hay:
            break
    estado = page.evaluate(
        """() => [...document.querySelectorAll('video')].map(v => ({
            paused: v.paused, currentTime: v.currentTime,
            readyState: v.readyState, src: (v.currentSrc || '').slice(0, 80),
            w: v.videoWidth, h: v.videoHeight }))""")
    print("videos en pagina:", estado)
    enmascarar(page)
    ruta = os.path.join(BASE, "evidencia-preview", "hover-desktop.png")
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    page.screenshot(path=ruta)
    print("captura:", ruta, os.path.getsize(ruta))
    ctx.close()
    nav.close()
