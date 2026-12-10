# civerplay-auto

Automatización continua de nombres / portadas / elenco de CiverPlay (Jellyfin
Lenovo). Nada manual: el sistema es un módulo del monorepo + esta skill.

## El comando único

```bash
# Una película (desde el monorepo):
python3 ops/civerplay-auto/civerplay.py check "Titanic (1997)"
python3 ops/civerplay-auto/civerplay.py check "0bl!v!on" --json

# Pasada continua sobre pendientes (reanudable):
python3 ops/civerplay-auto/civerplay.py verify-all --resume

# Todas en paralelo (8 shards):
python3 ops/civerplay-auto/civerplay.py verify-all --shards 8 --shard 3 --resume
```

En Lenovo: `python D:\civer_media\civerplay-auto\civerplay.py ...`
La llave TMDB se resuelve sola (`TMDB_API_KEY`, `--key-file`, o
`D:\Temp\tmdb-key.txt`). Nunca se imprime.

## Dónde vive

- Módulo (fuente canónica): `ops/civerplay-auto/` en el monorepo
  (`civerplay/clean.py`, `tmdb.py`, `verify.py`, `jellyfin.py`, `run.py`,
  `civerplay.py`, `civerplay/cloud/verify_all_cloud.py`).
- Despliegue Lenovo: `D:\civer_media\civerplay-auto\` (código + `state.json`,
  `tmdb_cache.json`, `runs/`, `refresh_queue.jsonl`, `run.log`).
- Tarea programada: `CiverPlayAuto`, cada hora (`run_hourly.bat`).
- Diseño GPU/nube: `ops/civerplay-auto/ARCHITECTURE_GPU.md`.
- README del módulo: `ops/civerplay-auto/README.md`.

## Pipeline por pasada

Snapshot BD viva (backup API sqlite, solo lectura) → pendientes (sin
TmdbId/poster/sinopsis/elenco, nombre sucio, nuevos) → limpieza
(`Nombre (Año)`, sin prefijo numérico ni caracteres raros) → match TMDB
(id guardado → semilla curación 2026-12-09 → caché → API con reintentos) →
verificación nombre/año/póster (blurhash)/elenco/sinopsis → reportes en
`runs/` + `state.json` → refrescos encolados en `refresh_queue.jsonl`.

## Reglas duras

- Sin reiniciar Lenovo/Jellyfin/WinFsp/cloudflared; sin parar lo que corre.
- Nada en C:. Nunca se borra nada (archivos, ítems de BD, llaves).
- La limpieza es solo en memoria/reportes; no renombra archivos.
- **Jellyfin API BLOQUEADA (2026-12-09 13:07 MST):** todas las llaves
  `ApiKeys` devuelven 401 (incluso una nueva insertada y revertida); el
  refresco va por cola + escaneo propio de Jellyfin. Desbloqueo futuro:
  reinicio de Jellyfin con orden de Rubén, o login admin.

## Re-ejecución manual (Lenovo, por mesh)

```bash
python D:\civer_media\civerplay-auto\civerplay.py verify-all --resume
type D:\civer_media\civerplay-auto\last_summary.json
type D:\civer_media\civerplay-auto\run.log
```

## Verificación masiva en la nube

Ver `ARCHITECTURE_GPU.md`. Comando por shard (Kaggle/Colab/VM):

```bash
python3 civerplay/cloud/verify_all_cloud.py --movies-json <snapshot> \
  --seed <tmdb-resultados3.jsonl> --shards 8 --shard $SHARD --out <dir>
```

La GPU solo acelera la comparación de pósters por embeddings (fase 2);
el cuello de botella TMDB (~40 req/10 s por llave) se reparte por shards.
