# Xbox 360 — prueba skills jellyfin-dlna-xbox + jellyfin-music-optimize

Fecha: 2026-12-09, verificación en vivo 15:18–15:31 MST.
Frente: Xbox 360 (192.168.1.139) + CiverPlay/Jellyfin en Lenovo.
Skills probadas (instaladas en `~/workspace/custom-skills/`):
`jellyfin-dlna-xbox`, `jellyfin-music-optimize`, `jellyfin-docs-search`.
Repo: `video-skills-monorepo` (HEAD local al iniciar: `a95ef88`; al
cerrar: `0e00bca` — otros agentes commitearon en paralelo; este informe
solo agrega su propio archivo y una anotación al playbook de conectividad).
Aviso Rubén 15:09–15:12 MST Dec 9: `docs/AVISO-A-AGENTES.md` (canónico en
ese repo, GitHub `PabloArboledai/video-skills-monorepo`).

## Veredicto

- **Servidor Jellyfin vivo y verificado por fleet-1:** CiverPlay 12.4.0,
  `System/Info/Public` 200 en 0,17 s desde fleet-1 (15:19 MST).
- **Plugin DLNA 14.0.0.0 Active** (Id `33eba9cd7da14720967fdd7dae7b74a1`,
  config `Jellyfin.Plugin.Dlna.xml`).
- **Bibliotecas y música verificadas por MCP + API:** 8 bibliotecas;
  Música `H:\Musica` = **0 canciones** (vacía); Música Hi-Fi
  `C:\media\cloud_music` = **8**; total Audio en el servidor = **37**.
- **HALLAZGO — `description.xml` NO da 200 hoy:** el check de la skill
  (`jellyfin/tools/jellyfin-dlna-check.sh`, UUID `0f4b3e3a-…`) devuelve
  **401 sin auth y 403 con auth**; con el Id del servidor
  (`7752a01b-…`) también **401**. El script de la skill, tal como está,
  **falla** su propio check en Jellyfin 12.4.0. No se tocó nada en el
  servidor; es solo lectura.
- **Xbox 360 NO verificada en vivo hoy:** la ruta a Lenovo está caída
  (`mesh.py ssh lenovo` timeout 75 s, 15:23 MST) y fleet-1 no está en
  la LAN 192.168.1.x, así que ni ARP/ping a 192.168.1.139 ni SSDP
  M-SEARCH son posibles desde aquí. Último estado verificado (2026-12-08,
  memoria): sesión DLNA creada para "Xbox 360" 18:58:34, Xbox en
  192.168.1.139 por Ethernet directo al módem, DLNA decía "Ningún PC
  detectado" solo cuando estaba en ICS 192.168.137.x (corregido).
- **fleet-1 intermitente hoy:** no respondió en 60 s en la sonda de las
  15:12 MST (dato del brief); en esta tarea respondió 15:19, 15:20,
  15:23 y 15:28, y falló ~15:22 y ~15:25–15:26
  (`Connection timed out during banner exchange`, fallback mux con
  `rc=2`). Anotado en `docs/CONECTIVIDAD-NUNCA-RENDIRSE.md`.
- Nada en C: de Lenovo, nada escrito en el servidor, ningún secreto en
  este informe ni en el repo (la API key solo viajó por variable de
  entorno; su valor nunca se imprimió).

## 1. Búsqueda en docs locales (sin navegador)

`python3 jellyfin-docs/search-docs.py "DLNA"` → **27 resultados en
86,7 ms**. Clave: `jellyfin-docs/general/post-install/networking/3_dlna.md`
(upstream jellyfin.org @ 9a73aca, 2026-12-07):
- DLNA es plugin de primera parte desde 10.9, no viene en la base.
- Requisitos: host-networking si Docker, **1900 UDP** (SSDP/broadcast).
- El descubrimiento es broadcast en la subred: cliente y servidor en la
  misma subred; DLNA remoto no es posible.
- Si falla el bind a 1900: `[ERR] Failed to bind to port 1900:
  "Address already in use"`.
- `Alive message interval` a 30 s ayuda al descubrimiento en algunos
  clientes; un base URL puesto puede romper el plugin DLNA.
- Logs debug: `Jellyfin.Plugin.Dlna: Debug` en `logging.default.json`.

`python3 jellyfin-docs/search-docs.py "music"` → **50 resultados en
22,7 ms**. Clave: `jellyfin-docs/general/server/media/music.md`:
álbum = una carpeta por álbum, metadatos embebidos mandan sobre el
nombre de archivo; caracteres problemáticos en nombres: `< > : " / \ | ? *`.

## 2. MCP jellyfin (`mcp-servers/jellyfin/server.py`)

