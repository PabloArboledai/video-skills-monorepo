---
name: civerplay-inventario-verificacion
description: "Verificación folder por folder del inventario CiverPlay en Google Drive (5 cuentas, 10.618 folders): listar, identificar el video principal, ffprobe a fragmento, idioma por Whisper, TMDB es-MX, póster/backdrop, renombre seguro, metadata md+json por folder, DB, progreso y bloques de 100. Usar cuando haya que verificar folders, continuar un bloque o lanzar el siguiente."
---

# CiverPlay — Verificación folder por folder

Verifica cada folder de película en Google Drive, uno por uno, y deja en
cada folder su `civerplay-metadata.md` + `civerplay-metadata.json`, con el
video comprobado, el idioma real del audio, la identificación TMDB en
español y el póster/backdrop. Nada se afirma sin evidencia en vivo.

Estado 2026-12-10 01:03 MST: **10.618 folders, 5.155 con video**,
verificados_ok 198, con_póster 1.472. Bloque 3 cerrado (210/1.641 hola);
bloques 4 (211–310), 5 (311–410) y 6 (411–510) en paralelo.

## Cuentas y orden (no cambiarlo)

| Cuenta | Folders | URL raíz |
|---|---|---|
| hola_planets | 1.641 | `CiverCloud_Movies` |
| miguel_martinez | 2.748 | raíz de la cuenta |
| nubeplay7 | 790 | raíz de la cuenta |
| calamaro_andres | 2.348 | raíz de la cuenta |
| fer_eduardo | 3.087 | raíz de la cuenta |

Orden de trabajo: hola_planets → miguel_martinez → nubeplay7 →
calamaro_andres → fer_eduardo. `civer_multicloud_movies` NO es una sexta
carpeta: es el alias/unión de las 5, sin URL única.

## Modelo de trabajo (orden de Rubén)

