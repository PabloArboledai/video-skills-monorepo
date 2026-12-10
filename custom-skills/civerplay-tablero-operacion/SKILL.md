---
name: civerplay-tablero-operacion
description: "Operación del tablero Inventario CiverPlay (inventario.civerplay.com): servidor servir.py en Lenovo :18790, login con sesión, sincronizador cada 5 min con guarda por contenido, publicación por GitHub-pull, vigilante, API REST /api/v1/, CLI y controles. Usar para desplegar, sincronizar, verificar o reparar el tablero."
---

# CiverPlay — Operación del tablero

El tablero es `https://inventario.civerplay.com`: inventario completo de
Drive (10.618 folders, 5.155 con video, estado 2026-12-10) con búsqueda,
filtros, detalle por folder, controles reales y login. Se sirve desde
Lenovo; nada de AWS sirve el tablero (AWS se elimina; nada de código,
scripts ni datos puede perderse si se borra AWS).

## Arquitectura

- **Servidor:** `servir.py` en Lenovo, `ThreadingHTTPServer` en
  `http://127.0.0.1:18790/` (nunca `python -m http.server`: es de un
  solo hilo y una descarga lenta de `data.json` bloquea todos los
  requests → 502 de Cloudflare). Sirve desde `BASE =
  F:\civerplay-inventario\tablero` (¡el `data.json` vive en el subfolder
  `tablero\`, no en la raíz!).
- **Dominio:** túnel Cloudflare `inventario.civerplay.com →
  http://127.0.0.1:18790` + CNAME DNS proxied (API directa de
  Cloudflare). Misma zona `civerplay.com`, sin tumbar civerplay.com ni
  Jellyfin (`:8096`).
- **Lógica única:** `inventario_core.py` — web, CLI y API llaman a las
  mismas funciones. Una función que solo exista en el botón y no en
  CLI/API no cuenta como hecha.
- **Datos:** `tablero/data.json` + `tablero/files.json` (archivos por
  folder, clave `drive_folder_id`) + `tablero/index.html` +
  `index-standalone.html`. Regla de un solo escritor: solo los escriben
  `export_all.py` (con guarda) y las copias desde git (con guarda).
  Ningún otro proceso escribe en `tablero/`.

## Login (real, del lado del servidor)

- El tablero pide login ANTES de mostrar nada: `/login.html`. Sin sesión
  válida, `/` y los JSON redirigen a `/login.html`.
- Usuario y contraseña: las elegidas por Rubén. Verificación DEL LADO
  DEL SERVIDOR en `servir.py`, contra `auth.conf` leído en runtime.
  Sesión por cookie HttpOnly de 12 h (`sessions.json` en Lenovo,
  sobrevive reinicios) + botón de cerrar sesión.
- **La contraseña NO va en GitHub, NO va en `data.json`, NO va en ningún
  informe ni en ningún archivo que se suba a Drive o al repo. Vive solo
  en `F:\civerplay-inventario\auth.conf`** (fuera del tablero público),
  formato `usuario=...` / `contrasena=...`. Nunca se commitea, nunca
  entra en `MANIFEST.sha256`, nunca se imprime en logs ni informes.
- Token de API (Bearer): se genera en el panel o con
  `POST /api/v1/auth/token`; se muestra **una sola vez**; en el servidor
  solo queda su hash sha256 (`api-tokens.json` en Lenovo, nunca en el
  repo).

## Sincronización cada 5 min (con guarda por contenido)

- Tarea `CiverPlayInventarioSync` (cada 5 min) corre
  `sincronizar-tablero.ps1`: `migrar-columnas.py` (idempotente) +
  `export_all.py` + `build_tablero.py`, verifica folders == total y
  escribe `sync-status.json` + `sincronizar-tablero.log` (append).
- El navegador recarga `data.json`/`files.json` cada 5 min con `?v=` y
  `cache: no-store`, sin recargar la página. Arriba se ve "Última
  actualización: <fecha/hora MST>" y "Verificados: X / total"; si tiene
  >15 min, avisa que está desactualizado. Cuenta atrás "Próxima
  actualización automática en: MM:SS".
