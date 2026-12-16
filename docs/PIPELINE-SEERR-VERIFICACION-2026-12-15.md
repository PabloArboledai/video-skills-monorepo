# Pipeline Seerr → CiverPlay — verificación tramo por tramo (2026-12-15 23:36 MST)

Sonda: `tools/pipeline-verificar.py` corrida en HP One (API keys leídas de
`config.xml` local, nunca impresas).

| Tramo | Evidencia en vivo | Estado |
|---|---|---|
| Seerr solicitudes | #35 El club de la lucha (tmdb 550) y #36 El mentalista (tmdb 5920), usuario admin id 2 | 🟢 creadas |
| Aprobación | #36 aprobada 23:34 MST; #35 quedó FAILED por timeout 10 s de la API de Radarr bajo carga HP One (log Seerr 06:34:34 UTC) | 🟡 corregido abajo |
| Seerr → Radarr | Fight Club no estaba en Radarr (6 películas). Reintento API: lookup OK, POST 201, id 8, monitoreada, `hasFile=false`, `/movies/Fight Club (1999)`, sin búsqueda | 🟢 corregido |
| Seerr → Sonarr | The Mentalist id 3, monitoreada, 7 temporadas, 0/151 episodios con archivo, `/series/The Mentalist` | 🟢 |
| preventSearch | `true` en Radarr y Sonarr de Seerr: las solicitudes NO disparan búsqueda (`searchNow:false` en log) | 🟠 por diseño de la prueba; sin esto no descarga |
| Prowlarr → Radarr/Sonarr | Indexers sincronizados (YTS→Radarr, LimeTorrents→Sonarr, fullSync/addOnly) pero health: todos los indexers no disponibles >6 h; Prowlarr avisa Radarr no disponible >6 h | 🔴 indexers caídos; son de copias no autorizadas, no se reparan ni se usan |
| qBittorrent | Cliente habilitado en Radarr y Sonarr; API sin auth 403 (normal); colas Radarr/Sonarr vacías | 🟡 sin descargas |
| Importación | Sin archivos: `hasFile=false`, 0 episodios, rootfolders `/movies` y `/series` accesibles, 210 GB libres | 🟠 nada que importar |
| Puente HP One → Lenovo | Cron cada 5 min con flock, log `puente fin cambios=0` repetido 23:38 MST | 🟢 vivo, sin cambios |
| Biblioteca Lenovo | Sin carpeta Fight Club en `F:\Peliculas` ni Mentalist en `I:\Series` | 🟠 no llegó nada |
| CiverPlay | 12.4.0, `System/Info/Public` 200 desde HP One y Lenovo; notificación MediaBrowser onDownload/onUpgrade activa en Radarr/Sonarr | 🟢 listo para escanear |
| Play | Sin archivo no hay play que verificar | 🔴 no afirmado |

## Corrección aplicada (reversible)
- Fight Club agregada a Radarr (id 8, monitoreada, sin búsqueda).
- Seerr DB: solicitud #35 FAILED → aprobada (status 2), media enlazada
  `externalServiceId=8`. Respaldo previo:
  `~/jellyseerr/config/db/db.sqlite3.bak-pipeline-20261215` en HP One.
- Reversión: borrar la película de Radarr y restaurar el respaldo DB.

## Por qué no se descargó nada (honesto)
1. `preventSearch=true` en Seerr: nunca se buscó.
2. Los únicos indexers configurados son públicos de copias no autorizadas
   (YTS, LimeTorrents, The Pirate Bay) y llevan >6 h caídos según health.
   No se configuran ni reparan indexers para copias no autorizadas.
3. Sin descarga no hay importación, puente ni play. El tramo
   importación→puente→biblioteca→play ya se probó con archivo propio
   (Prueba Puente Automatizacion, play 206).
