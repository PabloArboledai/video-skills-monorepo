#!/usr/bin/env python3
"""seerr-pantallas.py — evidencia de TODAS las pantallas navegables de Seerr.

Corre en HP One (Playwright + credencial solo por ruta). Login Admin por API,
cookies inyectadas al navegador, recorrido desktop+mobile de cada pantalla,
capturas PNG + indice JSON con codigo/tiempo por pantalla.
Salida: ~/seerr-pantallas/ (luego se copia al monorepo).
"""
import json, os, time, urllib.request, urllib.parse, http.cookiejar
from playwright.sync_api import sync_playwright

BASE = "https://jellyseerr-hp.inea.mx"
SALIDA = os.path.expanduser("~/seerr-pantallas")
os.makedirs(SALIDA, exist_ok=True)
ruta = os.path.expanduser("~/.config/plataformas-hp/credenciales.txt")
clave = [l.strip().split("=", 1)[1] for l in open(ruta) if l.startswith("contrasena=")][0]

jar = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
def api(r, datos=None):
    req = urllib.request.Request("http://127.0.0.1:5055/api/v1" + r,
        data=json.dumps(datos).encode() if datos else None,
        headers={"Content-Type": "application/json"},
        method="POST" if datos else "GET")
    with op.open(req, timeout=90) as x:
        return x.status, json.loads(x.read() or b"{}")

print("login", api("/auth/local", {"email": "capturas", "password": clave})[0])
_, bm = api("/search?query=" + urllib.parse.quote("Night of the Living Dead") + "&page=1")
movie_id = [h["id"] for h in bm["results"] if h.get("mediaType") == "movie"][0]
_, bt = api("/search?query=" + urllib.parse.quote("Bonanza") + "&page=1")
tv_id = [h["id"] for h in bt["results"] if h.get("mediaType") == "tv"][0]
print("movie_id", movie_id, "tv_id", tv_id)

PANTALLAS = [
    ("01-login", "/login"),
    ("02-descubrir-home", "/"),
    ("03-descubrir-peliculas", "/discover/movies"),
    ("04-descubrir-series", "/discover/tv"),
    ("05-busqueda", "/search?query=Night%20of%20the%20Living%20Dead"),
    ("06-detalle-pelicula", f"/movie/{movie_id}"),
    ("07-detalle-serie", f"/tv/{tv_id}"),
    ("08-solicitudes", "/requests"),
    ("09-perfil", "/profile"),
    ("10-ajustes-usuario", "/profile/settings"),
    ("11-ajustes-admin-general", "/settings"),
    ("12-ajustes-usuarios", "/settings/users"),
    ("13-ajustes-servicios", "/settings/services"),
    ("14-ajustes-notificaciones", "/settings/notifications/email"),
    ("15-ajustes-acerca", "/settings/about"),
    ("16-ajustes-jellyfin", "/settings/jellyfin"),
    ("17-ajustes-principal", "/settings/main"),
    ("18-ajustes-metadata", "/settings/metadata"),
    ("19-ajustes-red", "/settings/network"),
    ("20-ajustes-tareas", "/settings/jobs"),
    ("21-ajustes-registros", "/settings/logs"),
    ("22-bloqueo", "/blocklist"),
    ("23-incidencias", "/issues"),
    ("24-usuarios", "/users"),
    ("25-tendencias", "/discover/trending"),
    ("26-lista-seguimiento", "/discover/watchlist"),
    ("27-generos-peliculas", "/discover/movies/genres"),
    ("28-generos-series", "/discover/tv/genres"),
]
VISTAS = [("desktop", {"width": 1440, "height": 900}),
          ("mobile", {"width": 390, "height": 844})]
cookies = [{"name": c.name, "value": c.value, "domain": "jellyseerr-hp.inea.mx",
            "path": "/"} for c in jar]
indice = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.path.expanduser(
        "~/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell"))
    for vista, vp in VISTAS:
        ctx = b.new_context(viewport=vp)
        # login sin cookies primero
        for nombre, ruta_p in PANTALLAS:
            if os.path.exists(os.path.join(SALIDA, f"{nombre}-{vista}.png")):
                print("ya existe", nombre, vista)
                continue
            if nombre != "01-login" and not any(
                    c["name"] == "connect.sid" for c in ctx.cookies()):
                ctx.add_cookies(cookies)
            pg = ctx.new_page()
            t0 = time.time()
            try:
                r = pg.goto(BASE + ruta_p, timeout=90000, wait_until="domcontentloaded")
                pg.wait_for_timeout(5000)
                # enmascarar sensibles: inputs password y textos api key/token
                pg.evaluate("""() => {
                  document.querySelectorAll('input[type=password]').forEach(e=>e.value='••••••••');
                  document.querySelectorAll('input').forEach(e=>{
                    const n=(e.name||'')+(e.id||'')+(e.placeholder||'');
                    if(/api|key|token|secret/i.test(n) && e.value) e.value='••••••••';
                  });
                }""")
                archivo = f"{nombre}-{vista}.png"
                pg.screenshot(path=os.path.join(SALIDA, archivo), full_page=False)
                fila = {"pantalla": nombre, "vista": vista, "ruta": ruta_p,
                        "archivo": archivo, "codigo": r.status if r else None,
                        "url_final": pg.url, "titulo": pg.title(),
                        "segundos": round(time.time() - t0, 2)}
            except Exception as e:
                fila = {"pantalla": nombre, "vista": vista, "ruta": ruta_p,
                        "archivo": None, "codigo": None, "error": str(e)[:200],
                        "segundos": round(time.time() - t0, 2)}
            print(fila["pantalla"], vista, fila["codigo"], fila["segundos"], "s")
            indice.append(fila)
            pg.close()
        ctx.close()
    b.close()
json.dump(indice, open(os.path.join(SALIDA, "indice.json"), "w"), indent=1, ensure_ascii=False)
print("TOTAL", len(indice), "ok", sum(1 for f in indice if f["codigo"] == 200))
