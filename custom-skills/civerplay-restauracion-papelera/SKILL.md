---
name: civerplay-restauracion-papelera
description: "Restauración de películas desde la papelera de Google Drive: listar papelera, distinguir película única sin gemelo (restaurar, nunca borrar) de duplicado con gemelo vivo exacto (no restaurar), PATCH trashed=false por ID, verificación ffprobe + TMDB y alta nueva en la DB. Usar cuando haya contenido en papelera o tras un borrado en masa."
---

# CiverPlay — Restauración desde papelera

Restaura películas que están en la papelera de Drive y no existen en
ningún otro lado. La regla es simple: **lo único se restaura, nunca se
borra; lo duplicado con gemelo vivo exacto no se restaura.**

Estado 2026-12-10 00:51 MST: **4/4 películas únicas restauradas**
(ver abajo). Total DB tras el alta: 10.618 folders, 5.155 con video.

## Por qué hay películas en la papelera (causa raíz)

Bug de carpetas duplicadas: el inventario atribuyó los archivos de ambos
gemelos a la primera fila, dejando la segunda con `video_archivo=NULL`
aunque su carpeta sí tenía el `.mp4`. Esa segunda fila se clasificó "sin
video" y se mandó a papelera en el borrado en masa. Mismo patrón del
incidente de las 11 carpetas con video borradas por error el 2026-12-09
(detalle en `INCIDENTE-borrado-11-duplicados-con-video-2026-12-09.md`):
en los 11 casos el gemelo con video seguía vivo — ningún título único se
perdió, solo copias redundantes.

## Paso a paso

1. **Listar la papelera por cuenta** (Drive API `files.list` con
   `q=trashed=true`, o `rclone lsjson --drive-trashed-only`): nombre,
   `drive_folder_id`, tamaño, fecha. Medir también `rclone about`
   (cuota/usado/trashed). Papeleras medidas 2026-12-09: miguel 3,017 GiB
   (13 objetos), nubeplay7 2,299 GiB (4 objetos), fer 680 MiB (3 objetos).
2. **Clasificar cada objeto, uno por uno, con evidencia:**
   - **ÚNICO (restaurar):** no hay carpeta viva con el mismo contenido
     ni fila en DB. Señales: el nombre no aparece en ninguna cuenta viva
     y no hay fila con ese `drive_folder_id` ni ese título+año.
   - **DUPLICADO con gemelo vivo exacto (NO restaurar):** la carpeta
     viva contiene el mismo `.mp4` con el **mismo tamaño exacto en
     bytes**. Mismo nombre no basta: el tamaño tiene que coincidir al
     byte. Si el tamaño difiere aunque sea en 1 byte (p. ej. `.nfo` de
     439 B vs gemelo de 442 B), NO es gemelo exacto: no se borra ni se
     descarta, se deja para revisión.
   - No tocar: `test_connectivity`, `TEST-Manual-20261209`,
     `TEST-PAPELERA` (artefactos de pruebas de otros agentes).
3. **Restaurar el único** por API Drive: `PATCH files/{id}
   {"trashed": false}` **por ID, nunca por nombre**. Verificar después:
   `trashed: false` en la respuesta.
4. **Verificar el contenido restaurado:** `rclone lsjson` del folder
   (mp4 del tamaño exacto + `movie.nfo`), reproducibilidad con ffprobe
   a fragmento (15 MB, build estático en fleet-5), e identificación TMDB
   es-MX (llave válida key[1]).
5. **Alta nueva en la DB:** fila nueva con `estado='pendiente'`,
   `reproducible='sí'`, `tmdb_id`, título/año, sinopsis, elenco,
   director, géneros, rating/votos, `poster_url`/`backdrop_url`,
   `tiene_poster=0`, `tiene_backdrop=0`, `num_archivos`,
   `tiene_nfo=1`, `nota_inventario` con el motivo. Guardar el metadata
   JSON en `bloques/restauracion/restauracion-*-civerplay-metadata.json`.