- **Lenovo es la casa:** `F:\civerplay-inventario\` (disco F: MEDIA-1TB).
  Todo el código, la DB, el inventario y el tablero viven ahí. GitHub es
  el respaldo de código. **fleet-5 es SOLO worker efímero:** se le pasa
  solo lo necesario para el lote, hace el trabajo pesado (rclone lsjson,
  ffprobe, Whisper, TMDB) y TODO el resultado regresa a Lenovo
  inmediatamente después de cada lote. Nada vive solo en AWS.
- **Relevo por Lenovo:** si fleet-5 muere a mitad de un lote, el siguiente
  worker retoma desde la DB y el progreso que ya están en Lenovo, no desde
  fleet-5.
- Trabajo local: `~/workspace/civerplay-inspeccion-drive/` (esta VM).
  Trabajo en fleet-5: `/home/ec2-user/civerplay-inspeccion/`.
- **Nada en `/tmp`, nada en `C:`** en ningún servidor. Nada en D: de
  Lenovo (casi lleno). Solo F: en Lenovo.

## Paso a paso por folder

1. **Listar el contenido** con `rclone lsjson` del folder. Identificar el
   video principal. Ignorar: `.ts` de código, `.bin`, `.mts`,
   samples/trailers si no son la película.
2. **Leer el `.nfo` si existe, pero NO fiarse de él.** Los `.nfo` son
   plantilla genérica de Civer (título = nombre del folder, runtime 105,
   rating 7.0, géneros Acción/Aventura en todos). Tampoco fiarse de la
   etiqueta interna del mp4 (dice cosas como "SAGA DE PELICULAS -
   archive.org" que no corresponden al contenido).
3. **Reproducibilidad con ffprobe a un fragmento, sin bajar la película
   completa.** En fleet-5: `rclone serve http 127.0.0.1:18081` para
   muestreo por rangos + ffmpeg estático 7.0.2. Duración > 0, video y
   audio válidos. Si no reproduce, registrar el error exacto. **Nunca
   decir que reproduce sin ffprobe/playback real.**
4. **Idioma del audio con Whisper** (faster-whisper tiny/base, 3 muestras
   de 30 s al 10%/45%/80%): español latino / castellano / inglés / otro /
   muda / sin datos, con evidencia y confianza. El dialecto se decide por
   marcadores léxicos ("vosotros", "vale", "tío" → castellano; "carro" →
   latino) con decisión **determinista por suma de probabilidades** y
   prioridad de idiomas — nunca `max(set, key=count)`, que no es
   determinista por hash randomization (bug real del bloque 2: 17
   etiquetas corregidas). Muda: pista silenciosa (volumedetect ~-91 dB)
   o música sin diálogo.
5. **Identificación TMDB es-MX:** título, año, título original, sinopsis
   en español, elenco, director, géneros, póster, backdrop y TMDB ID.
   Sin sinopsis es-MX → "sin datos", nunca inventada.
6. **Póster/backdrop:** si falta `poster.jpg` o `backdrop.jpg`,
   descargarlos de TMDB y subirlos al folder. Si ya hay uno correcto, no
   tocarlo. Eventos deportivos sin TMDB: NO inventar póster (backdrop =
   fotograma del video si hace falta).
7. **Renombrar SOLO si la identificación es segura**, formato
   `Título (Año) [Idioma]`, p. ej. `REC (2007) [Español Castellano]`.
   Con duda → a dudosos con propuesta, sin renombrar. Nunca renombrar a
   ciegas. El renombre es `rclone moveto` (movimiento en servidor, mismos
   IDs de Drive verificados antes/después).
8. **Metadata en cada folder:** `civerplay-metadata.md` +
   `civerplay-metadata.json` con título, título original, año, tmdb_id,
   sinopsis en español latino, elenco, director, géneros, duración,
   idioma de audio, subtítulos, reproducible sí/no, error, archivo,
   tamaño, formato, resolución, codecs, póster URL, backdrop, cuenta
   Drive, ruta original, fecha y bloque. Sin inventar: `sin datos` donde
   no haya dato.
9. **Upsert a la DB** con `upsert_folder.py` (ver abajo) y actualizar
   `progreso.json`. Bloques de 100, con informe por bloque en
   `bloques/bloque-<cuenta>-<n>.md` + índice y progreso con resume.
10. **Sync a Lenovo + GitHub** al cerrar cada lote: DB, CSVs, informes y
    scripts nuevos regresan a Lenovo de inmediato (verificar
    conteo/sha256) y el código a GitHub con recibo
    (`git ls-remote` == HEAD).

## Comandos (desde `~/workspace/civerplay-inspeccion-drive/` o `F:\civerplay-inventario\`)

```bash
# Reconstruir la DB desde los lsjson
python3 build_db.py
# Escribir un folder verificado (lo corre el agente de inspección por folder)
python3 upsert_folder.py bloques/rec-2007-civerplay-metadata.json --bloque hola_planets-1
# Nombres duplicados: con ID de Drive (los nombres se repiten: 30 nombres, 60 filas)
python3 upsert_folder.py bloques/x.json --bloque hola_planets-2 --drive-id <id>
# Regenerar CSVs + tablero/data.json
python3 export_all.py
python3 build_tablero.py
```

Scripts reutilizables en fleet-5 (`/home/ec2-user/civerplay-inspeccion/`):
`inspect-head.sh`, `lang-all.py`, `detect-long2.py`, `tmdb-fetch.py`,
`tmdb-search.py`, `finish-one.sh`, `dialect.py`, `b3-driver.py`,
`b3-loop.py`, `b3-finish.py`, `b3-close.py`. Copias locales en
`~/workspace/civerplay-inspeccion-drive/` (`b3-*.py`, `b2-*.py`).

## DB (`civerplay-drive.db`, SQLite)

Tablas: `folders` (1 fila por folder real, clave Drive folder ID),
`files` (1 fila por archivo), `runs` (cada pasada). Esquema en
`schema.sql`; construcción desde lsjson con `build_db.py`.

**Bug conocido y corregido (2026-12-10, commit `c84f5e534`):**
`upsert_folder.py` dejaba `files.folder_id=NULL` en filas nuevas porque
`drive_folder_id = fr[0] if fr else drive_id` no contempla `fr=(None,)`.
La forma correcta es `fr[0] if fr and fr[0] else drive_id`. Si un upsert
deja `folder_id` NULL, es este bug: corregirlo y re-correr el upsert.

**Duplicados:** la DB distingue carpetas homónimas por Drive folder ID;
los archivos de homónimas van fusionados en la primera fila hermana
(lsjson no trae parent ID) y se anota en `nota_inventario`. El upsert
acepta `--drive-id` para desambiguar. **Nunca borrar por nombre.**

## Reglas (órdenes de Rubén)

- No tocar `Backups_Cluster_Master` ni los `.ts` de código.
- No tocar el Marvel local `F:\Peliculas` (47 películas).
- Todo en español latino. Bloques de 100 con reporte, índice y progreso.
- Regla vigente solo-portada+reproducibles: solo quedan las que tienen
  portada y reproducen; lo demás lo decide el backfill (ver skill
  `civerplay-backfill-posteres`) y la restauración (ver skill
  `civerplay-restauracion-papelera`).
- **Lo que ya corre no se para, no se reinicia y no se pivota.** Un
  agente que retoma algo a medias relee todo, verifica si otro ya lo
  terminó (si lo terminó, lo registra y cierra, NO lo rehace) y verifica
  si lo dejado está roto o a medias.
- **Nada en `/tmp`, nada en `C:`. Sin secretos** (claves, tokens) en
  informes, repo ni logs. Las claves solo viven en memoria/en runtime.
- Las llaves TMDB se usan solo en memoria, nunca se imprimen ni se
  guardan. La llave válida es la de índice 1 (ver skill
  `civerplay-backfill-posteres`).

## Dónde está cada cosa

| Qué | Dónde |
|---|---|
| Trabajo local | `~/workspace/civerplay-inspeccion-drive/` |
| Canónico Lenovo | `F:\civerplay-inventario\` |
| DB | `civerplay-drive.db` (+ `schema.sql`, `build_db.py`, `upsert_folder.py`, `export_all.py`) |
| lsjson crudo por cuenta | `inventario/<cuenta>-2026-12-09.json` |
| Índices | `indice-global.csv`, `indice-<cuenta>.csv`, `<cuenta>-lista.txt` |
| Informes por bloque | `bloques/bloque-<cuenta>-<n>.md`, `bloques/b2/`, `bloques/b3/` |
| Progreso | `progreso.json` (lo escribe el agente de inspección; no reescribir) |
| Análisis | `analisis-completo-2026-12-09.md` (`analisis.py`) |
| GitHub | `PabloArboledai/kaggle-models-monorepo`, rama `civerplay-inventario` |
| Respaldo Drive | `calamaro_andres:Backups_Cluster_Master/CiverPlay-Inventario/2026-12-09/` |
