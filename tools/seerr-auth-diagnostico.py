#!/usr/bin/env python3
"""Diagnostico auth Seerr: settings enmascarados + login local API."""
import json, os, urllib.request, http.cookiejar
ruta = os.path.expanduser("~/.config/plataformas-hp/credenciales.txt")
clave = [l.strip().split("=", 1)[1] for l in open(ruta) if l.startswith("contrasena=")][0]
jar = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
def api(r, d=None):
    req = urllib.request.Request("http://127.0.0.1:5055/api/v1" + r,
        data=json.dumps(d).encode() if d else None,
        headers={"Content-Type": "application/json"},
        method="POST" if d else "GET")
    with op.open(req, timeout=30) as x:
        return x.status, json.loads(x.read() or b"{}")
def mask(o):
    if isinstance(o, dict):
        return {k: ("***" if any(t in k.lower() for t in ["key", "token", "secret", "password"])
                    else mask(v)) for k, v in o.items()}
    if isinstance(o, list):
        return [mask(v) for v in o]
    return o
print("local login capturas", api("/auth/local", {"email": "capturas", "password": clave})[0])
for r in ["/settings/main", "/settings/jellyfin", "/settings/radarr", "/settings/sonarr"]:
    try:
        print(r, json.dumps(mask(api(r)[1]))[:1500])
    except Exception as e:
        print(r, "ERR", e)
# probar auth jellyfin con admin + clave plataformas (timeout corto)
import urllib.error
try:
    print("auth jellyfin admin", api("/auth/jellyfin", {"username": "admin", "password": clave})[0])
except Exception as e:
    body = ""
    if isinstance(e, urllib.error.HTTPError):
        body = e.read()[:300]
    print("auth jellyfin admin ERR", e, body)
