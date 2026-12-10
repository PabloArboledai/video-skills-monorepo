---
name: civerplay-speed
description: "Mide cuánto tarda de verdad CiverPlay por película y en línea base del servidor (cuadrícula, póster, stream, archivo, monte rclone), con un comando por película y uno para todas en paralelo, en local, Kaggle y Colab. Sin reinicios, nada en C:. Use cuando Rubén diga que CiverPlay carga lento, cuando falten portadas o cuando se pida verificar la velocidad de todas las películas."
---

# CiverPlay Speed — velocidad de CiverPlay, medida (no adivinada)

Módulo: `ops/jellyfin-verify/civerplay_verify/speed.py` en el monorepo.
Diseño de paralelización y GPU: `ops/jellyfin-verify/GPU-DESIGN.md`.
Nunca se reinicia nada (ni Lenovo, ni Jellyfin, ni WinFsp, ni cloudflared).
Nada en C:: todo en `D:\` (Lenovo) o en `~/workspace/` (esta VM).

## Un comando por película

```bash
cd ops/jellyfin-verify
./run_speed_one.sh "Matrix Reloaded" --year 2003 --movies-json movies.json
./run_speed_one.sh "Titanic" --read-1mb
```

Devuelve JSON con `item_s`, `poster_s`, `stream_s`, `file_stat_s`,
`file_1mb_s`, `monte_list_s` y `veredicto` (RAPIDO <1s · LENTO 1–5s ·
MUY_LENTO >5s · SIN_DATOS).

## Un comando para todas en paralelo

```bash
./run_speed_all.sh --movies-json movies.json --limit 500 --workers 16
./run_speed_all.sh --movies-json movies.json --shard 1 --shards 4
./run_speed_all.sh --movies-json movies.json --resume
./run_speed_all.sh --movies-json movies.json --poster-mode head --sample-1mb 50
```

Salida: `velocidad.jsonl` + `velocidad.db` (tabla `velocidad`, una fila
por título único) + `summary.json`.

## Línea base antes/después

```bash
python3 -m civerplay_verify speed-baseline --out results-velocidad
```

Mide por base (localhost / LAN / Tailscale / público): info pública ×3,
cuadrícula `/Items` Limit=100 ×3 + análisis (con póster / con TMDB en
los primeros 100), un póster ×3, lectura de 1 MiB, tareas en ejecución.
**Se corre siempre EN la Lenovo** (contra `127.0.0.1:8096`): desde fuera
el egress de esta VM falla o añade segundos y la medida no vale.

## Auth

`JELLYFIN_PW` o `JELLYFIN_TOKEN` en env. Sin auth, item/póster/stream
quedan SIN_DATOS con el motivo anotado (nunca 0); archivo+monte se
miden igual. Las API keys viejas de la BD (`Jellyseerr`,
`cinema-cache`) dan 401 y no se usan (verificado 2026-12-09: 401 en
las 4 variantes de auth contra la BD viva). La contraseña de admin
solo la tiene Rubén (no está en la bóveda clonada); el comando de
una sola vez para acuñar una clave que sí sirve, con esa contraseña
en env (nunca en archivo), en la Lenovo:

```bash
cd ops/jellyfin-verify
JELLYFIN_PW=<redacted> python3 mint_api_key.py --out ~/.config/civerplay/jellyfin-token --app civerplay-speed
# Escribe la clave nueva en ese archivo (chmod 600) e imprime solo
# nombre/longitud/ruta. Luego: export JELLYFIN_TOKEN=$(cat ~/.config/civerplay/jellyfin-token)
```

## GPU y nube

La GPU **no** acelera estas llamadas (son I/O contra Jellyfin/rclone/
Drive). Acelera solo la etapa CLIP de pósters (`poster.embed_batch`).
Kaggle: `kaggle_kernel.py` con `SPEED=1` (4 kernels, `SHARD/SHARDS`,
secret `JELLYFIN_TOKEN`; cuentas lab del skill `kaggle-lab`, lock
`kaggle-testing`, 12 h/sesión, ~30 h GPU/semana por cuenta).
Colab: celdas 8–10 de `colab/CiverPlay_Verify_GPU.ipynb` (T4 gratuito,
`JELLYFIN_TOKEN` por secreto de usuario, entradas desde Drive).

## Reglas

- Medir ANTES y DESPUÉS con `speed-baseline`; no afirmar mejora sin medirla.
- `--poster-mode head` para las 4.631 (no descargar 4.631 pósters);
  `--sample-1mb` solo en muestra (1 MiB × 4.631 ≈ 4,6 GB por VFS).
- No más de 16–20 hilos: Jellyfin es un proceso único con SQLite y los
  montes rclone se saturan.
- Nunca leer la DB viva: siempre copia (`jellyfin-copy.db`) o `movies.json`.
- Nunca escribir valores de claves en archivos, informes ni chat.
