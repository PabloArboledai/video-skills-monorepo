---
name: civerplay-backfill-posteres
description: "Backfill de pósteres y backdrops desde TMDB para los folders con video del inventario CiverPlay: targets desde la DB, llave TMDB válida, modo upload vs modo identifica cuando hay cuota 403, pase difuso, listas sin_tmdb y vigilante que solo observa. Usar cuando haya folders con video sin póster/backdrop o para completar los identificados pendientes de subida."
---

# CiverPlay — Backfill de pósteres/backdrops

Sube `poster.jpg` y `backdrop.jpg` desde TMDB a cada folder con video
que no los tenga. Donde no hay cuota para subir, identifica y guarda el
TMDB en la DB para un pase solo-subida posterior, sin quemar tiempo en
subidas que van a dar 403.

Estado 2026-12-10 00:27 MST (relevo completado): **133 pósteres + 118
backdrops subidos** (251 archivos); con_póster 1.402 (era 1.268);
sin_póster con video 3.749; **924 identificados pendientes de subida por
cuota**; **2.812 sin_tmdb** tras el pase difuso.

## La llave TMDB (verificado, no inventado)

De las 4 llaves del DOC, **solo la de índice 1 (`key[1]`) es válida**
(verificado con `movie/550`: key[1] OK "Fight Club"; key[0], key[2] y
key[3] dan 401 Unauthorized). El 401 del primer intento (691 fallos en
nubeplay7, 662 en fer) se resolvió usando solo key[1].

- La llave se usa **solo en memoria**, nunca se imprime ni se guarda en
  informes, repo ni logs. Los scripts la leen del DOC en runtime
  (`poster-relevo.py` la extrae por regex y usa `KEYS[key_idx]`).
- Si TMDB devuelve 401, verificar las llaves antes de seguir: no
  re-correr workers con una llave muerta.

## Paso a paso

1. **Targets frescos desde la DB** (nunca de un listado viejo):
   folders con video (`video_archivo` no nulo), vivos (estado no en
   `papelera`/`eliminado`), sin póster y/o sin backdrop. Script:
   `poster-relevo-targets.py` → `poster-relevo-targets-<cuenta>.json`.
2. **Un worker por cuenta, en paralelo** (5 cuentas, 3 hilos c/u) en
   fleet-5. Scripts: `poster-backfill-worker.py` (primer intento) y
   `poster-relevo.py` (relevo, con match exacto + difuso + modo
   identifica). Logs: `poster-backfill-2026-12-09-<cuenta>.jsonl`,
   `poster-relevo-2026-12-10-<cuenta>.jsonl`.
3. **Por target:** buscar en TMDB (exacto título+año primero; luego
   pase difuso, ver abajo). Si hay match seguro: descargar póster
   (`https://image.tmdb.org/t/p/w500/...`) y backdrop (`/t/p/w780/...`).
4. **Subir al folder en Drive** con rclone (`poster.jpg`, `backdrop.jpg`).
   **Verificar cada subida con lsjson**: el archivo debe aparecer en el
   folder tras subir. 0 fallos tolerados sin anotar.
5. **Actualizar la DB por folder**: `tmdb_id`, `poster_url`,
   `backdrop_url`, `tiene_poster=1` / `tiene_backdrop=1`.
6. **Regenerar `data.json` + `files.json`** (`export_all.py` +
   `build_tablero.py`, rc=0) por lote, no solo al final.
7. **Listas sin_tmdb:** escribir `poster-sin-tmdb-<fecha>-<cuenta>.json`
   con los que no emparejaron. Las listas viejas quedan como auditoría.

## Modo upload vs modo identifica (la cuota manda)

Antes de subir a una cuenta, medir con `rclone about <cuenta>:`:

| Cuenta | Cuota | Estado 2026-12-10 |
|---|---|---|
| hola_planets | 5 TiB | 348 GiB libres — sube normal |
| calamaro_andres | 5 TiB | 3,4 TiB libres — sube normal |
| miguel_martinez | 15 GiB | usado 1,357 TiB — **403 en cada subida** |
| nubeplay7 | 15 GiB | usado 619 GiB — **403 en cada subida** |
| fer_eduardo | 15 GiB | usado 553 GiB — **403 en cada subida** |

