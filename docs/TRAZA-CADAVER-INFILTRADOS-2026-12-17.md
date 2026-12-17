# Traza E2E — La novia cadáver e Infiltrados en Miami (2026-12-17)

Medido 2026-12-17 12:53–12:55 MST (America/Ciudad_Juarez), solo lectura.
No se paró/reinició nada, no se tocó CiverCode ni los archivos sin commitear
ajenos (`sources/fuentes.json`, `tools/crawler-archive.py`,
`tools/pipeline-50-espanol.py`). Sin secretos: claves leídas en el nodo por
ruta (`config.xml`/`settings.json`/credenciales de agente en Lenovo), nunca
impresas. No se disparó búsqueda ni descarga de copias no autorizadas.

## Veredicto

| Título | Semáforo | Paso exacto |
|---|---|---|
| La novia cadáver (Corpse Bride, 2005, TMDB 3933) | 🟢 LISTO en CiverPlay | Ya en disco Lenovo `F:\Peliculas\Corpse Bride (2005) (2)\`, audio `spa`, play Range 206. No pasó por Seerr/Radarr/Prowlarr/puente: origen Drive propio/familiar. |
| Infiltrados en Miami (Ride Along 2, 2016, TMDB 323675) | 🔴 NO reproducible | Seerr aprobó y añadió a Radarr **con `searchForMovie=false`**; sin búsqueda activa, solo RSS cada ~30 min (7 ciclos, 0 agarrados). Sin archivo en HP, sin puente, sin ítem en CiverPlay. Única fuente permitida localizada: ficha RTVC, `descargable=false`, sin derechos de descarga. |

## La novia cadáver — fechas de origen y estado

| Fecha (MST salvo nota) | Evidencia |
|---|---|
| 2026-10-15T05:10:51Z | Modificado en Drive según `civerplay-metadata.md` (cuenta `hola_planets`, ruta `CiverCloud_Movies/Corpse Bride (2005)`). |
| 2026-11-21 19:48 | `mtime` del mp4 actual (2.395.572.465 B); `.nfo` 2026-11-21 01:16. |
| 2026-12-10 04:58 | `poster.jpg`/`backdrop.jpg`/`civerplay-metadata.*` generados. |
| 2026-12-10 18:36–18:38 | Descarga a Lenovo: `.civerplay-origen.json` `descargado_en=2026-12-10 18:38:24`, folder `Corpse Bride (2005)`. |
| 2026-12-10 | Verificado folder-por-folder (bloque hola_planets-4, según metadata). |
| 2026-12-16 17:45:33 | `ctime` del mp4 actual y `DateCreated` en Jellyfin (`2026-12-17T00:45:33Z`): archivo vigente indexado/reemplazado ese día. Folder `mtime` 2026-12-16 18:41:38. |
| 2026-12-17 12:54 | Play verificado en vivo (abajo). |

⚠️ Metadata desactualizada: `civerplay-metadata.json` describe 720p /
820.975.920 B, pero el archivo real es **1920×1080, 2.395.572.465 B,
4631,68 s**. No usar la ficha para calidad/tamaño.

Cadena: Seerr `movie/3933` → `mediaInfo=None` (sin solicitud); Radarr: no
está entre sus 9 películas; HP `movies/downloads/downloads-fuentes` y
puente (`manifiesto.json`/`puente.log`): 0 coincidencias. Es decir, entró
por Drive→Lenovo directo, no por el pipeline Seerr→Radarr→puente.

## Infiltrados en Miami — paso exacto donde está atorado

| Hora MST 2026-12-17 | Paso |
|---|---|
| (catálogo) | `sources/catalogo-espanol-oficial.json`: RTVC, `audio_espanol=true` solo por ficha («pista no reproducida»), `licencia=None`, **`descargable=false`**; cosecha: `disponibilidad=anunciada_oficial_no_verificada_vod`. |
| 09:29:01 | Seerr request id 38 creada, status 2 (aprobada), `MEDIA_AUTO_APPROVED`; media id 34 status 3 (procesando), `downloadStatus=[]`. |
| 09:29:03–09:29:16 | Radarr añade id 10 `/movies/Ride Along 2 (2016)`, perfil 7 «Español automático», `monitored=true`, `hasFile=false`; DiskScan: «Movie's folder doesn't exist». Log Seerr: **`addOptions.searchForMovie=false`** ← aquí se corta la cadena: nadie disparó búsqueda. |
| 09:33, 10:03, 10:34, 11:04, 11:35, 12:05, 12:36 | RSS Sync Radarr: 50 releases por ciclo, **grabbed 0** en los 7. |
| 12:53–12:55 | Sigue igual: cola 0, historial de la película `[]`, sin carpeta/archivo en HP, puente 0 coincidencias, CiverPlay 0 ítems. Espera acumulada ≈3 h 26 min. |

Prowlarr: 4 indexers habilitados (Fuentes / Indexers, LimeTorrents,
The Pirate Bay, YTS); a Radarr solo sincronizan 2 (Fuentes / Indexers y
YTS), RSS+auto+interactiva en `true`. Historial Prowlarr: última query
2026-12-17T08:15:49Z (01:15 MST), anterior a la solicitud — ninguna query
por este título. qBittorrent: gate 403 sin sesión (no se intentó login).
No se recomienda activar búsqueda sobre indexers de copias no autorizadas;
la vía permitida exige copia propia o licencia de descarga verificada,
que hoy no existe para este título.

## Evidencia (comandos → resultado)

| # | Comando / sonda | Resultado |
|---|---|---|
| 1 | `git status --short` en video-skills-main | Solo los 3 archivos ajenos conocidos (+ doc ajeno sin commitear); intactos. |
| 2 | Python sobre `sources/catalogo-espanol-oficial.json` (1791) y `cosecha-tv-publica-es.json` (595) | Infiltrados: ficha RTVC, `descargable=false`; La novia cadáver: ausente del catálogo. |
| 3 | SSH mux HP One `hostname; date; uptime; df -h` | `hp-one-ubuntu-server-incus-host`, load 25–32 (saturado, no se cargó más), disco 455 G, 129 G libres (72%). |
| 4 | HP `docker ps` + `ss -tln` | `civerplay-seerr` :5055, `civerplay-radarr` :7878, `civerplay-prowlarr` :9696, `civerplay-qbittorrent` :8080, Fuentes :18798 — todos Up 26 h. |
| 5 | HP API local con clave de `config.xml` (sin imprimirla): Radarr/Prowlarr/Seerr status | 200 en 355/73/424 ms; Radarr 7.0.3, Prowlarr 3.1.0, Seerr 3.5.2. Fuentes `/api/tests` 200 ok (2087 rutas/2010 activas; 1769 únicas). |
| 6 | Radarr `GET /api/v3/movie` | 9 películas; Infiltrados id 10 `hasFile=false added=2026-12-17T16:29:03Z`; Cadáver ausente. Cola `totalRecords=0`; historial película 10 `[]`. |
| 7 | Seerr `GET /api/v1/request`, `/movie/3933`, `/movie/323675`, search | Request 38 aprobada/procesando; Cadáver `mediaInfo=None`; Infiltrados `jellyfinMediaId=None`, `downloadStatus=[]`. |
| 8 | HP `find` en `movies/downloads/downloads-fuentes/civerplay-puente` por ambos títulos | 0 archivos. Puente: manifiesto 17 entradas, último sync 12:43 (Misión H2O), `errores=1` de otro frente — no tocado. |
| 9 | Logs Radarr/Seerr/Prowlarr (grep título) | Alta 09:29 sin búsqueda (`searchForMovie=false`); RSS 7×50/0; Prowlarr sin query del título. |
| 10 | SSH mux Lenovo Python: discos + `F:\Peliculas` (167 dirs) | F: 1000 GB, 566 GB libres. Único match: `Corpse Bride (2005) (2)`; Infiltrados/Ride Along: 0 en F:/I:. |
| 11 | Lenovo `ffprobe` mp4 Cadáver | h264 1920×1080 `spa`, audio aac 2ch **`spa`**, 4631,68 s, 2.395.572.465 B. |
| 12 | Lenovo CiverPlay API (login agente, logout 204): `System/Info/Public`, búsqueda, stream Range 1 MiB | CiverPlay 12.4.0, 200 en 1–201 ms; Cadáver 1 ítem (TMDB 3933), búsqueda 28–2650 ms, **play 206 en 25 ms y 12 ms** (2 lecturas), `Content-Range` correcto; Infiltrados/Ride Along: total 0. |
| 13 | HP `curl` HTTPS públicos | jellyseerr 307 0,49 s; radarr/prowlarr 302 0,52 s; civerplay.com 302 0,36 s (gates vivos). |

## Siguiente paso (sin descargar copias no autorizadas)

1. Cadáver: nada que descargar; opcional refrescar metadata (720p→1080p) y
   renombrar folder sin el «(2)» con respaldo — frente dueño de biblioteca.
2. Infiltrados: conseguir copia propia/licencia de descarga con audio
   español y meterla por la vía permitida (disco HP `downloads-fuentes`
   → `movies` → puente → CiverPlay), o dejar la solicitud en espera
   documentada. Corregir en Seerr/Radarr el `searchForMovie=false` solo
   para fuentes permitidas; no usar YTS/TPB/LimeTorrents para este título.