- **Guarda por CONTENIDO, nunca por mtime** (lección de la regresión del
  22:52 MST Dec 9, cuando el dominio retrocedió de 131 a 10 verificados):
  solo se regenera desde la DB si la DB tiene MÁS trabajo terminado
  (verificado_ok + dudoso + papelera + eliminado) que lo servido. La
  DB de Lenovo va por detrás de la local y su `mtime` no dice nada.
- **Blindaje anti-regresión en `export_all.py`:** antes de escribir
  `data.json`, compara el trabajo terminado nuevo con el servido; si el
  nuevo trae más de 5 menos, NO escribe nada y sale con
  `ALERTA_REGRESION` (exit 2). Override explícito solo con
  `CIVERPLAY_FORCE_EXPORT=1`. Tolerancia 5: un re-marcado manual o una
  restauración pueden bajar el conteo en 1-2 de forma legítima.
- **Botón "Forzar actualización":** `POST /api/v1/system/refresh` (git
  pull si hay novedad + regen con guarda), muestra "Actualizado a las
  HH:MM:SS" con el resultado o el error exacto. También por CLI
  (`system refresh`) y API.
- Publicación local cada 15 min (`publicar-tablero.sh`, con lock, commit
  + push con recibo).

## Publicación a Lenovo (por GitHub-pull, no por scp)

- `mesh scp` a Lenovo se rompe con archivos >~100 KB; `data.json` (15 MB)
  debe ir por Drive/rclone o bajarse desde GitHub con script en Lenovo.
- `sync-lenovo.ps1`: git fetch + archive, verifica `MANIFEST.sha256`,
  copia, regenera, cambia el servidor si hace falta, vigilante PT1M,
  crea la tarea de sync PT5M, prueba login y concurrencia. Antes de
  copiar desde git, respalda lo servido a `data.json.bak`/`files.json.bak`;
  si git trae menos trabajo terminado que lo servido (caída >5),
  RESTAURA lo servido y registra `ALERTA_REGRESION`.
- Si `servir.py` o `inventario_core.py` cambiaron en la copia, el sync
  reinicia el proceso de :18790 (el proceso vivo sigue con el código
  viejo en memoria); si no cambiaron, no se toca.

## Vigilante del servidor

`vigilar-tablero.ps1` (tarea `CiverPlayInventarioWatch`, cada 1 min):
verifica HTTP 200 real en :18790; si no hay 200, mata el proceso wedged
y relanza `servir.py`. El chequeo HTTP usa `[System.Net.HttpWebRequest]`
con `AllowAutoRedirect=$false` (el `Invoke-WebRequest
-MaximumRedirection 0` devolvía el 302 con Response null y mataba el
`servir.py` sano cada 5 min — corregido 23:0x MST Dec 9 en los 4 scripts:
`sync-lenovo.ps1`, `vigilar-tablero.ps1`, `reparar-tablero.ps1`,
`check-estado.ps1`).

## Controles (panel "Controles", tras el login)

- **Estado en vivo:** última actualización, verificados X/total, bloque
  actual, próximo folder, inspección pausada, cuenta prioritaria,
  servidor 200, cola pendiente, papelera.
- **Inspección:** Pausar / Reanudar, "Verificar siguiente bloque", cuenta
  prioritaria (las 5), "Re-verificar este folder" desde el detalle.
- **Por folder (detalle):** Marcar dudoso / verificado / pendiente,
  Aprobar renombre, Pedir re-verificación, Renombrar folder, Papelera,
  Recuperar, Mover/Copiar a otra cuenta, Asignar TMDB, Descargar video,
  editar metadata, subir póster/backdrop/subtítulo.
