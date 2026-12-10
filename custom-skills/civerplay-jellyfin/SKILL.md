---
name: civerplay-jellyfin
description: "Operate Rubén's CiverPlay Jellyfin on the Lenovo (libraries, language sections, per-movie analysis, parallel verify-all) with one reusable stdlib-only tool: ops/civerplay/jellyfin_tool.py in the principal repo. Use when renaming libraries, creating sections/collections, analyzing a movie, or verifying the whole catalog."
---

# CiverPlay / Jellyfin

Jellyfin **"CiverPlay de Sherlyn" 12.4.0** en la Lenovo:
`http://192.168.1.86:8096` (LAN) · público `civerplay.inea.mx` (túnel, otro frente).
Bibliotecas: **Películas Locales** (local, `F:\Peliculas`) y
**Películas en la Nube** (Drive por 8 montes rclone/WinFsp en `C:\media\cloud_*`),
más Series, Música, Audiolibros. Secciones de idioma = Colecciones (BoxSets):
**Películas en Inglés** y **Películas en Otro Idioma**.

## La herramienta (una sola, reutilizable)

Repo (worktree principal): `ops/civerplay/jellyfin_tool.py` + `ops/civerplay/README.md`.
Python stdlib only, sin dependencias. Desplegada en Lenovo en
`D:\Jellyfin\jellyfin_tool.py` (D:, nada en C:).

```bash
# Desplegar/actualizar en Lenovo
python3 ops/mesh/mesh.py scp ops/civerplay/jellyfin_tool.py \
  lenovo-escritorio-cpu:'D:\Jellyfin\jellyfin_tool.py'
```

## Comandos únicos (todo por mesh, nada manual)

```bash
M="python3 ops/mesh/mesh.py ssh lenovo-escritorio-cpu"

# Renombrar bibliotecas + crear secciones de idioma (idempotente; --dry-run para ver)
$M "py D:\Jellyfin\jellyfin_tool.py setup-libraries"

# Analizar TODA UNA película (título o ItemId)
$M "py D:\Jellyfin\jellyfin_tool.py analyze \"Avengers Endgame\""

# Verificar TODAS en paralelo (conteos API + BD + cada película visible por API)
$M "py D:\Jellyfin\jellyfin_tool.py verify-all --parallel 16"

# Solo lectura / pre-vuelo
$M "py D:\Jellyfin\jellyfin_tool.py probe"
$M "py D:\Jellyfin\jellyfin_tool.py mounts"     # 8/8 arriba antes de cualquier refresh
```

## Reglas duras (órdenes de Rubén)

- **Nada manual**: todo por el módulo; nada solo en `/tmp` ni solo a mano.
- Nunca reiniciar Lenovo / Jellyfin / WinFsp / cloudflared; nunca parar lo que corre.
- Nada en C:. Copias de BD solo en `D:\civer_media\jellyfin-verify\`.
- Renombre y colecciones NO disparan rescan (`refreshLibrary=false`).
- **Antes de cualquier refresh: `mounts` 8/8.** Con un monte muerto, un rescan
  purga ítems. Esta herramienta NO hace refresh.
- Credenciales: auth por `JELLYFIN_TOKEN` → `JELLYFIN_PW` (login admin/Ruben)
  → ApiKey de la BD. Las ApiKeys viejas (`Jellyseerr`, `cinema-cache`) dan
  401 desde 2026-12-09 (verificado en vivo). Sin `JELLYFIN_TOKEN` ni
  `JELLYFIN_PW` la herramienta falla con `SIN_AUTH`. Nunca imprimir ni
  escribir valores de ApiKey/TMDB en archivos ni reportes. Secreto por
  stdin: usar `$input`, nunca `[Console]::In.ReadLine()` (se bloquea en
  PowerShell por OpenSSH).
- Nombres oficiales: **Películas Locales** y **Películas en la Nube**.
  NUNCA "en Drive".

## Regla de idioma (poblado de las secciones)

Las bibliotecas Jellyfin son por ruta, no se filtran por idioma; por eso las
secciones son **Colecciones (BoxSets)** pobladas por lista de ítems.

- **Vigente (`--populate audio`):** idioma del primer stream de audio de cada
  película en la BD (`MediaStreams`, `Type='Audio'`, `Index` mínimo).
  `eng` → Inglés; otro idioma conocido → Otro Idioma; sin idioma / `und` →
  sin clasificar (fuera, se cuenta aparte).
- **Futura (`--populate tmdb`):** `original_language` de TMDB. Hoy NO aplicable:
  la clasificación TMDB de los otros frentes
  (`civerplay-curacion-exitos-2026-12-09/tmdb-resultados-final.jsonl`) no trae
  `original_language`. Si se pide, la herramienta lo dice y aplica audio.
- `analyze` con llave TMDB (`TMDB_API_KEY`, transitoria) sí reporta
  `original_language` y la sección de esa película.

## Estado

- 2026-12-09 13:06–14:05 MST — `setup-libraries` **NO ejecutado en vivo**
  (bloqueado: auth + malla). Verificado por relevo ASUS: Jellyfin responde
  (`/System/Info/Public` 200, 12.4.0); ApiKeys `Jellyseerr`/`cinema-cache`
  dan 401; la contraseña Windows de Lenovo no es la de Jellyfin (401);
  malla Tailscale a Lenovo caída; montes 3/8 HUNG y 5 sin medir; ningún
  refresh hecho (correcto). Detalle y comando para terminarlo:
  `~/workspace/civerplay-renombre-2026-12-09/INFORME.md`.
- La UI web en vivo se quedaba en splash el 2026-12-09 02:35 MST (API lenta por
  escaneo atorado); la verificación es por API, no por captura.
