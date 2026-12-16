#!/usr/bin/env python3
"""Arregla auth Seerr: desactiva login Jellyfin (se colgaba, timeout medido)
y deja solo login local Admin/capturas. Reversible: mediaServerLogin=true."""
import json, os, urllib.request, http.cookiejar
ruta = os.path.expanduser("~/.config/plataformas-hp/credenciales.txt")
clave = [l.strip().split("=", 1)[1] for l in open(ruta) if l.startswith("contrasena=")][0]
jar = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
def api(r, d=None):
    req = urllib.request.Request("http://127.0.0.1:5055/api/v1" + r,
        data=json.dumps(d).encode() if d is not None else None,
        headers={"Content-Type": "application/json"},
        method="POST" if d is not None else "GET")
    with op.open(req, timeout=60) as x:
        return x.status, json.loads(x.read() or b"{}")
print("login", api("/auth/local", {"email": "capturas", "password": clave})[0])
_, s = api("/settings/main")
print("antes localLogin", s.get("localLogin"), "mediaServerLogin", s.get("mediaServerLogin"))
respaldo = os.path.expanduser("~/seerr-settings-main-antes-auth.json")
json.dump(s, open(respaldo, "w"))
print("post", api("/settings/main",
      {"localLogin": True, "mediaServerLogin": False})[0])
_, s2 = api("/settings/main")
print("despues localLogin", s2.get("localLogin"), "mediaServerLogin", s2.get("mediaServerLogin"))
