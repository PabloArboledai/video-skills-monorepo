#!/usr/bin/env python3
"""Lista enlaces navegables en ajustes Seerr (login por cookie API)."""
import json, os, urllib.request, http.cookiejar
from playwright.sync_api import sync_playwright
ruta = os.path.expanduser("~/.config/plataformas-hp/credenciales.txt")
clave = [l.strip().split("=", 1)[1] for l in open(ruta) if l.startswith("contrasena=")][0]
jar = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
req = urllib.request.Request("http://127.0.0.1:5055/api/v1/auth/local",
    data=json.dumps({"email": "capturas", "password": clave}).encode(),
    headers={"Content-Type": "application/json"}, method="POST")
print(op.open(req, timeout=60).status)
cookies = [{"name": c.name, "value": c.value, "domain": "127.0.0.1", "path": "/"} for c in jar]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.path.expanduser(
        "~/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell"))
    ctx = b.new_context(viewport={"width": 1440, "height": 900})
    ctx.add_cookies(cookies)
    for ruta_p in ["/settings", "/profile", "/"]:
        pg = ctx.new_page()
        r = pg.goto("http://127.0.0.1:5055" + ruta_p, timeout=90000, wait_until="domcontentloaded")
        pg.wait_for_timeout(4000)
        links = pg.evaluate("""() => [...document.querySelectorAll('a')]
          .map(e=>e.getAttribute('href')).filter(h=>h && h.startsWith('/'))""")
        print(ruta_p, r.status if r else None, sorted(set(links)))
        pg.close()
    b.close()
