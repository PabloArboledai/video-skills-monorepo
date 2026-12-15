---
name: jellyfin-windows-server
description: "Jellyfin nativo en Windows como CiverPlay Lenovo: datadir/configdir/logdir/webdir, arranque, ffmpeg en PATH, reinicio y diagnóstico. Úsala para operar el servidor vivo."
---
# Jellyfin Windows (CiverPlay Lenovo)
Fuente: docs absorbidos 036/041 windows + operación real 2026-12-11.
## Rutas reales
- Exe `D:\Jellyfin\jellyfin\jellyfin.exe`, datos `D:\civer_media\data`, config `D:\civer_media\config`, logs `D:\civer_media\logs`, web `D:\Jellyfin\jellyfin\jellyfin-web`.
- Arranque `D:\Jellyfin\iniciar-jellyfin.bat` con `PATH=D:\Jellyfin\ffmpeg;%PATH%` (sin ffmpeg el transcode/preview da 500).
- DB real `D:\civer_media\data\data\jellyfin.db`.
## Diagnóstico
1. `GET http://127.0.0.1:8096/System/Info/Public` 200.
2. Puerto ocupado al arrancar = otra instancia viva (watchdog); no lanzar segunda.
3. Log `D:\civer_media\logs\log_*.log` buscar [ERR] con timestamp.
## Reversión
Respaldar bat/config antes de tocar; restaurar copia y reiniciar una sola instancia.
