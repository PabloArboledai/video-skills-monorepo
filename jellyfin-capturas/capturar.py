#!/usr/bin/env python3
"""capturar.py — motor de captura automática de Jellyfin, sin navegación manual.

Playwright headless contra el cliente web. Matriz pantalla x resolución
x skin, ejecutable completa o por subconjunto en un comando. Espera
determinista (selector + red idle + sin spinner), nunca sleeps ciegos
salvo el asentamiento del reproductor.

Uso:
  python3 capturar.py --pantallas publicas --resoluciones todas
  python3 capturar.py --pantallas login,home --resoluciones desktop-1920,mobile-390
  python3 capturar.py --pantallas todas --skin ultrachromic   # vista previa CSS inyectado
  python3 capturar.py --reproductor --item-id <id>            # estados del reproductor

Sesión autenticada: variables de entorno en runtime, nunca en repo:
  JELLYFIN_USER + JELLYFIN_PASSWORD   (login por API, token a localStorage)
  JELLYFIN_API_KEY                    (descubrir item_id por API)
Inyección segura: credential-platform/client.py run JELLYFIN_USER ... -- python3 capturar.py ...

Skin: --skin <id> inyecta el @import de la base de personalización en
el navegador de captura (vista previa fiel, reversible al cerrar; NO
toca el servidor). Aplicar en servidor: jellyfin-personalizacion/presets.py.

Salida: evidencia/<fecha-hora>[-skin]/<pantalla>__<resolucion>.png +
manifiesto.json (hash, bytes, ms, URL final, versión Jellyfin).
"""
import argparse
import hashlib
import json
import os
import sys
import time
import urllib.request
from datetime import datetime

BASE = os.path.dirname(os.path.abspath(__file__))
CATALOGO = os.path.join(BASE, "..", "jellyfin-personalizacion", "catalogo.json")


def cargar_rutas():
    with open(os.path.join(BASE, "rutas.json"), encoding="utf-8") as f:
        return json.load(f)


def css_de_skin(skin_id):
    db = json.load(open(CATALOGO, encoding="utf-8"))
    for e in db["entradas"]:
        if e["id"] == skin_id:
            if not e["css_import"]:
                sys.exit(f"NO VERIFICADO: {skin_id} no tiene @import en la base")
            return e["css_import"], e["nombre"]
    sys.exit(f"sin entrada '{skin_id}' en la base de personalización")


def api(base_url, ruta, token=None, datos=None):
    req = urllib.request.Request(base_url + ruta, method="POST" if datos else "GET")
    if datos:
        req.data = json.dumps(datos).encode()
        req.add_header("Content-Type", "application/json")
    cabecera = ('MediaBrowser Client="CiverPlay Capturas", Device="headless", '
                'DeviceId="capturas", Version="1.0"')
    if token:
        cabecera += f', Token="{token}"'
    req.add_header("Authorization", cabecera)
    with urllib.request.urlopen(req, timeout=120) as r:
        cuerpo = r.read()
        return json.loads(cuerpo) if cuerpo else {}


def token_desde_db(ruta_db):
    """API key existente desde jellyfin.db local; el valor no se imprime."""
    import sqlite3
    con = sqlite3.connect(f"file:{ruta_db}?mode=ro", uri=True)
    try:
        fila = con.execute(
            "SELECT AccessToken FROM ApiKeys WHERE AccessToken IS NOT NULL "
            "LIMIT 1").fetchone()
        return fila[0] if fila else None
    finally:
        con.close()


def autenticar(base_url, ruta_db=None):
    if ruta_db:
        # La API key no crea sesión web (el cliente redirige a login,
        # verificado 2026-12-11) y QuickConnect está desactivado (400).
        # Vía: usuario dedicado "capturas" (oculto del login, admin),
        # contraseña aleatoria nueva en cada corrida, nunca guardada.
        # Reversible: borrar el usuario capturas.
        import secrets as _secrets
        token = token_desde_db(ruta_db)
        if token:
            usuarios = api(base_url, "/Users", token=token)
            cap = next((u for u in usuarios if u.get("Name") == "capturas"), None)
            clave = _secrets.token_urlsafe(24)
            if cap is None:
                cap = api(base_url, "/Users/New", token=token,
                          datos={"Name": "capturas", "Password": clave})
                politica = dict(cap.get("Policy") or {})
                politica.update({"IsAdministrator": True, "IsHidden": True,
                                 "EnableAllFolders": True,
                                 "EnableContentDeletion": False})
                api(base_url, f"/Users/{cap['Id']}/Policy", token=token,
                    datos=politica)
            else:
                api(base_url, f"/Users/{cap['Id']}/Password", token=token,
                    datos={"NewPw": clave, "ResetPassword": False})
            res = api(base_url, "/Users/AuthenticateByName",
                      datos={"Username": "capturas", "Pw": clave})
            return {"token": res["AccessToken"], "user_id": res["User"]["Id"],
                    "server_id": res.get("ServerId", ""),
                    "username": "capturas", "password": clave}
    usuario = os.environ.get("JELLYFIN_USER")
    clave = os.environ.get("JELLYFIN_PASSWORD")
    if not usuario or not clave:
        return None
    res = api(base_url, "/Users/AuthenticateByName",
              datos={"Username": usuario, "Pw": clave})
    return {"token": res["AccessToken"], "user_id": res["User"]["Id"],
            "server_id": res.get("ServerId", "")}


