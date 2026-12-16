#!/usr/bin/env python3
"""Login real UI Seerr publico: usuario capturas -> home, captura evidencia."""
import os, time
from playwright.sync_api import sync_playwright
ruta = os.path.expanduser("~/.config/plataformas-hp/credenciales.txt")
clave = [l.strip().split("=", 1)[1] for l in open(ruta) if l.startswith("contrasena=")][0]
SALIDA = os.path.expanduser("~/seerr-pantallas")
os.makedirs(SALIDA, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.path.expanduser(
        "~/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell"))
    pg = b.new_page(viewport={"width": 1440, "height": 900})
    t0 = time.time()
    r = pg.goto("https://jellyseerr-hp.inea.mx/login", timeout=90000,
                wait_until="domcontentloaded")
    pg.wait_for_timeout(4000)
    print("login page", r.status if r else None, pg.url)
    print("texto visible:", pg.inner_text("body")[:500].replace("\n", " | "))
    pg.screenshot(path=os.path.join(SALIDA, "00-login-local-solo.png"), timeout=90000)
    # campos email/usuario y password
    pg.fill("input[type='email'], input[name='email'], input#email", "capturas")
    pg.fill("input[type='password']", clave)
    pg.click("button[type='submit']")
    pg.wait_for_timeout(8000)
    print("tras login", pg.url, "segundos", round(time.time() - t0, 1))
    print("home texto:", pg.inner_text("body")[:300].replace("\n", " | "))
    pg.screenshot(path=os.path.join(SALIDA, "00-home-tras-login-ui.png"), timeout=90000)
    b.close()
