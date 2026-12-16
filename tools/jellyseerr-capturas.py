#!/usr/bin/env python3
"""Capturas login Jellyseerr publico/LAN/Tailscale (HP One, Playwright)."""
from playwright.sync_api import sync_playwright
VISTAS=[("publico","https://jellyseerr-hp.inea.mx/login"),
("lan","http://192.168.1.134:5055/login"),
("tailscale","http://100.104.166.73:5055/login")]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=r'D:\Users\Usuario\BrowserLab\Hablame\ms-playwright\chromium-1234\chrome-win64\chrome.exe')
    for nombre,url in VISTAS:
        pg=b.new_page(viewport={"width":1280,"height":800})
        r=pg.goto(url,timeout=60000,wait_until="domcontentloaded")
        pg.wait_for_timeout(4000)
        pg.screenshot(path=f"C:/Users/Usuario/jellyseerr-evidencia-login-{nombre}.png")
        print(nombre,url,r.status if r else None,pg.title())
        pg.close()
    b.close()
