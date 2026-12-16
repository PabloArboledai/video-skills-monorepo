# Pipeline completo Seerr → CiverPlay con fuente legítima (2026-12-16)

Orden Rubén 11:20 MST: pipeline completo de todo, sin romper su trabajo.
Los indexers que él ponga manualmente quedan intactos: el monitor es
solo lectura y no se contempla ningún indexer inactivo.

## Resultado E2E real (película + serie al disco físico, play verificado)

| Tramo | Evidencia medida 2026-12-16 ~11:21–11:52 MST | Estado |
|---|---|---|
| Seerr pedidos | Night of the Living Dead y Ozzie & Harriet ya solicitados/aprobados (prueba 5+5); usuario admin con auto-aprobación (permisos 930 = admin+auto-approve película/serie) | 🟢 |
| Radarr/Sonarr | Night id 5 monitoreada; Ozzie & Harriet id 24 monitoreada | 🟢 |
| Fuente legítima | Archive.org marca dominio público CC0/PD: `NightOfTheLivingDead1968ColorizedGeorgeA.Romero` (251.662.382 B) y `Ozzie-Harriet--The_Gadget` S04E13 (31.015.289 B) | 🟢 |
| Descarga | Directa HTTPS Archive.org a HP One `downloads-legitimos/`, tamaño exacto vs metadata, sha256 `7bf223da…` película / `faa87f17…` episodio. Sin indexers, sin qBittorrent para copyright | 🟢 |
| Importación | Nombre canónico en rootfolder + RescanMovie/RescanSeries HTTP 201; Radarr `hasFile=true sizeOnDisk=251662382`, Sonarr episodio S04E13 con archivo | 🟢 |
| Puente HP One→Lenovo | Película sync sha256 verificado; serie no sincronizaba porque el puente instalado solo tenía par películas: actualizado a versión repo películas+series (respaldo `.bak-20261216-solo-movies`), sync serie sha256 verificado, cambios=1 | 🟢 corregido |
| Disco físico Lenovo | `F:\Peliculas\Night of the Living Dead (1968)\…mp4` y `I:\Series\The Adventures of Ozzie & Harriet (1952)\Season 04\…S04E13…mkv` | 🟢 |
| Escaneo CiverPlay | `/Library/Media/Updated` dirigido HTTP 204 ambas rutas; indexados con metadata/portada | 🟢 |
| Play | Película PLAY HTTP 206 1024 B desde `F:\Peliculas`; episodio PLAY HTTP 206 1024 B desde `I:\Series` | 🟢 |
| Captura | Detalle película desktop+móvil en Lenovo `C:\Users\Usuario\evidencia-pipeline-20261216\2026-12-16-115030-base\`; copia [detalle-night.jpg](evidencia-pipeline-2026-12-16/detalle-night.jpg). Calidad honesta: 360p H264 (copia PD) | 🟢 |

## Monitor salud indexers/plataformas (solo lectura)

`tools/monitor-salud-indexers.py`: NO borra, NO desactiva, NO configura,
NO repara indexers, NO dispara búsquedas ni descargas. Reporta
activo/inactivo para no contemplar inactivos. Medido: Seerr, Radarr,
Sonarr, Prowlarr, qBittorrent y CiverPlay activos HTTP 200; en
Radarr/Sonarr los indexers sincronizados figuran deshabilitados
(inactivos, no se contemplan); en Prowlarr figuran habilitados sin
avisos de salud. Quedan exactamente como están.

## Watchdog pipeline

`tools/pipeline-watchdog.sh` instalado en HP One
`~/civerplay-pipeline/` + cron cada 15 min (crontab respaldado
`crontab-antes-20261216.txt`): monitor salud → pipeline legítimo
idempotente → puente. Primera corrida 11:42 MST: monitor OK,
pipeline legítimo OK, puente OK. Detecta pedidos legítimos atorados
y repara solo el tramo legítimo.

## Fight Club / El mentalista

Quedan monitoreados en Radarr (id 8) y Sonarr (id 3), solicitudes
Seerr aprobadas, sin archivo: no hay fuente legítima de descarga para
ellos y no se configuran ni usan indexers de copias no autorizadas.
`preventSearch=true` en Seerr se mantiene para no disparar búsquedas
en indexers manuales; la búsqueda/descarga automática del pipeline es
solo el catálogo legítimo Archive.org PD de `tools/pipeline-legitimo.py`.

## Herramientas

- `tools/pipeline-legitimo.py` — descarga PD + importación + verificación
- `tools/monitor-salud-indexers.py` — salud solo lectura
- `tools/pipeline-watchdog.sh` — cron 15 min HP One
- `tools/pipeline-verificar-play.py` — escaneo dirigido + play 206 Lenovo
- `tools/pipeline-estado-corto.py` — estado Radarr/Sonarr/Seerr sin secretos
