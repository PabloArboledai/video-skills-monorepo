#!/usr/bin/env python3
"""Regla de cache edge Cloudflare para assets estaticos de Seerr.

Corre en HP One (credenciales en ~/.config/cloudflare/, solo rutas).
Solo /_next/static/ del host Seerr: HTML, API y auth quedan dinamicos.
Idempotente por descripcion; reversible borrando la regla en Cloudflare.
"""
import json
import os
import urllib.error
import urllib.request

BASE = os.path.expanduser("~/.config/cloudflare/")
EMAIL = open(BASE + "global-api-email").read().strip()
KEY = open(BASE + "global-api-key").read().strip()
DESC = "seerr-assets-estaticos-edge-2026-12-15"


def api(ruta, metodo="GET", datos=None):
    r = urllib.request.Request(
        "https://api.cloudflare.com/client/v4" + ruta,
        data=json.dumps(datos).encode() if datos else None,
        method=metodo,
        headers={"X-Auth-Email": EMAIL, "X-Auth-Key": KEY,
                 "Content-Type": "application/json"})
    try:
        return json.loads(urllib.request.urlopen(r, timeout=30).read())
    except urllib.error.HTTPError as e:
        return {"success": False, "http": e.code,
                "errors": json.loads(e.read() or b"{}").get("errors")}


zona = api("/zones?name=inea.mx")["result"][0]["id"]
ruta = f"/zones/{zona}/rulesets/phases/http_request_cache_settings/entrypoint"
actual = api(ruta)
reglas = (actual.get("result") or {}).get("rules", [])
if any(r.get("description") == DESC for r in reglas):
    print("regla ya existe")
else:
    reglas.append({
        "description": DESC,
        "expression": '(http.host eq "jellyseerr-hp.inea.mx" and '
                      'starts_with(http.request.uri.path, "/_next/static/"))',
        "action": "set_cache_settings",
        "action_parameters": {
            "cache": True,
            "edge_ttl": {"mode": "override_origin", "default": 2592000},
            "browser_ttl": {"mode": "respect_origin"},
        },
    })
    res = api(ruta, "PUT", {"rules": reglas})
    print("regla creada:", res.get("success"), res.get("http", ""))
