#!/usr/bin/env python3
"""seerr-home-evidencia.py — login real + home cargado, captura y tiempos.

Corre en HP One (Playwright instalado). Credencial solo por ruta
~/.config/plataformas-hp/credenciales.txt, nunca impresa.
Uso: python3 seerr-home-evidencia.py [salida_dir]
"""
import os
import sys
import time

from playwright.sync_api import sync_playwright

BASE = "https://jellyseerr-hp.inea.mx"
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/seerr-evidencia")
os.makedirs(OUT, exist_ok=True)
ruta = os.path.expanduser("~/.config/plataformas-hp/credenciales.txt")
clave = [l.strip().split("=", 1)[1] for l in open(ruta)
         if l.startswith("contrasena=")][0]

with sync_playwright() as p:
    exe = os.path.expanduser(
        "~/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome")
    b = p.chromium.launch(executable_path=exe if os.path.exists(exe) else None,
                          args=["--no-sandbox"])
    for nombre, vp in [("movil", {"width": 390, "height": 844}),
                       ("desktop", {"width": 1440, "height": 900})]:
        ctx = b.new_context(viewport=vp)
        # Login local por API en el mismo contexto (cookie de sesión).
        r = ctx.request.post(BASE + "/api/v1/auth/local",
                             data={"email": "capturas", "password": clave})
        print(nombre, "login", r.status)
        pg = ctx.new_page()
        t = time.time()
        pg.goto(BASE + "/", wait_until="domcontentloaded", timeout=60000)
        try:
            pg.wait_for_load_state("networkidle", timeout=45000)
        except Exception:
            pass
        pg.wait_for_timeout(3000)
        print(nombre, "home_s", round(time.time() - t, 2),
              "url", pg.url, "titulo", pg.title())
        pg.screenshot(path=os.path.join(OUT, f"home-{nombre}.png"))
        ctx.close()
    b.close()
print("capturas en", OUT)
