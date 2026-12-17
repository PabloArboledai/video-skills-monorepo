#!/usr/bin/env python3
"""Captura evidencia Prowlarr indexers + Fuentes (corre en Lenovo)."""
from playwright.sync_api import sync_playwright
EXE = r'D:\Users\Usuario\BrowserLab\Hablame\ms-playwright\chromium-1234\chrome-win64\chrome.exe'
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=EXE)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    for url, salida in [
        ("http://192.168.1.134:9696/", r"C:\Users\Usuario\prowlarr-indexers.png"),
        ("http://192.168.1.134:18797/", r"C:\Users\Usuario\fuentes-indexers.png"),
    ]:
        try:
            pg.goto(url, timeout=60000, wait_until="domcontentloaded")
            pg.wait_for_timeout(6000)
            pg.screenshot(path=salida)
            print(url, pg.title(), salida)
        except Exception as e:
            print(url, "ERROR", type(e).__name__, str(e)[:160])
    b.close()
