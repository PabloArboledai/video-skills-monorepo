# Evidencia migración Jellyseerr → Seerr (2026-12-15 ~19:31 MST)

- Causa: Jellyseerr deprecated 14-feb-2026, sucesor oficial Seerr.
- Respaldo: HP One `~/seerr-respaldo-20261215/jellyseerr-config-antes-seerr.tar.gz` (55K); contenedor viejo parado y renombrado `civerplay-jellyseerr-legacy` (reversión: parar seerr, renombrar legacy y arrancarlo).
- Nuevo: `civerplay-seerr` imagen `ghcr.io/seerr-team/seerr:latest` v3.5.2, `--init`, restart unless-stopped, mismo volumen `/home/miguel/jellyseerr/config:/app/config`, puerto 5055. Migración automática aplicada (log Settings Migrator, Server ready).
- Accesos login 200: público https://jellyseerr-hp.inea.mx/login, LAN http://192.168.1.134:5055/login, Tailscale http://100.104.166.73:5055/login. Capturas login-publico/lan/tailscale.png sin aviso deprecated.
- Login Admin (correo capturas, misma contraseña plataformas, solo ruta) 200; status 3.5.2; búsqueda 5 películas + 5 series 10/10 con mediaStatus 3; pedidos migrados 34. Tool: `tools/seerr-verificar.py`.
- Watchdog actualizado a `civerplay-seerr`, corrida verde local=200 publico=200.
