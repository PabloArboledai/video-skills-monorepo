---
name: jellyfin-backup-restore
description: "Cuando haya que respaldar o restaurar un Jellyfin antes de actualizar, probar una versión inestable o recuperarse de corrupción. Jellyfin NO tiene downgrade: una vez que arranca con versión nueva, las"
---

# jellyfin-backup-restore

## Cuándo usarla
Cuando haya que respaldar o restaurar un Jellyfin antes de actualizar, probar una versión inestable o recuperarse de corrupción. Jellyfin NO tiene downgrade: una vez que arranca con versión nueva, las migraciones se aplican y solo un backup devuelve a la versión anterior.

## Fuente
`jellyfin-docs/general/administration/backup-and-restore.md` (upstream jellyfin/jellyfin.org @ 9a73aca, 2026-12-07) + `jellyfin-docs/api/system.md` (BackupController.cs).

## Respaldo integrado (sin parar el servidor)
- Dashboard → Backups → Create Backup. Opciones: Database (siempre), Metadata, Subtitles, Trickplay.
- Requiere al menos 5 GB libres en la carpeta de backups; con Subtitles/Trickplay puede necesitar más.
- Rutas por defecto de la carpeta `backups`: Docker oficial `<volume>/config/data/backups`; LinuxServer `<volume>/config/data/data/backups`; Debian/Ubuntu y RPMFusion `/var/lib/jellyfin/data/backups`; Windows servicio `%PROGRAMDATA%\Jellyfin\Server\data\backups`; Windows usuario `%LOCALAPPDATA%\Jellyfin\data\backups`; CiverPlay/Lenovo: `D:\civer_media\data\data\backups` (verificar en vivo antes de asumir).
- API: `GET /Backup` lista backups, `GET /Backup/Manifest`, `POST /Backup/Create`, `POST /Backup/Restore` (restaura reiniciando el servidor). Auth Jellyfin 12: `Authorization: MediaBrowser Token="<key>"` (`X-Emby-Token` da 401 en 12.x).
- Hacerlo en hora de baja actividad, sin escaneo activo.

## Respaldo manual (hay que parar Jellyfin)
1. Parar el servidor (Dashboard → Shutdown; Docker `docker stop jellyfin`; Debian `sudo systemctl stop jellyfin`).
2. Copiar data + config a un destino con fecha y versión, ej. `jellyfin.20241209_12.4.0`. Debian: `cp -a /var/lib/jellyfin <dest>/data` y `cp -a /etc/jellyfin <dest>/config`.
3. Volver a arrancar. Sin parar antes, la base queda bloqueada y puede no ser recuperable.

## Restaurar
- Integrado: mismo Dashboard → Restore, o arrancar con `--restore-archive RUTA_AL_ZIP`. El servidor se reinicia y queda no disponible durante el proceso.
- Manual: parar, mover data/config actuales a `.bak` (no borrar), copiar el backup (no mover), bajar a la misma versión del backup si hace falta, arrancar.

## Verificación
- `tools/jellyfin-backup.sh check` lista la carpeta de backups y el espacio libre, sin escribir nada.
- Antes de actualizar: backup integrado + comprobar que el zip existe y pesa > 0, con fecha de hoy. Sin esa evidencia, NO actualizar.
- Reversión: el propio backup. Nunca borrar el `.bak` hasta verificar que el servidor arranca con los datos restaurados.