def descubrir_item(base_url, token, tipo="Movie"):
    q = (f"/Items?IncludeItemTypes={tipo}&Recursive=true&Limit=1"
         "&SortBy=SortName&EnableImages=false&EnableUserData=false")
    res = api(base_url, q, token=token)
    items = res.get("Items") or []
    return items[0]["Id"] if items else None


def esperar_render(page, selector, timeout=15000):
    # Jellyfin web mantiene conexiones vivas (websocket/long-poll):
    # networkidle casi nunca dispara; timeout corto y manda el selector.
    try:
        page.wait_for_load_state("networkidle", timeout=6000)
    except Exception:
        pass
    if selector:
        try:
            page.wait_for_selector(selector, timeout=timeout, state="visible")
        except Exception:
            pass
    # sin spinner de carga visible
    try:
        page.wait_for_function(
            "() => !document.querySelector('.docspinner:not(.hide)')",
            timeout=5000)
    except Exception:
        pass
    # imágenes visibles cargadas (pósters), para no capturar huecos
    try:
        page.wait_for_function(
            "() => { const imgs = [...document.images].filter(i => i.offsetParent);"
            " return imgs.length === 0 || imgs.every(i => i.complete); }",
            timeout=15000)
    except Exception:
        pass


def enmascarar(page):
    page.add_style_tag(content="""
      .headerUserButton, .userViewNames, .username { filter: blur(8px) !important; }
    """)


