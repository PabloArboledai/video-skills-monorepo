---
name: jellyfin-networking
description: "Red Jellyfin: Tailscale, DLNA, puertos, acceso LAN/remoto sin depender de una sola vía. Úsala para conectar clientes y diagnosticar rutas."
---
# Jellyfin networking
Fuente: docs absorbidos 042-043 (tailscale/dlna, 2026-12-15) + vías verificadas CiverPlay.
## Vías en orden
1. LAN `192.168.1.86:8096` 2. Dominio HTTPS 3. Tailscale `100.74.186.103:8096` como extra, nunca única vía.
## DLNA
Description.xml 200 no prueba reproducción; probar desde TV/Xbox en LAN. FriendlyName CiverPlay.
## Diagnóstico
Un 000 por egress VM no prueba caída; verificar desde Lenovo local primero. Auth 12: `Authorization: MediaBrowser Token="..."`, X-Emby-Token da 401.
