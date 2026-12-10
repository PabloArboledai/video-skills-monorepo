---
name: civerplay-migracion-cuentas
description: "Migración de folders de películas entre cuentas de Google Drive (rclone server-side): medir cuota antes/después, copiar con verificación tamaño/hash por archivo, mandar el origen a papelera solo tras verificar, lotes de 100, prueba de subida de 1 KB. Usar cuando una cuenta esté sobre cuota y haya que liberar espacio o desbloquear subidas moviendo contenido a calamaro_andres."
---

# CiverPlay — Migración entre cuentas Drive

Mueve folders de películas de una cuenta de Drive sobre cuota a
`calamaro_andres` (la cuenta con espacio libre), para liberar espacio y
desbloquear las subidas. Copia server-side, verificación archivo por
archivo, y el origen solo se manda a papelera cuando la copia está
verificada.

Estado 2026-12-10 00:49 MST (`rclone about`, todas con cuota 15 GiB
salvo hola/calamaro con 5 TiB):

| Cuenta | Usado | Libre | Sobre cuota |
|---|---|---|---|
| miguel_martinez | 1,356 TiB | 0 | ~1.341 TiB |
| nubeplay7 | 619,181 GiB | 0 | ~604 GiB |
| fer_eduardo | 552,901 GiB | 0 | ~538 GiB |
| calamaro_andres | 1,565 TiB | **3,435 TiB** | — |
| hola_planets | 3,619 TiB | 348,489 GiB | — |

Orden de Rubén 00:58 MST Dec 10: migrar para liberar **al menos 1 TB**,
vaciando miguel_martinez completo (~1.493 folders / ~1,49 TB). Si miguel
no llega a 1 TB, sigue fer_eduardo.

## Por qué hay que vaciar la cuenta entera (hallazgo central)

Para desbloquear subidas hay que bajar el uso **POR DEBAJO de la cuota
de 15 GiB**. Mover solo una parte NO sirve: con la mitad de las
películas fuera, miguel seguiría en ~745 GB usados contra 15 GiB de
cuota → seguiría bloqueado. Hay que migrar prácticamente TODO el
contenido de cada cuenta sobre cuota, o nada.

- Vaciar miguel entero (~1,49 TB) libera ≥1 TB Y desbloquea miguel (queda
  en ~0 usado < 15 GiB).
- El plan completo (2,7 TB: miguel ~1,49 TB + nubeplay7 ~658 GB + fer
  ~598 GB; 2.861 folders, 3.092 videos) desbloquea las 3 cuentas y cabe
  en calamaro (3,435 TiB libres; tras la migración sobrarían ~1.029 GB).
  hola_planets NO hace falta y NO se toca.
- **Vaciar la papelera NO resuelve la cuota** (comprobado empírico: se
  liberaron ~1,71 GiB borrando 10 duplicados de papelera y subir 1 KB a
  miguel siguió dando 403, 3/3 intentos). La papelera solo tiene ~3 GiB.

## Qué mover (todo `CiverCloud_Movies`)

| Origen | Folders con video (DB) | Videos (lsjson) | Tamaño a mover | Destino |
|---|---|---|---|---|
| miguel_martinez | 1.493 | 1.671 | ~1.491 GB | calamaro_andres |
| nubeplay7 | 699 | 746 | ~658 GB | calamaro_andres |
| fer_eduardo | 669 | 675 | ~598 GB | calamaro_andres |
| **Total** | **2.861** | **3.092** | **~2.747 GB** | |

Qué se desbloquea al migrar: 909 folders con `poster_url`/`backdrop_url`
ya en DB sin póster subido (miguel 485, nubeplay7 227, fer 215, calamaro
9, hola 6) + los 8 pósteres de las 4 restauradas = ~917 folders,
~1.834 archivos (póster+backdrop), ~150–300 MB en total. Además se
desbloquean las subidas de `civerplay-metadata.md/.json` y de todo el
backfill futuro en esas 3 cuentas.