- Local (esta VM, `JELLYFIN_URL=https://civerplay.inea.mx`):
  `initialize` OK, `tools/list` OK (6 herramientas:
  `server_status`, `list_libraries`, `search`, `refresh_library`,
  `list_users`, `scheduled_tasks`), pero `server_status` /
  `list_libraries` / `search` → **`URLError: timed out`** (3/3).
  Egress directo de la VM muerto, como dice el playbook.
- Por fleet-1 (copia del server con sha256 idéntico
  `f0657222d09b67a9120867ce7e71f681998bbe67d682284c5b6968fb21fc6bb8`,
  `JELLYFIN_URL=http://100.74.186.103:8096`, key del token de fleet-1
  `~/.config/civerplay-token` — ojo: en fleet-1 el token **no** está en
  `~/.config/civerplay/jellyfin-token`, esa ruta no existe):
  `server_status` OK (devuelve el `/System/Info` completo, 227 KB con
  manifiestos de plugins), `list_libraries` OK (8 bibliotecas, ver §3),
  `search "musica"` OK (4 resultados), `search "Prueba-Jellyfin"` → `[]`
  (los archivos de prueba se borraron 2026-12-08 20:50, coherente).

## 3. Estado vivo por fleet-1 (mesh.py ssh fleet-1)

| Prueba | Hora MST | Resultado |
|---|---|---|
| `curl http://100.74.186.103:8096/System/Info/Public` | 15:19 | **200 en 0,17 s** — CiverPlay 12.4.0, Id `7752a01b-f622-422c-a345-a4e9c6fc4ceb`, StartupWizardCompleted true |
| `curl .../dlna/0f4b3e3a-…/description.xml` (UUID del script) | 15:19 | **401** en 0,17 s |
| `curl .../dlna` | 15:19 | **404** |
| `curl .../dlna/description.xml` | 15:20 | **404** |
| `curl .../dlna/7752a01b-…/description.xml` (Id servidor) | 15:23 | **401** en 0,17 s |
| mismo, con auth | 15:20 | **403** |
| `/System/Info` con auth | 15:20 | CiverPlay 12.4.0 |
| `/Plugins` (DLNA) | 15:20 | **DLNA 14.0.0.0 Active** |
| `/Items` Audio total | 15:20 | **37 canciones** |
| Audio en Música (`H:\Musica`) | 15:30 | **0** |
| Audio en Música Hi-Fi (`C:\media\cloud_music`) | 15:30 | **8** |
| `search "musica"` | 15:20 | 4 hints (El Fantasma De La Caja De Música, HeartCatch PreCure! Musical Show, Locos por la música, Romance Musical) |
| `/Users` | 15:30 | admin (admin), Alma, Ruben |
| `/Dlna/Profiles` | 15:30 | 404 (no es endpoint válido) |
| `mesh.py ssh lenovo-escritorio-cpu` | 15:23 | **timeout 75 s, sin salida** — malla a Lenovo caída |
| `mesh.py ssh fleet-1` (copia MCP) | ~15:25 | **falló** — banner timeout, fallback mux rc=2 |
| `mesh.py ssh fleet-1` (reintento copia MCP) | 15:28 | OK, sha256 idéntico |

### Bibliotecas (MCP `list_libraries`, 15:20 MST)

| Biblioteca | Ruta |
|---|---|
| Audiolibros y Podcasts | `C:\media\cloud_audiobooks` |
| Collections | (sin ruta) |
| Música | `H:\Musica` |
| Música Hi-Fi | `C:\media\cloud_music` |
| Películas | `F:\Peliculas` |
| Películas y Estrenos | `C:\media\cloud_todas` |
| Series | `H:\Series` |
| Series y Novelas | `C:\media\cloud_series` |

Nota de letras: Películas apunta hoy a `F:\Peliculas` (antes H:).
Coherente con el cambio de letras del frente Xbox: el Hitachi pasó a
ser H: y el 1 TB MEDIA-1TB pasó a F:. La skill de música dice que la
biblioteca apunta a una ruta que puede haber cambiado de letra: aquí
Música sigue en `H:\Musica` y está vacía (0 canciones), así que el
problema de música en Xbox hoy no es de ruta, es de contenido.

## 4. Skill jellyfin-dlna-xbox — prueba paso a paso

