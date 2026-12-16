---
name: jellyseerr-operacion
description: Operar y verificar Jellyseerr (CiverPlay Pedidos) E2E extremo: público/LAN/Tailscale, login Admin, búsqueda, solicitud a Radarr/Sonarr, watchdog y evidencia. Use cuando Jellyseerr no abra, dé 404 o haya que probar el circuito de pedidos.
---

# Jellyseerr operación

- Enlaces: público https://jellyseerr-hp.inea.mx, LAN http://192.168.1.134:5055, Tailscale http://100.104.166.73:5055. Contenedor `civerplay-jellyseerr` :5055 en HP One.
- Login local Admin (correo `capturas`), misma contraseña plataformas, valor solo en ruta 600 de HP One, nunca en repo/reporte. Auth directo contra Jellyfin 12 no funciona en 2.7.3.
- Verificación extrema: `python3 tools/jellyseerr-e2e.py` en HP One (tabla vías p50, login, búsqueda, solicitud dominio público, estado). `--dry` para CI sin red.
- 404 público con local OK = conector cloudflared viejo sin regla; watchdog `tools/jellyseerr-watchdog.sh` cron 2 min repara contenedor/ingress con enfriamiento.
- Solicitudes de prueba solo dominio público/clásicas, sin descargar copias no autorizadas. Evidencia en `docs/evidencia-jellyseerr-2026-12-15/`.
- Reversión: quitar cron watchdog, parar contenedor, quitar ingress/DNS con respaldos documentados.
