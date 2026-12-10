# Tutorial 46 — Migrar Jellyfin (desde docs oficiales, no video)

Fuente: `jellyfin-docs/general/administration/migrate.md` (upstream 9a73aca). Estado: pasos reconstruidos de la doc oficial. La migración real en CiverPlay NO está probada en este pase — exige backup previo y ventana de mantenimiento; se marca NO VERIFICADO hasta hacerla en staging.

## Objetivo
Mover Jellyfin sin perder biblioteca, usuarios ni estado visto.

## Reglas que no se negocian
1. La DB interna no se copia a ciegas. Emby → Jellyfin por DB no está soportado.
2. Linux → Docker: mismas rutas dentro y fuera del contenedor, o la biblioteca pierde los archivos.
3. Permisos con el `uid:gid` real del usuario `jellyfin` (`id jellyfin`).

## Pasos
1. Backup completo (tutorial 45 / skill `jellyfin-backup-restore`). Anotar Dashboard → Paths y `id jellyfin`.
2. Estado visto y usuarios: script por API según origen (Emby2Jelly o migrate-plex-to-jellyfin), no copia de DB.
3. Linux → Docker: compose con imagen `jellyfin/jellyfin`, `user: <uid>:<gid>`, `network_mode: host`, las 4 variables `JELLYFIN_*_DIR` y los binds de config/data/cache/log + media con ruta idéntica.
4. Validar sin tocar nada: `./tools/jellyfin-migrate-check.sh <compose.yml>` — debe decir MIGRATE-CHECK OK.
5. Arrancar, verificar `GET /System/Info/Public` 200, conteo de items igual al origen, un play de prueba.
6. Si falla: parar, restaurar backup, origen intacto. Reversión: el backup del paso 1.
