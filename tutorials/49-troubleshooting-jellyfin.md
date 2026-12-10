# Tutorial 49 — Troubleshooting de Jellyfin (desde docs oficiales, no video)

Fuente: `jellyfin-docs/general/administration/troubleshooting.md` (upstream 9a73aca). Estado: pasos reconstruidos de la doc oficial. Los toques a la DB solo se hacen con backup previo y en ventana de mantenimiento; se marcan NO VERIFICADOS en CiverPlay hasta probarlos en staging.

## Objetivo
Diagnosticar en orden, sin adivinar: logs primero, luego red, luego lo específico.

## El orden que no falla
1. Logs (ffmpeg si no transcodifica). Sin logs de tráfico: ni llegó al servidor.
2. Red: HTTPS roto = certificado PFX; fuera de LAN no entra = port forwarding; dispositivos sin progreso = reloj desincronizado (`timedatectl set-ntp true`).
3. Debug logging solo para diagnosticar: `logging.json` con `Serilog.MinimumLevel.Default: Debug`, y quitarlo al terminar (4.000+ líneas por cargar la home).
4. inotify: límite 8.192 alcanzado → subir a 524.288 en el host (en Docker, en el host, no en el contenedor). NFS/rclone no tienen inotify; mergerfs sí.
5. DB bloqueada: bajar escaneos en paralelo, luego `LockingBehavior` NoLock → Optimistic → Pessimistic. En LXC, migrar a VM/Docker.
6. Cuenta bloqueada o permisos rotos: SIEMPRE `cp jellyfin.db jellyfin.db.bck` antes de cualquier UPDATE (ver queries en la skill `jellyfin-troubleshooting`).
7. Biblioteca que no identifica: sacar, escanear, renombrar según doc oficial, meter, escanear.

## Verificación
Cada arreglo se verifica con su evidencia: log con el error ya ausente, endpoint 200, escaneo que completa, login que entra. Sin evidencia, no está arreglado.