- **Modo upload** (hola, calamaro): identificar + subir + verificar.
- **Modo identifica** (miguel, nubeplay7, fer): identificar y guardar
  `tmdb_id` + `poster_url`/`backdrop_url` en DB con `tiene_poster=0`.
  Un pase solo-subida los completa cuando haya cuota, **sin re-llamar a
  TMDB**. No quemar ~1 h por cuenta reintentando subidas con 403: al
  confirmarse el 403 en cada subida, parar el worker y pasar a identifica.
- **Vaciar la papelera NO resuelve la cuota** (comprobado empírico
  2026-12-10: se liberaron ~1,71 GiB y subir 1 KB a miguel siguió dando
  403, 3/3 intentos). Solo lo resuelve migrar la cuenta entera a
  calamaro (ver skill `civerplay-migracion-cuentas`) o subir el plan.

## Pase difuso (estrategias que resolvieron, relevo 00:27 MST)

De 1.125 identificaciones del relevo: exacta 431, S6 (título exacto sin
importar año) 274, previa (log anterior) 106, S3 (año ±1) 104, S5 (typo
de 1-2 letras) 64, exacta-tv 63, S2 (título limpio + año) 37, T1 (TV
nombre exacto) 28, T2 (TV top-1 + tokens) 9.

- Normalizar el nombre antes de buscar: quitar `✔`, `1080p`, `BluRay`,
  grupo, sufijos de calidad, dobles espacios, emojis.
- Series y episodios (PreCure, `S 1`): buscar en **TMDB TV**, no en
  Movies, y emparejar serie + temporada/episodio.
- Solo emparejamientos seguros (título + año ±1, o título + director, o
  título + elenco). Ante duda, a sin_tmdb, nunca a un match inventado.

## Los 2.812 sin_tmdb (qué son, qué hacer)

Desglose aproximado tras el pase difuso: ~380 episodios PreCure/TV,
~62 religiosos/biblia, ~59 series (S 1 / temporada), ~15 deportes (vs /
Mundial), ~2.296 resto (nombres con sufijos raros, títulos sin entrada
TMDB, contenido no catalogado).

- **NO borrar ningún folder en el backfill.** Quedan en lista para la
  regla de Rubén (solo quedan las que tienen portada y reproducen).
- El pase profundo (título solo sin año, limpieza agresiva, TMDB TV) es
  el siguiente paso; lo que al final quede sin identificar es lo que irá
  a papelera, con la lista por categoría y evidencia, nunca a ciegas.

## El vigilante (solo observa, nunca borra)

`backfill-watch.py`: cada 10 min consulta la DB y anota cuántos folders
CON VIDEO vivos siguen sin póster (`tiene_poster=0`) y cuántos no
reproducibles hay. Cuando el conteo de sin-póster no cambia en 6
lecturas seguidas (1 h), escribe `LISTO` en `backfill-watch.list` —
señal de que el backfill terminó o se atascó. **La decisión de mandar a
papelera la toma el agente principal**, verificando además que el agente
de pósteres haya cerrado su turno. El vigilante no borra nada.

```bash
python3 backfill-watch.py   # corre en bucle; log backfill-watch.log
```

## Qué NO hacer

- No usar una llave TMDB sin verificarla primero (401 = horas perdidas).
- No subir a cuentas sin cuota (403 en bucle). Modo identifica.
- No borrar folders sin_tmdb desde este frente.
- No re-llamar a TMDB para los ya identificados: el pase solo-subida usa
  las URLs guardadas en DB.
- No vaciar papeleras para "liberar cuota": las papeleras contienen
  películas reales (ver skill `civerplay-restauracion-papelera`).
- Nada en `/tmp`, nada en `C:`. Sin secretos en informes, repo ni logs.

## Dónde está cada cosa

| Qué | Dónde |
|---|---|
| Scripts | `~/workspace/civerplay-inspeccion-drive/poster-relevo.py`, `poster-relevo-targets.py`, `poster-backfill-worker.py`, `poster-apply.py`, `poster-transfer.py`, `backfill-watch.py` |
| Logs | `poster-backfill-2026-12-09-<cuenta>.jsonl`, `poster-relevo-2026-12-10-<cuenta>.jsonl` |
| Listas sin_tmdb | `poster-sin-tmdb-2026-12-10-<cuenta>.json` |
| Informes | `poster-backfill-final-2026-12-09.md`, `poster-backfill-relevo-final-2026-12-10.md` |
| Vigilante | `backfill-watch.py`, `backfill-watch.log`, `backfill-watch.list` |
| DB | `civerplay-drive.db` (columnas `tmdb_id`, `poster_url`, `backdrop_url`, `tiene_poster`, `tiene_backdrop`) |