- **Archivos:** renombrar cada archivo en Drive de verdad, con
  confirmación y nombre anterior en el registro. "Enviar a papelera" por
  folder y por archivo (papelera de Drive, recuperable, NUNCA borrado
  permanente directo). Sección "Papelera" + "Recuperar" por ítem y
  "Vaciar papelera" solo con doble confirmación y solo lo mandado por el
  tablero. Borrado permanente SOLO desde papelera y SOLO con doble
  confirmación; nunca directo de un folder con video.
- **Borrado en lote por ID:** un clic borra TODO el conjunto filtrado
  (los miles, no solo la página visible). Ejecución en el servidor, en
  segundo plano, 5 trabajadores (uno por cuenta), lotes de 100, progreso
  "X de Y (Z%)", folders/min y ETA. Cada folder por su
  `drive_folder_id` + `drive_url`, NUNCA por el nombre (los nombres se
  repiten). Doble confirmación: la segunda pide ESCRIBIR el número exacto.
- **Cómo funcionan sin romper nada:** los controles NO escriben directo
  en Drive desde el navegador. Cada control crea una solicitud en la
  tabla `control_queue` (acción, folder, cuenta, quién, fecha, estado
  pendiente/en_curso/hecho/fallido, resultado) y en
  `F:\civerplay-inventario\control-queue.json`. Los agentes de inspección
  leen la cola cada ciclo, ejecutan con verificación real
  (ffprobe/TMDB/Drive) y marcan como hecha con evidencia.
  Pausar/Reanudar y cuenta prioritaria escriben además
  `control-state.json` + tabla `control_state`.
- **Registro y deshacer:** cada acción queda en `audit_log` (qué, cuándo,
  nombre anterior, resultado) visible en el panel, con botón Deshacer
  donde es posible. `recuperar_papelera` devuelve el folder a su
  `estado_anterior` (por defecto `pendiente`).
- **Montajes:** sección "Montajes" (tras login), CLI `mounts
  list|mount|unmount|restart|verify|create|delete|system-restart` y API
  `/api/v1/mounts...`. Estado vivo/caído verificado en vivo (proceso
  rclone mount; nunca se lista el montaje — la unión es muy lenta).
  NO usar las letras M:–U: en Jellyfin (LocalSystem no las ve).
- **Bibliotecas CiverPlay:** listar bibliotecas de Jellyfin con
  carpetas/tipo/ítems/estado, crear biblioteca, asignar montajes
  inventariados, agregar/quitar/cambiar carpetas, escaneo manual. Ver
  skill `civerplay-jellyfin` para la API de Jellyfin.

## API REST `/api/v1/` (misma lógica que web y CLI)

Auth: cookie `civerplay_sesion` (POST `/api/v1/login`) o Bearer. Sin
sesión ni token: 401. Respuestas JSON con `ok: true/false`. Las acciones
destructivas exigen `confirmar: true` (y `doble_confirmacion: true`
para borrado permanente / vaciar papelera).

| Grupo | Endpoints principales |
|---|---|
| Auth | `POST /login`, `POST /logout`, `POST /auth/change-password`, `POST /auth/token` |
| Sistema | `GET /status`, `POST /system/regenerate`, `POST /system/refresh`, `GET /db/backups`, `POST /db/backup`, `GET /audit`, `POST /audit/{id}/undo` |
| Folders | `GET /folders`, `GET /folders/{id}`, `POST /folders/new`, `POST /folders/{id}/verify|rename|trash|restore|metadata|poster|backdrop|subtitulo|mark|move|copy|merge|tmdb`, `GET /export` |
| Archivos | `POST /files/rename`, `POST /files/trash`, `POST /files/restore` |
| Papelera | `GET /trash`, `POST /trash/{id}/restore|delete-permanent`, `POST /trash/empty` |
| Control | `POST /control/pause|resume|priority|next-block`, `GET /control/queue`, `POST /control/queue/{id}/retry` |
| Lote | `POST /folders/bulk-delete-preview|bulk-delete`, `GET /bulk-jobs[/{id}]` |
| Montajes | `GET|POST /mounts[/{id}]`, `POST /mounts/{id}/mount|unmount|restart|verify|delete`, `POST /mounts/system-restart` |

