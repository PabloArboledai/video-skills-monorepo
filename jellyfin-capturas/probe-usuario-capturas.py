#!/usr/bin/env python3
"""probe-usuario-capturas.py — diagnostica la creación/login del usuario capturas.
Imprime solo pasos y códigos HTTP, nunca valores."""
import json
import secrets
import sqlite3
import sys
import urllib.error
import urllib.request

BASE = "http://127.0.0.1:8096"
DB = r"D:\civer_media\data\data\jellyfin.db"
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
TOKEN = con.execute("SELECT AccessToken FROM ApiKeys LIMIT 1").fetchone()[0]
con.close()


def llamar(ruta, token=None, datos=None):
    req = urllib.request.Request(BASE + ruta,
                                 method="POST" if datos is not None else "GET")
    if datos is not None:
        req.data = json.dumps(datos).encode()
        req.add_header("Content-Type", "application/json")
    req.add_header("X-Emby-Authorization",
                   'MediaBrowser Client="probe", Device="probe", '
                   'DeviceId="probe", Version="1.0"')
    if token:
        req.add_header("Authorization", f'MediaBrowser Token="{token}"')
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            cuerpo = r.read()
            return r.status, json.loads(cuerpo) if cuerpo else {}
    except urllib.error.HTTPError as e:
        return e.code, e.read()[:200].decode("utf-8", "ignore")


estado, usuarios = llamar("/Users", token=TOKEN)
print("GET /Users", estado, len(usuarios) if isinstance(usuarios, list) else usuarios)
cap = next((u for u in usuarios if u.get("Name") == "capturas"), None)
print("usuario capturas existe:", bool(cap))
clave = secrets.token_urlsafe(24)
if cap is None:
    estado, cap = llamar("/Users/New", token=TOKEN,
                         datos={"Name": "capturas", "Password": clave})
    print("POST /Users/New", estado)
else:
    for datos in ({"NewPw": clave, "ResetPassword": False},
                  {"CurrentPw": "", "NewPw": clave, "ResetPassword": False},
                  {"NewPw": clave, "ResetPassword": True}):
        estado, resp = llamar(f"/Users/{cap['Id']}/Password", token=TOKEN,
                              datos=datos)
        print("POST Password", list(datos.keys()), estado,
              resp if estado >= 400 else "")
        if estado < 400:
            break
estado, auth = llamar("/Users/AuthenticateByName",
                      datos={"Username": "capturas", "Pw": clave})
print("AuthenticateByName", estado,
      "token presente:" , bool(isinstance(auth, dict) and auth.get("AccessToken")))

estado, detalle = llamar(f"/Users/{cap['Id']}", token=TOKEN)
pol = detalle.get("Policy") or {}
print("policy capturas:", {k: pol.get(k) for k in
      ("IsAdministrator", "IsHidden", "IsDisabled", "EnableAllFolders")})
print("HasPassword:", detalle.get("HasPassword"),
      "HasConfiguredPassword:", detalle.get("HasConfiguredPassword"))
for datos in ({"Username": "capturas", "Pw": clave},
              {"Username": "capturas", "Password": clave}):
    estado, auth = llamar("/Users/AuthenticateByName", datos=datos)
    print("login con", list(datos.keys()), estado,
          auth if estado >= 400 else "OK")
