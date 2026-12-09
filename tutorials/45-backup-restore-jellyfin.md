# Tutorial 45 — Backup y Restore de Jellyfin (desde docs oficiales, no video)

Fuente: `jellyfin-docs/general/administration/backup-and-restore.md` (upstream 9a73aca) + `jellyfin-docs/api/system.md`. Estado: pasos reconstruidos de la doc oficial, NO probados contra un restore real en CiverPlay en este pase — la restauración real exige snapshot previo en Lenovo y se marca NO VERIFICADO hasta hacerlo.

## Objetivo
Dejar CiverPlay respaldado antes de cualquier actualización, y saber restaurarlo.

## Por qué importa
Jellyfin no tiene downgrade. Si arranca con versión nueva y algo se corrompe, solo un backup devuelve a la versión anterior.

## Pasos
1. Hora de baja actividad, sin escaneo activo. Verificar espacio: al menos 5 GB libres en la carpeta de backups.
2. Respaldo integrado: Dashboard → Backups → Create Backup → Database (+ Metadata/Subtitles/Trickplay si se quiere) → Create. El zip queda en la carpeta de backups (ver rutas en la skill `jellyfin-backup-restore`).
3. Verificar con evidencia: `./tools/jellyfin-backup.sh check --dir <ruta>` — debe listar el zip de hoy con tamaño > 0.
4. Alternativa API: `POST /Backup/Create` con `Authorization: MediaBrowser Token="<key>"`.
5. Restaurar (solo con snapshot previo y en ventana de mantenimiento): Dashboard → Restore, o `jellyfin --restore-archive RUTA_AL_ZIP`. El servidor reinicia y queda no disponible.
6. Manual (si el integrado falla): parar Jellyfin, copiar data + config con fecha/versión, arrancar; para restaurar, parar, mover lo actual a `.bak`, copiar el backup, arrancar.

## Verificación
- Zip de hoy existe y `jellyfin-backup.sh check` lo lista.
- Reversión: el backup mismo + `.bak` de lo actual, sin borrar hasta verificar arranque.
