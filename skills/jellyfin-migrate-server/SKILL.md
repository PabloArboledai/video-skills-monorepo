---
name: jellyfin-migrate-server
description: "Cuando hay que mover Jellyfin de un sitio a otro: Linux → Docker, Emby → Jellyfin, Plex/Emby/Jellyfin → Jellyfin nuevo. Regla base de la doc oficial: las bases internas de Jellyfin NO se copian ni se "
---

# jellyfin-migrate-server

## Cuándo usarla
Cuando hay que mover Jellyfin de un sitio a otro: Linux → Docker, Emby → Jellyfin, Plex/Emby/Jellyfin → Jellyfin nuevo. Regla base de la doc oficial: las bases internas de Jellyfin NO se copian ni se ajustan fácil. Migrar todo de golpe por copiar la DB es el camino a bugs sutiles.

## Fuente
`jellyfin-docs/general/administration/migrate.md` (upstream jellyfin/jellyfin.org @ 9a73aca, 2026-12-07).

## Qué migrar y cómo
- **Estado visto + usuarios entre instancias:** scripts de terceros por API, no copia de DB: Emby/Jellyfin → Jellyfin: `CobayeGunther/Emby2Jelly`; Plex → Jellyfin: `wilmardo/migrate-plex-to-jellyfin`.
- **Emby → Jellyfin:** migración directa de DB NO SOPORTADA en ninguna versión de Emby. Lo recomendado: base nueva + rescan de biblioteca. Solo Emby ≤ 3.5.2 tenía procedimiento de referencia (parar emby, mover `/var/lib/emby` a `.backup`, purgar, instalar Jellyfin, parar, `cp -a` del backup, `chown -R jellyfin:jellyfin`, marcar wizard completado en `/etc/jellyfin/system.xml`, arrancar). Emby 3.5.3 o 3.6+ NO se puede migrar así. No garantizado ni soportado: usar solo con backup y reversión.
- **Linux → Docker oficial:** mapear los datos locales en las mismas rutas dentro del contenedor y configurar con variables: `JELLYFIN_CACHE_DIR=/var/cache/jellyfin`, `JELLYFIN_CONFIG_DIR=/etc/jellyfin`, `JELLYFIN_DATA_DIR=/var/lib/jellyfin`, `JELLYFIN_LOG_DIR=/var/log/jellyfin`; binds de `/etc/jellyfin`, `/var/cache/jellyfin`, `/var/lib/jellyfin`, `/var/log/jellyfin` y del media. Regla dura: **las rutas de media deben coincidir exactamente dentro y fuera** (si fuera es `/media/raid/`, dentro también `/media/raid/`), o la biblioteca pierde los archivos. Permisos: correr con el `uid:gid` del usuario `jellyfin` (`id jellyfin`). Rutas reales: Dashboard → Paths.
- Compose de referencia en la doc: imagen `jellyfin/jellyfin`, `user: <uid>:<gid>`, `network_mode: host`, `restart: unless-stopped`, las 4 variables y los 5 volúmenes.

## Verificación
- Antes: backup completo (skill `jellyfin-backup-restore`) + anotar `id jellyfin` y Dashboard → Paths.
- `./tools/jellyfin-migrate-check.sh <compose.yml>` valida que el compose trae las 4 variables, los binds y rutas de media idénticas; no toca ningún servidor.
- Después: arrancar, `GET /System/Info/Public` 200, bibliotecas con conteo de items igual al origen, un play de prueba. Si algo falla: parar, restaurar backup, origen intacto.