Detalle completo con ejemplos de curl en `API.md`.

## CLI `civerplay-inventario` (misma lógica, sin HTTP)

```bash
civerplay-inventario folders list --cuenta hola_planets
civerplay-inventario folder verify <id>
civerplay-inventario folder rename <id> --nuevo "..." --confirmar
civerplay-inventario folder trash <id> --confirmar
civerplay-inventario folder restore <id>
civerplay-inventario trash list
civerplay-inventario system status
civerplay-inventario control pause | resume
civerplay-inventario db backup
civerplay-inventario mounts list
# --json para salida JSON, --help por subcomando
```

En Lenovo NO hay ffprobe ni Whisper: `verify` comprueba en Drive + TMDB
y encola la verificación completa en `control_queue` para los agentes —
nunca se finge una verificación no hecha.

## Verificación en navegador (cómo comprobar que funciona de verdad)

- Entrar a `https://inventario.civerplay.com` con el login, sin acciones
  destructivas: mirar números, última actualización (debe ser de hace
  minutos), Controles cargando, selección de fila (aparece la barra con
  Enviar a papelera / Renombrar / Re-verificar / Editar metadata /
  Exportar), detalle de un folder (archivos, acciones, subir póster),
  Montajes (lista viva o error exacto), cerrar sesión (vuelve a
  `login.html` con campos vacíos).
- Verificación 00:37–00:42 MST Dec 10: login OK, cerrar sesión OK,
  Controles OK, selección OK, detalle OK; fallos entonces: Montajes
  intermitente ("API sin respuesta"), última actualización con 27 min de
  retraso, "Por cuenta" sumaba sin video 5.463 (= eliminados), botón ✕
  Cerrar del detalle no respondía, Bibliotecas CiverPlay no existía.
- Si el navegador no carga pero Lenovo responde 200 en local, lo roto es
  el egress de la VM (curl 000), no el tablero: verificar desde Lenovo o
  desde el navegador en la nube antes de declarar caída.

## Qué NO hacer

- No servir el tablero con `http.server` de un hilo (502).
- No sincronizar por mtime ni publicar con menos trabajo terminado
  (regresión del 22:52). Guarda por contenido, siempre.
- No escribir en `tablero/` desde ningún proceso que no sea
  `export_all.py` o la copia desde git.
- No poner la contraseña en GitHub, `data.json`, Drive, informes ni
  logs. Solo en `F:\civerplay-inventario\auth.conf`.
- No declarar que algo funciona sin haberlo visto responder en vivo
  (curl con HTTP real, navegador, logs del servicio).
- Nada en `/tmp`, nada en `C:` en Lenovo. Sin secretos en informes, repo
  ni logs.

## Dónde está cada cosa

| Qué | Dónde |
|---|---|
| Servidor + lógica | Lenovo `F:\civerplay-inventario\servir.py`, `inventario_core.py` |
| CLI | `civerplay-inventario.py` (Lenovo: `civerplay-inventario` en PATH) |
| API | `API.md` (endpoints, parámetros, ejemplos de curl) |
| Datos servidos | `F:\civerplay-inventario\tablero\` (`data.json`, `files.json`, `index.html`, `login.html`) |
| Sync 5 min | `sincronizar-tablero.ps1` (tarea `CiverPlayInventarioSync`), `sync-status.json` |
| Sync por git | `sync-lenovo.ps1` (+ `MANIFEST.sha256`) |
| Vigilante 1 min | `vigilar-tablero.ps1` (tarea `CiverPlayInventarioWatch`) |
| Reparación | `reparar-tablero.ps1`, `servir-http.bat` |
| Auth | `F:\civerplay-inventario\auth.conf` (solo Lenovo), `api-tokens.json` (solo hashes) |
| Túnel/DNS | Cloudflare: túnel `inventario.civerplay.com → http://127.0.0.1:18790`, CNAME proxied |
| Repo | `PabloArboledai/kaggle-models-monorepo`, rama `civerplay-inventario` (`ops/civerplay-inventario/servir.py`) |
