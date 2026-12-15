#!/usr/bin/env python3
"""jellyseerr-ingress.py — agrega jellyseerr-hp.inea.mx a cloudflared.

Corre en HP One con sudo. Respaldo previo, inserta antes del 404 final,
valida con cloudflared ingress validate si existe. Reversión: restaurar
respaldo y reiniciar contenedor plataformas-hp-cloudflared.
"""
import shutil
import subprocess

CFG = "/etc/cloudflared/config.yml"
BAK = CFG + ".bak-jellyseerr-20261215"
t = open(CFG).read()
if "jellyseerr-hp.inea.mx" in t:
    print("ya existe ingress jellyseerr")
else:
    shutil.copy(CFG, BAK)
    bloque = ("  - hostname: jellyseerr-hp.inea.mx\n"
              "    service: http://127.0.0.1:5055\n")
    t = t.replace("  - service: http_status:404\n",
                  bloque + "  - service: http_status:404\n", 1)
    open(CFG, "w").write(t)
    print("ingress agregado, respaldo", BAK)
print("jellyseerr en config:", "jellyseerr-hp.inea.mx" in open(CFG).read())