6. **Póster/backdrop:** descargarlos de TMDB y guardarlos en fleet-5
   (p. ej. `/home/ec2-user/civerplay-inspeccion/restaurar-4/`). Si la
   cuenta sigue sobre cuota (403), **no insistir**: se re-suben cuando
   haya cuota (ver skill `civerplay-migracion-cuentas`). La metadata
   `.md`/`.json` en Drive también espera cuota.
7. **Regenerar `data.json` + `files.json`** y dejar constancia para la
   publicación del tablero. Respaldo previo de la DB
   (`civerplay-drive.db.bak-<fecha>-restauracion`).

## Las 4 restauradas (ejemplo real, 2026-12-10 00:51 MST)

| Película | Cuenta | Video | ffprobe | TMDB |
|---|---|---|---|---|
| LA ULTIMA CRUZADA (1989) | miguel | 741.911.566 B | h264 1164x480, aac, 7324 s | 89 |
| A Traves De Tu Mirada (2024) | miguel | 631.387.916 B | h264 854x480, aac, 6311 s | 1139566 |
| M3Gan (2022) | nubeplay7 | 1.930.421.125 B | h264 1920x804, aac, 7224 s | 536554 |
| VIERNES 13 (1980) | nubeplay7 | 538.313.790 B | h264 868x480, aac, 5630 s | 4488 |

Filas nuevas en DB: ids 10615–10618. Los 8 pósteres/backdrops
descargados en fleet-5; sus 8 subidas dieron 403 por cuota.

## Los 3 inciertos resueltos (ejemplo de NO restaurar)

| Archivo en papelera | Veredicto | Evidencia |
|---|---|---|
| miguel `happiness charge precure (18) (2014).mp4` 224.968.003 B | Duplicado, NO restaurar | La carpeta viva (18) tiene el mismo .mp4, mismo tamaño exacto |
| fer `happiness charge precure (47) (2014).mp4` 221.481.450 B | Duplicado, NO restaurar | La carpeta viva (47) tiene el mismo .mp4, mismo tamaño exacto |
| fer `KiraKira PreCure a la Mode (46) (2017).mp4` 201.919.736 B | Duplicado, NO restaurar | La carpeta viva (46) tiene el mismo .mp4, mismo tamaño exacto |

Ojo: la carpeta viva (47) fer contiene además `(8).mp4` y la viva (46)
además `(40).mp4` — mismo bug de atribución de duplicados de la DB
(`video_archivo` apunta al gemelo equivocado). Anotarlo, no "corregirlo"
a ciegas.

## Qué NO hacer

- **Nunca vaciar una papelera sin listar y clasificar antes.** Las
  papeleras contienen películas reales con video. Vaciarla tampoco
  resuelve la cuota (solo ~3 GiB / 2,3 GiB / 680 MiB de aire contra
  cientos de GiB de sobre-cuota).
- Nunca borrar permanente lo único. El borrado permanente es SOLO para
  duplicados con gemelo vivo verificado (mismo nombre + mismo tamaño
  exacto) y con doble confirmación.
- Nunca restaurar por nombre: siempre por `drive_folder_id`.
- No renombrar ni tocar el archivo restaurado hasta verificarlo entero
  (p. ej. M3Gan: ffprobe 120 min vs TMDB 102 min — reproducible, pero
  revisar con el archivo completo cuando haya ancho de banda).
- Nada en `/tmp`, nada en `C:`. Sin secretos en informes, repo ni logs.

## Dónde está cada cosa

| Qué | Dónde |
|---|---|
| Informe completo | `~/workspace/civerplay-inspeccion-drive/restauracion-cuota-final-2026-12-10.md` |
| Papeleras con veredicto por archivo | `papeleras-inventario-2026-12-09.md` |
| Incidente 11 duplicados | `INCIDENTE-borrado-11-duplicados-con-video-2026-12-09.md` |
| Metadata restauradas | `bloques/restauracion/restauracion-*-civerplay-metadata.json` |
| Pósteres en espera | fleet-5 `/home/ec2-user/civerplay-inspeccion/restaurar-4/` |
| Scripts | `tmdb-detalles.py`, `tmdb-creditos.py`, `restaurar-4-poster.py` |
| Logs borrado cuota | fleet-5 `restauracion-cuota-log-{miguel,fer}.jsonl` |
