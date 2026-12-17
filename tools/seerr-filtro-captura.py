#!/usr/bin/env python3
"""Captura evidencia del Descubrir filtrado de Seerr (corre en HP One).
Login Admin por API (credencial solo por ruta), cookies al navegador,
capturas desktop+movil de home/discover/busqueda en el dominio publico.
Salida: ~/seerr-filtro-capturas/"""
import http.cookiejar
import json
import os
import time
import urllib.request

from playwright.sync_api import sync_playwright

BASE = "https://jellyseerr-hp.inea.mx"
SALIDA = os.path.expanduser("~/seerr-filtro-capturas")
os.makedirs(SALIDA, exist_ok=True)
ruta = os.path.expanduser("~/.config/plataformas-hp/credenciales.txt")
clave = [l.strip().split("=", 1)[1] for l in open(ruta)
         if l.startswith("contrasena=")][0]
jar = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
req = urllib.request.Request(
    "http://127.0.0.1:5056/api/v1/auth/local",
    data=json.dumps({"email": "capturas", "password": clave}).encode(),
    headers={"Content-Type": "application/json"}, method="POST")
with op.open(req, timeout=60) as r:
    print("login via filtro 5056:", r.status)
cookies = [{"name": c.name, "value": c.value,
            "domain": "jellyseerr-hp.inea.mx", "path": "/"} for c in jar]
print("cookies:", [c["name"] for c in cookies])

PANTALLAS = [("01-home-descubrir", "/"),
             ("02-descubrir-peliculas", "/discover/movies"),
             ("04-busqueda-no-disponible", "/search?query=Vengadores%20Doomsday")]
indice = []
with sync_playwright() as p:
    exe = os.path.expanduser(
        "~/.cache/ms-playwright/chromium_headless_shell-1255/"
        "chrome-headless-shell-linux64/chrome-headless-shell")
    navegador = p.chromium.launch(
        executable_path=exe if os.path.exists(exe) else None)
    for etiqueta, ancho, alto in (("desktop", 1440, 900),
                                  ("movil", 390, 844)):
        ctx = navegador.new_context(viewport={"width": ancho, "height": alto})
        ctx.add_cookies(cookies)
        pagina = ctx.new_page()
        pagina.on("request", lambda r: print("REQ", r.url[:140])
                  if "/api/v1/" in r.url else None)
        for nombre, ruta_p in (PANTALLAS if etiqueta == "desktop"
                               else PANTALLAS[:1]):
            t0 = time.time()
            resp = pagina.goto(BASE + ruta_p, wait_until="domcontentloaded",
                               timeout=60000)
            pagina.wait_for_timeout(9000)
            texto = pagina.inner_text("body")[:600].replace("\n", " | ")
            archivo = f"{nombre}-{etiqueta}.png"
            pagina.screenshot(path=os.path.join(SALIDA, archivo))
            indice.append({"pantalla": nombre, "vista": etiqueta,
                           "http": resp.status if resp else None,
                           "segundos": round(time.time() - t0, 1),
                           "archivo": archivo, "texto": texto})
            print(nombre, etiqueta, resp.status if resp else None,
                  round(time.time() - t0, 1), texto[:160])
        ctx.close()
    navegador.close()
json.dump(indice, open(os.path.join(SALIDA, "indice.json"), "w"),
          ensure_ascii=False, indent=1)
print("OK", len(indice), "capturas en", SALIDA)
