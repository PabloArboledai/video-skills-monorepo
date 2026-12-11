#!/usr/bin/env python3
"""galeria-estilos.py — todos los estilos, misma pantalla, una sesión.

Para que Rubén compare y elija: por cada estilo con @import verificado
en la base (más la base CiverPlay), captura login y home en desktop y
mobile inyectando el CSS en el navegador (no toca el servidor).
Cada estilo deja su corrida con manifiesto; galeria.py arma las hojas.

Uso (en Lenovo):
  python galeria-estilos.py --auth-db D:\\civer_media\\data\\data\\jellyfin.db
  python galeria-estilos.py --auth-db ... --estilos ultrachromic,netfin
"""
import argparse
import hashlib
import json
import os
import sys
import time
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from capturar import api, autenticar, esperar_render, enmascarar, BASE

CATALOGO = os.path.join(BASE, "..", "jellyfin-personalizacion", "catalogo.json")
RESOLUCIONES = [("desktop-1920", 1920, 1080, 1, False),
                ("mobile-390", 390, 844, 3, True)]


def guardar(page, carpeta, pantalla, resolucion):
    ruta = os.path.join(carpeta, f"{pantalla}__{resolucion}.png")
    t0 = time.time()
    page.screenshot(path=ruta)
    datos = open(ruta, "rb").read()
    return {"archivo": os.path.basename(ruta), "pantalla": pantalla,
            "resolucion": resolucion, "estado": "ok",
            "sha256": hashlib.sha256(datos).hexdigest(),
            "bytes": len(datos), "url_final": page.url,
            "ms_total": int((time.time() - t0) * 1000)}


def ya_existe(estilo_id, pantalla, resolucion):
    import glob
    patron = os.path.join(BASE, "evidencia",
                          f"*-galeria-{estilo_id or 'base'}",
                          f"{pantalla}__{resolucion}.png")
    return bool(glob.glob(patron))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", default="http://127.0.0.1:8096")
    ap.add_argument("--auth-db", required=True)
    ap.add_argument("--estilos", default="todos")
    args = ap.parse_args()

    db = json.load(open(CATALOGO, encoding="utf-8"))
    estilos = [{"id": None, "nombre": "Base CiverPlay", "css_import": None}]
    estilos += [e for e in db["entradas"] if e["css_import"]]
    if args.estilos != "todos":
        ids = set(args.estilos.split(","))
        estilos = [e for e in estilos if e["id"] in ids or e["id"] is None]
    print(f"{len(estilos)} estilos a capturar", flush=True)

    info = api(args.base_url, "/System/Info/Public")
    sesion = autenticar(args.base_url, args.auth_db)
    marca = datetime.now().strftime("%Y-%m-%d-%H%M%S")

    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        navegador = pw.chromium.launch(headless=True)
        for res_id, ancho, alto, dpr, touch in RESOLUCIONES:
            ctx = navegador.new_context(
                viewport={"width": ancho, "height": alto},
                device_scale_factor=dpr, has_touch=touch, is_mobile=touch)
            page = ctx.new_page()
            # --- login por estilo (sin sesión) ---
            for e in estilos:
                if ya_existe(e["id"], "login", res_id):
                    print("salta login", e["nombre"], res_id, flush=True)
                    continue
                carpeta = os.path.join(
                    BASE, "evidencia",
                    f"{marca}-galeria-{e['id'] or 'base'}")
                os.makedirs(carpeta, exist_ok=True)
                page.goto(args.base_url + "/web/#/login",
                          wait_until="domcontentloaded", timeout=60000)
                esperar_render(page, "form, .card")
                if e["css_import"]:
                    page.add_style_tag(content=e["css_import"])
                    page.wait_for_timeout(1500)
                enmascarar(page)
                reg = guardar(page, carpeta, "login", res_id)
                print("OK login", e["nombre"], res_id, reg["bytes"], flush=True)
                manifiesto = {
                    "corrida": os.path.basename(carpeta), "fecha": marca,
                    "jellyfin_version": info.get("Version"),
                    "servidor": info.get("ServerName"),
                    "base_url": args.base_url,
                    "skin": {"id": e["id"], "nombre": e["nombre"],
                             "modo": "css-inyectado-navegador" if e["id"] else None},
                    "autenticado": True, "capturas": [reg], "ms_corrida": 0}
                mf = os.path.join(carpeta, "manifiesto.json")
                if os.path.isfile(mf):
                    previo = json.load(open(mf, encoding="utf-8"))
                    manifiesto["capturas"] = previo["capturas"] + [reg]
                json.dump(manifiesto, open(mf, "w", encoding="utf-8"),
                          ensure_ascii=False, indent=1)
            # --- login UI una vez, home por estilo ---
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
            for e in estilos:
                if ya_existe(e["id"], "home", res_id):
                    print("salta home", e["nombre"], res_id, flush=True)
                    continue
                carpeta = os.path.join(
                    BASE, "evidencia",
                    f"{marca}-galeria-{e['id'] or 'base'}")
                os.makedirs(carpeta, exist_ok=True)
                page.goto(args.base_url + "/web/#/home",
                          wait_until="domcontentloaded", timeout=60000)
                esperar_render(page, ".homeSectionsContainer .card, .sectionTitle")
                if e["css_import"]:
                    page.add_style_tag(content=e["css_import"])
                    page.wait_for_timeout(1500)
                enmascarar(page)
                reg = guardar(page, carpeta, "home", res_id)
                print("OK home", e["nombre"], res_id, reg["bytes"], flush=True)
                mf = os.path.join(carpeta, "manifiesto.json")
                if os.path.isfile(mf):
                    manifiesto = json.load(open(mf, encoding="utf-8"))
                else:
                    manifiesto = {
                        "corrida": os.path.basename(carpeta), "fecha": marca,
                        "jellyfin_version": info.get("Version"),
                        "servidor": info.get("ServerName"),
                        "base_url": args.base_url,
                        "skin": {"id": e["id"], "nombre": e["nombre"],
                                 "modo": "css-inyectado-navegador" if e["id"] else None},
                        "autenticado": True, "capturas": [], "ms_corrida": 0}
                manifiesto["capturas"].append(reg)
                json.dump(manifiesto, open(mf, "w", encoding="utf-8"),
                          ensure_ascii=False, indent=1)
            ctx.close()
        navegador.close()
    print("GALERIA DE ESTILOS COMPLETA", marca)


if __name__ == "__main__":
    main()