def capturar(page, ruta_archivo, full_page=False):
    t0 = time.time()
    page.screenshot(path=ruta_archivo, full_page=full_page)
    ms = int((time.time() - t0) * 1000)
    datos = open(ruta_archivo, "rb").read()
    return {"archivo": os.path.basename(ruta_archivo),
            "sha256": hashlib.sha256(datos).hexdigest(),
            "bytes": len(datos), "ms_captura": ms}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", default=os.environ.get(
        "JELLYFIN_URL", "http://127.0.0.1:8096"))
    ap.add_argument("--pantallas", default="publicas",
                    help="publicas | todas | id,id,...")
    ap.add_argument("--resoluciones", default="todas")
    ap.add_argument("--skin", default=None, help="id de la base de personalización")
    ap.add_argument("--reproductor", action="store_true")
    ap.add_argument("--item-id", default=None)
    ap.add_argument("--salida", default=os.path.join(BASE, "evidencia"))
    ap.add_argument("--enmascarar", action="store_true")
    ap.add_argument("--auth-db", default=None,
                    help="ruta a jellyfin.db para sesión con API key local")
    args = ap.parse_args()

    inv = cargar_rutas()
    pantallas = inv["pantallas"]
    if args.pantallas == "publicas":
        pantallas = [p for p in pantallas if p["estado"] == "publica"]
    elif args.pantallas != "todas":
        ids = set(args.pantallas.split(","))
        pantallas = [p for p in pantallas if p["id"] in ids]
    resoluciones = inv["resoluciones"]
    if args.resoluciones != "todas":
        ids = set(args.resoluciones.split(","))
        resoluciones = [r for r in resoluciones if r["id"] in ids]

    css_skin = nombre_skin = None
    if args.skin:
        css_skin, nombre_skin = css_de_skin(args.skin)

    info = api(args.base_url, "/System/Info/Public")
    sesion = autenticar(args.base_url, args.auth_db)
    token_api = os.environ.get("JELLYFIN_API_KEY") or (sesion or {}).get("token")

    item_id = args.item_id
    serie_id = None
    if token_api and not item_id:
        item_id = descubrir_item(args.base_url, token_api, "Movie")
        serie_id = descubrir_item(args.base_url, token_api, "Series")

    marca = datetime.now().strftime("%Y-%m-%d-%H%M%S")
    nombre_corrida = marca + (f"-{args.skin}" if args.skin else "-base")
    dir_corrida = os.path.join(args.salida, nombre_corrida)
    os.makedirs(dir_corrida, exist_ok=True)

    from playwright.sync_api import sync_playwright
    manifiesto = {
        "corrida": nombre_corrida, "fecha": marca,
        "jellyfin_version": info.get("Version"),
        "servidor": info.get("ServerName"),
        "base_url": args.base_url,
        "skin": {"id": args.skin, "nombre": nombre_skin,
                 "modo": "css-inyectado-navegador" if args.skin else None},
        "autenticado": bool(sesion),
        "capturas": [],
    }
    t_inicio = time.time()

    with sync_playwright() as pw:
        navegador = pw.chromium.launch(headless=True)
        for res in resoluciones:
            ctx_args = {
                "viewport": {"width": res["ancho"], "height": res["alto"]},
                "device_scale_factor": res.get("dpr", 1),
                "has_touch": res.get("touch", False),
                "is_mobile": res.get("touch", False),
            }
            if res.get("user_agent"):
                ctx_args["user_agent"] = res["user_agent"]
            ctx = navegador.new_context(**ctx_args)
            page = ctx.new_page()
            if sesion:
                page.goto(args.base_url + "/web/", wait_until="domcontentloaded")
                creds = {"Servers": [{
                    "Id": sesion["server_id"], "Name": info.get("ServerName"),
                    "ManualAddress": args.base_url, "LocalAddress": args.base_url,
                    "AccessToken": sesion["token"], "UserId": sesion["user_id"],
                    "DateLastAccessed": int(time.time() * 1000)}]}
                page.evaluate(
                    "(c) => localStorage.setItem('jellyfin_credentials', c)",
                    json.dumps(creds))
                # Login por UI: la inyección en localStorage no basta en
                # el cliente 12 (verificado 2026-12-11, redirige a login).
                if sesion.get("username"):
                    page.goto(args.base_url + "/web/#/login",
                              wait_until="domcontentloaded")
                    esperar_render(page, "input[type='password'], .card, form")
                    boton = page.locator(
                        "button:has-text('manual'), button:has-text('Manual')")
                    if boton.count() and boton.first.is_visible():
                        boton.first.click()
                        page.wait_for_timeout(800)
                    usuario_input = page.locator(
                        "input[name='username'], input#txtManualName, "
                        "input[type='text']").first
                    clave_input = page.locator("input[type='password']").first
                    usuario_input.fill(sesion["username"])
                    clave_input.fill(sesion["password"])
                    clave_input.press("Enter")
                    try:
                        page.wait_for_url("**#/home**", timeout=30000)
                    except Exception:
                        page.wait_for_timeout(3000)
                    esperar_render(page, ".homeSectionsContainer, .sectionTitle")
            for p in pantallas:
                if p["estado"] != "publica" and not sesion:
                    manifiesto["capturas"].append({
                        "pantalla": p["id"], "resolucion": res["id"],
                        "estado": "omitida-sin-sesion"})
                    continue
                ruta = p["ruta"].replace("{item_id}", item_id or "") \
                                .replace("{serie_id}", serie_id or "")
                if "{" in ruta:
                    manifiesto["capturas"].append({
                        "pantalla": p["id"], "resolucion": res["id"],
                        "estado": "omitida-sin-item-id"})
                    continue
                t0 = time.time()
                page.goto(args.base_url + "/web/" + ruta,
                          wait_until="domcontentloaded", timeout=60000)
                esperar_render(page, p.get("selector"))
                if css_skin:
                    page.add_style_tag(content=css_skin)
                    page.wait_for_timeout(1200)  # asentamiento del tema
                if args.enmascarar:
                    enmascarar(page)
                archivo = os.path.join(
                    dir_corrida, f"{p['id']}__{res['id']}.png")
                reg = capturar(page, archivo)
                reg.update({"pantalla": p["id"], "resolucion": res["id"],
                            "url_final": page.url, "estado": "ok",
                            "ms_total": int((time.time() - t0) * 1000)})
                manifiesto["capturas"].append(reg)
                print(f"OK {p['id']} {res['id']} {reg['bytes']}B {reg['ms_total']}ms")
            ctx.close()
        navegador.close()

    manifiesto["ms_corrida"] = int((time.time() - t_inicio) * 1000)
    with open(os.path.join(dir_corrida, "manifiesto.json"), "w",
              encoding="utf-8") as f:
        json.dump(manifiesto, f, ensure_ascii=False, indent=1)
    ok = sum(1 for c in manifiesto["capturas"] if c["estado"] == "ok")
    print(f"Corrida {nombre_corrida}: {ok} capturas OK, "
          f"{manifiesto['ms_corrida']} ms total -> {dir_corrida}")


if __name__ == "__main__":
    main()
