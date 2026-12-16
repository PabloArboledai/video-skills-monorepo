#!/usr/bin/env python3
"""Inspecciona DOM login Seerr: inputs, botones, enlaces."""
import os
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.path.expanduser(
        "~/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell"))
    pg = b.new_page(viewport={"width": 1440, "height": 900})
    pg.goto("http://127.0.0.1:5055/login", timeout=90000, wait_until="domcontentloaded")
    pg.wait_for_timeout(5000)
    print(pg.evaluate("""() => JSON.stringify({
      inputs: [...document.querySelectorAll('input')].map(e=>({type:e.type,name:e.name,id:e.id,placeholder:e.placeholder})),
      buttons: [...document.querySelectorAll('button')].map(e=>e.innerText),
      links: [...document.querySelectorAll('a')].map(e=>({t:e.innerText,h:e.getAttribute('href')})),
      texto: document.body.innerText.slice(0,800)
    })"""))
    b.close()
