# Consumible en milisegundos — Jellyfin docs, índice, MCP y skills

Fecha: 2026-12-09 (15:14–15:25 MST). Repo: `~/workspace/video-skills-monorepo`.
Sin commit ni push. Solo lectura contra Jellyfin vivo (público); nada modificado en el servidor.
Tiempos reales con el builtin `time` de bash (`TIMEFORMAT='real %R s'`).
No hay índice JSON: `search-docs.py` no usa índice, escanea los archivos en vivo
(780 KB, 125 archivos, 15.330 líneas); no hizo falta generar ninguno.

## 1. Tabla de mediciones

| Consulta | Herramienta | Tiempo medido (real) | Resultado | Funciona |
|---|---|---|---|---|
| branding | `search-docs.py` | 1ª fría 0,114 s; caliente 0,076 / 0,107 / 0,084 s (mediana 0,084 s; interno 14,6 ms) | 5 res. (`--max 50` → 50), todos existen | SÍ |
| plugins | `search-docs.py` | 1ª fría 0,091 s; caliente 0,203 / 0,161 / 0,132 s (mediana 0,161 s; interno 4,3 ms) | 5 res. (`--max 50` → 50), todos existen | SÍ |
| DLNA | `search-docs.py` | 1ª fría 0,355 s; caliente 0,162 / 0,073 / 0,075 s (mediana 0,075 s; interno 217,9 ms) | 5 res. (`--max 50` → 27), todos existen | SÍ |
| libraries | `search-docs.py` | 1ª fría 0,066 s; caliente 0,063 / 0,133 / 0,211 s (mediana 0,133 s; interno 2,1 ms) | 5 res. (`--max 50` → 50), todos existen | SÍ |
| scheduled tasks | `search-docs.py` | 1ª fría **2,769 s** (interno 2.628,9 ms); caliente 0,356 / 0,171 / 0,143 s (mediana 0,171 s) | 2 res., ambos existen | SÍ (ver §3) |
| (sin coincidencias, escaneo completo) | `search-docs.py` | frío 1.137,7 ms internos; caliente 234,5 ms internos | 0 res. | SÍ |
| branding | `search-docs.py` (regresión post-arreglo) | 0,063 s | 5 res. | SÍ |
| plugins | `search-docs.py` (regresión post-arreglo) | 0,079 s | 5 res. | SÍ |
| DLNA | `search-docs.py` (regresión post-arreglo) | 0,139 s | 5 res. | SÍ |
| libraries | `search-docs.py` (regresión post-arreglo) | 0,088 s | 5 res. | SÍ |
| scheduled tasks | `search-docs.py` (regresión post-arreglo) | 0,085 s | 2 res. | SÍ |
| intro skipper | `tools/jellyfin-docs-search.sh` | 2,773 s | hits reales en skills/docs | SÍ |
| CiverPlay | `tools/jellyfin-docs-search.sh` | 0,287 s | hits reales (kit, skills) | SÍ |
| hardware acceleration | `tools/jellyfin-docs-search.sh` | 0,778 s | 51 hits, **0 de upstream/** (antes 50/50 upstream) | SÍ tras arreglo |
| branding | `tools/jellyfin-docs-search.sh` | 0,716 s | 169 líneas, 0 upstream (antes 119, con duplicados y corte `head -50`) | SÍ tras arreglo |
| --files "custom.css" | `tools/jellyfin-docs-search.sh` | antes 0,056 s **sin resultados**; después 0,034 s | encuentra `~/workspace/your_files/civerplay-jellyfin-kit/custom.css` | SÍ tras arreglo |
| --list-roots | `tools/jellyfin-docs-search.sh` | 0,017 s | 6/6 raíces OK | SÍ |
| initialize + tools/list + buscar-doc + listar-endpoints + leer-seccion | MCP `jellyfin-docs` (stdio JSON-RPC) | sesión completa 0,690 s | 3 tools; buscar-doc "branding" → 3 hits reales; listar-endpoints filter=branding → 1 fila (`GET /Branding/Configuration`); leer-seccion SKILL.md "Pasos" → texto real | SÍ |
| buscar-doc "hardware acceleration" max 50 | MCP `jellyfin-docs` | 0,132 s | 50 res., **0 de upstream/** (antes 39/50 upstream) | SÍ tras arreglo |
| initialize + tools/list + server_status (sin key) | MCP `jellyfin` (stdio JSON-RPC) | sesión completa 0,406 s | 6 tools; server_status → `{"error": "falta JELLYFIN_API_KEY (variable de entorno)"}` | SÍ (protocolo; vivo no verificable sin key/red) |
| --help | `tools/jellyfin-api.sh` | 0,017 s | ayuda completa | SÍ |
| --dry-run status | `tools/jellyfin-api.sh` | 0,005 s | muestra `curl ... -H 'Authorization: MediaBrowser Token="$JELLYFIN_API_KEY"' 'http://192.168.1.86:8096/System/Info'` (header correcto 12.x) | SÍ |
| status (sin key) | `tools/jellyfin-api.sh` | 0,005 s | `FALTA JELLYFIN_API_KEY...`, rc=1, sin llamada | SÍ (error claro) |
| check | `tools/jellyfin-branding.sh` | 0,046 s | kit OK 8/8 (custom.css 202 líneas, rebrand-persistent.css 114) | SÍ |
| plan | `tools/jellyfin-branding.sh` | 0,021 s | orden de capas impreso | SÍ |
| bundle --out | `tools/jellyfin-branding.sh` | 0,044 s | bundle 323 líneas, "NO aplicado al servidor" | SÍ |
| /health y /System/Info/Public | Jellyfin público `https://civerplay.inea.mx` (curl, sin key) | timeout 15 s, HTTP 000 (2 intentos) | sin respuesta | NO — bloqueado por red (ver §3) |
| /health | Jellyfin LAN `http://192.168.1.86:8096` (curl, sin key) | timeout 15 s, HTTP 000 | sin respuesta | NO — sin ruta desde esta VM (ya advertido en la skill) |

## 2. Verificaciones de índice y sintaxis

- `py_compile` OK: `jellyfin-docs/search-docs.py`, `jellyfin-docs/organizar-desde-upstream.py`,
  `mcp-servers/jellyfin-docs/server.py`, `mcp-servers/jellyfin/server.py`.
- `bash -n` OK: `tools/jellyfin-docs-search.sh`, `tools/jellyfin-api.sh`, `tools/jellyfin-branding.sh`.
- `INDICE.md`: 176 filas, **0 archivos faltantes**. Upstream verificado exacto:
  `upstream/jellyfin-org/docs` = 113 `.md/.mdx` (INDICE dice 113 actuales);
  `upstream/legacy-jellyfin-docs` = 63 (INDICE dice 63 legacy).
- `search-docs.py --list` = 125 archivos (113 + 12 meta/api: `ESTADO.md`, `INDICE.md`,
  `MANIFIESTO.md`, `api/*.md`); `--list --legacy` = 188. Los 63 legacy se excluyen
  por defecto por diseño (flag `--legacy` los incluye).
- `organizar-desde-upstream.py`: solo `py_compile`; no se re-corrió (es idempotente
  pero reescribiría `INDICE.md`/`MANIFIESTO.md` y necesita los tarballs en
  `~/.push-bridge/` para los sha256; el índice actual ya es exacto contra upstream).

## 3. Arreglos hechos (4 archivos, sin commit)

1. **`tools/jellyfin-docs-search.sh`** — el buscador grep indexaba `jellyfin-docs/upstream/`
   (copias prístinas) y duplicaba cada resultado: "hardware acceleration" daba 50/50
   upstream y el `head -50` por raíz cortaba los hits organizados.
   - `GREP_OPTS` += `--exclude-dir=upstream` (igual que `EXCLUIR={"upstream"}` de `search-docs.py`).
   - `find` de `--files` excluye también `*/upstream`.
   - Añade el kit CiverPlay a `ROOTS` si existe, para que el ejemplo del SKILL.md
     (`--files "custom.css"`) funcione: antes "Sin resultados", ahora lo encuentra.
2. **`mcp-servers/jellyfin-docs/server.py`** — `SKIP_DIRS` += `"upstream"`: `buscar-doc`
   devolvía 39/50 resultados upstream; ahora 0/50.
3. **`skills/jellyfin-docs-search/SKILL.md`** — nota obsoleta corregida: decía que
   `jellyfin-docs/_upstream/` contenía solo un `.git` sin archivos y que no había copia
   local verificada. Realidad: `upstream/` existe con 113+63 archivos verificados y
   `INDICE.md` completo. Raíces listadas corregidas (`jellyfin/skills/`, `jellyfin/docs/`
   no existen; las reales son `skills/`, `docs/`, `tutorials/`, `jellyfin/`,
   `jellyfin-docs/`, `jellyfin-plugins-skins/` + kit).
4. **`skills/jellyfin-api-reference/SKILL.md`** — aviso obsoleto corregido: decía que el
   MCP `jellyfin` "aún usa `X-Emby-Token`". El código envía AMBOS headers
   (`Authorization: MediaBrowser Token="<key>"` primero, válido en 12.x, más el
   legacy por compat 10.x). La nota ahora dice eso.

Diff (sin contar este informe): 4 archivos, +26/−16 aprox. `git status` al cierre:
`M mcp-servers/jellyfin-docs/server.py`, `M skills/jellyfin-api-reference/SKILL.md`,
`M skills/jellyfin-docs-search/SKILL.md`, `M tools/jellyfin-docs-search.sh`.

## 4. Lo que sigue roto / no verificable (con causa exacta)

1. **Jellyfin vivo inalcanzable desde esta VM.** `https://civerplay.inea.mx/health` y
   `/System/Info/Public` → timeout 15 s (HTTP 000); `http://192.168.1.86:8096/health` →
   timeout 15 s. DNS resuelve (`civerplay.inea.mx` → 198.18.92.54) pero hasta la raíz
   `https://inea.mx` da timeout 8 s desde esta VM: es egress/red de la VM, NO prueba
   de que el servidor esté caído ni fallo del código. Por eso `jellyfin-api.sh status`
   y el MCP `jellyfin` con key real no se pudieron probar en vivo. Siguiente paso:
   probar desde Lenovo/fleet-1 (con ruta a la LAN) o revisar el túnel/proxy de
   `civerplay.inea.mx`. La skill ya advertía "sin ruta a la Lenovo desde esta VM";
   lo nuevo es que el dominio público tampoco responde desde aquí.
2. **Primera corrida en frío de `search-docs.py`: hasta 2,77 s** ("scheduled tasks",
   2.628,9 ms internos; perfilado: el 95% es el propio bucle, no regex ni I/O).
   En caliente: 0,06–0,22 s. Causa probable: caché frío + carga de la VM (el `grep`
   equivalente también tardó 0,44 s en frío para 780 KB). No es bug del script;
   si se quiere <100 ms siempre, haría falta un índice precalculado (hoy no existe
   ningún JSON; el script escanea en vivo por diseño).
3. **`mcp-servers/video-analysis/__pycache__/server.cpython-312.pyc` aparece modificado
   en `git status` desde antes de este trabajo.** No lo toqué ni lo compilé; lo dejo
   anotado, no lo restauro porque no es mío.
4. **Ruido menor (no roto):** `jellyfin-docs-search.sh "branding"` devuelve 169 líneas
   incluyendo hits en `INDICE.md`/`MANIFIESTO.md` (meta). No es bug, pero el que busque
   solo contenido puede preferir excluir esos dos archivos meta en el futuro.