## Paso a paso

1. **Medir antes:** `rclone about <cuenta>:` origen y destino (cuota,
   usado, libre, trashed). Dejar el registro.
2. **Copia server-side entre cuentas** (`rclone copy
   --drive-server-side-across-configs`, sin bajar nada a local), en
   lotes de 100 folders con progreso visible. Un worker por cuenta como
   mucho; no dos migraciones a la misma cuenta a la vez.
3. **Verificación por archivo:** por CADA archivo copiado, comprobar
   tamaño (y hash donde aplique) contra el original. Si una copia falla
   o no verifica, dejar el original y anotarlo en el log de fallos. No
   se avanza al siguiente lote con fallos sin anotar.
4. **Solo entonces, mandar el origen a papelera** (Drive API por
   `drive_folder_id`, nunca por nombre; nunca borrado permanente
   directo). La papelera es recuperable: si algo sale mal después, se
   restaura (ver skill `civerplay-restauracion-papelera`).
5. **Actualizar la DB por folder:** `cuenta=calamaro_andres`,
   `drive_folder_id` nuevo, ruta nueva. Regenerar `data.json` +
   `files.json` (`export_all.py` + `build_tablero.py`).
6. **Medir después:** `rclone about` origen y destino; confirmar los TB
   liberados (≥1 TB en la orden vigente).
7. **Prueba de desbloqueo:** subir un archivo de 1 KB a la cuenta
   origen y confirmar que ya NO da 403 `storageQuotaExceeded`.
8. **Fase 2:** subir los pósteres/backdrops pendientes de los folders
   migrados (ya identificados en DB con `tmdb_id`+URLs; eran ~485 de
   miguel) a sus nuevas carpetas en calamaro.
9. **Actualizar lo demás:** tablero, montajes y Jellyfin (las rutas de
   los folders cambian de cuenta).

Log por folder: `migracion-calamaro-2026-12-10.jsonl` (una línea por
folder: origen, destino, verificación, resultado).

## Qué NO se mueve

`Backups_Cluster_Master`, `Backups_HP_One`, `CiverOps`, `Google AI
Studio`, `civer_master_vault` (miguel), `civer_inmortal` (nubeplay7),
`civer_master_vault` (fer). Tampoco `test_connectivity`,
`TEST-Manual-20261209`, `TEST-PAPELERA`, ni las 460 carpetas Python de
calamaro (basura preexistente, fuera del inventario).

## Qué NO hacer

- No borrar el origen sin verificación previa por archivo. Nunca
  borrado permanente directo: primero papelera, y solo tras verificar.
- No mover por nombre: los nombres se repiten (30 nombres, 60 filas);
  todo por `drive_folder_id`.
- No migrar dos cuentas a la vez al mismo destino sin coordinar (la
  cuota de destino y la DB se pisan).
- No tocar hola_planets como origen (su uso es mayormente respaldos
  fuera de `CiverCloud_Movies`).
- No prometer tiempo sin probar la velocidad server-side con un lote
  piloto: la verificación archivo por archivo de 3.092 videos es lo que
  manda.
- Nada en `/tmp`, nada en `C:`. Sin secretos en informes, repo ni logs.

## Dónde está cada cosa

| Qué | Dónde |
|---|---|
| Plan medido | `~/workspace/civerplay-inspeccion-drive/restauracion-cuota-final-2026-12-10.md` §3–§4 |
| Cuotas medidas | `rclone about <cuenta>:` (15 GiB miguel/nubeplay7/fer; 5 TiB hola/calamaro) |
| DB | `civerplay-drive.db` (columnas `cuenta`, `drive_folder_id`, `folder_actual`) |
| Log de migración | `migracion-calamaro-2026-12-10.jsonl` |
| Tablero | `F:\civerplay-inventario\tablero\data.json` (regenerar tras migrar) |
