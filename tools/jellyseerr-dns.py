#!/usr/bin/env python3
"""jellyseerr-dns.py — CNAME jellyseerr-hp.inea.mx al tunel HP One.

Corre en HP One. Token Cloudflare desde ~/.config/cloudflare/wrangler-token
(solo ruta, nunca impreso). Idempotente.
"""
import json
import os
import urllib.request

for _n in ("dns-edit-token", "wrangler-token"):
    _p = os.path.expanduser(f"~/.config/cloudflare/{_n}")
    if os.path.exists(_p):
        token = open(_p).read().strip()
        break
cab = {"Authorization": f"Bearer {token}",
       "Content-Type": "application/json"}


def api(ruta, metodo="GET", datos=None):
    r = urllib.request.Request(
        "https://api.cloudflare.com/client/v4" + ruta,
        data=json.dumps(datos).encode() if datos else None,
        method=metodo, headers=cab)
    return json.loads(urllib.request.urlopen(r, timeout=30).read())


zonas = api("/zones?name=inea.mx")["result"]
zona = zonas[0]["id"]
print("zona inea.mx ok")
existentes = api(
    f"/zones/{zona}/dns_records?name=jellyseerr-hp.inea.mx")["result"]
if existentes:
    print("dns ya existe", existentes[0]["type"])
else:
    res = api(f"/zones/{zona}/dns_records", "POST", {
        "type": "CNAME", "name": "jellyseerr-hp",
        "content": "bebb7adc-ef5d-4f88-9d71-b8815908a483.cfargotunnel.com",
        "proxied": True, "ttl": 1})
    print("dns creado:", res.get("success"))