| Paso de la skill | Resultado hoy |
|---|---|
| 1. `jellyfin/tools/jellyfin-dlna-check.sh` (description.xml 200) | **FALLA**: 401/403/404 según ruta y auth (ver §3). El UUID `0f4b3e3a-0000-0000-0000-000000000000` del script no es el Id del servidor ni devuelve 200 con ningún UUID probado. |
| 2. Xbox en misma red 192.168.1.x | No verificable hoy (malla a Lenovo caída; fleet-1 fuera de la LAN). Último estado 2026-12-08: 192.168.1.139, Ethernet al módem. |
| 3. Panel → DLNA activado, nombre CiverPlay | Plugin DLNA 14.0.0.0 **Active** por API; nombre del servidor `CiverPlay` por `/System/Info/Public`. |
| 4. Xbox → Reproductor multimedia / DLNA → aparece CiverPlay | **No verificado hoy** — requiere la consola o la LAN. Sesión DLNA "Xbox 360" sí existió 2026-12-08 18:58:34. |
| 5. Prueba con Prueba-Jellyfin.mp4 (10 s) | Archivo **borrado** 2026-12-08 20:50; `search "Prueba-Jellyfin"` → `[]`. Hay que recrear un archivo de prueba si se quiere repetir el E2E. |

## 5. Skill jellyfin-music-optimize — prueba

| Paso de la skill | Resultado hoy |
|---|---|
| Estructura `H:\Musica\Artista\Álbum\01 - Título.mp3` | Biblioteca Música → `H:\Musica`, **0 canciones**: no hay nada que ordenar; la estructura no se puede verificar sin contenido. |
| Escaneo / metadatos (MusicBrainz/AudioDB) | No se tocó; con 0 ítems no hay carátulas que falten. |
| Verificación por API (nº canciones) | **37 Audio en total**; 8 en Música Hi-Fi, 0 en Música, resto (29) presumiblemente en Audiolibros y Podcasts (no desglosado por biblioteca en esta pasada). |
| Recomendación | Si Rubén quiere música en la Xbox por DLNA: poner MP3 con etiquetas ID3 en `H:\Musica\Artista\Álbum\`, re-escanear la biblioteca Música y re-probar desde la consola. La vía Hi-Fi (`C:\media\cloud_music`, 8 canciones) ya tiene contenido y es la que hoy sí sonaría. |

## 6. Qué falta (no inventado)

1. **Arreglar el check DLNA de la skill**: `jellyfin-dlna-check.sh`
   usa un UUID fijo que no da 200 en Jellyfin 12.4.0. Hay que averiguar
   el UDN real del plugin DLNA (config `Jellyfin.Plugin.Dlna.xml` en
   Lenovo, inaccesible hoy) o cambiar el check a: plugin Active por
   API + SSDP M-SEARCH desde la LAN + sesión DLNA en el log.
2. **E2E en la consola**: con la Xbox encendida, abrir Reproductor
   multimedia / DLNA y confirmar que aparece CiverPlay; reproducir un
   archivo de Música Hi-Fi (hay 8) o recrear Prueba-Jellyfin.mp4.
   Requiere LAN o presencia física; desde esta VM no se puede hoy.
3. **Música en `H:\Musica`**: sigue vacía. Llenarla o usar Hi-Fi.
4. **fleet-1 intermitente**: 2 fallos de mesh en ~15 min (15:22,
   15:25–15:26) entre éxitos; reintentar es la vía, como dice el
   playbook. La sonda de las 15:12 MST que no respondió en 60 s queda
   anotada en el playbook con esta ventana.

## Archivos

- Este informe: `~/workspace/.reports/xbox360-jellyfin-dlna-skill-2026-12-09.md`
  y copia en el repo `docs/xbox360-jellyfin-dlna-skill-2026-12-09.md`.
- Anotación fleet-1 15:12 + 15:19–15:31 MST en
  `docs/CONECTIVIDAD-NUNCA-RENDIRSE.md`.
- Commit + push por `push-via-fleet1.sh` (bundle por stdin mesh):
  **commit local `9eb4abf` OK (2 archivos, 175 inserciones), PUSH
  FALLIDO 2 veces** (15:32–15:42 y 15:42–15:49 MST): el script actual
  parte el bundle en trozos de 1 MB y los 3 intentos de envío de
  `bundle-part-00/01` se cortan a ~45 s (`Connection timed out during
  banner exchange`, fallback mux rc=2, `FALLO tras 3 intentos`,
  PUSH_EXIT=1). Sonda mesh a fleet-1 15:49 MST: timeout 70 s. Otro
  agente documentó el mismo fallo en el commit `7aed3b4` ("push 0e00bca
  FALLIDO 2x por fleet-1, trozos 1 MB cortados a ~45 s"). Mi commit
  `9eb4abf` **sí es ancestro del HEAD actual** (`1e981a4`), así que
  viajará cuando cualquier push de HEAD tenga éxito. **No hay recibo
  `ls-remote == HEAD`: no afirmar que está en GitHub.**
