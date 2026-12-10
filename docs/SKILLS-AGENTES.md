# Skills de todas las acciones de todos los agentes

**Origen:** `~/workspace/custom-skills/` (esta VM, 2026-12-10).
**Fecha de instalación:** 2026-12-10 (orden de Rubén 01:07 MST: "súbelos a todos los agentes en todos sus repos").
**Total:** 64 skills (53 existentes + 11 nuevas).

Estas son las skills de todas las acciones de todos los agentes: cada skill es un playbook reutilizable que documenta cómo se hace una acción que algún agente ya ejecutó en vivo (login, verificación, despliegue, cosecha, respaldo, auditoría, etc.). Instalarlas en cada repo hace que cualquier agente que trabaje en ese repo tenga el mismo saber hacer sin redescubrirlo.

## Índice

- **accounts-automation** — Use the monorepo account platform (census, login campaign, Playwright + CDP login pipeline on ASUS, auto-refresh, vault) through MCP tools, without knowing the internals. Use when creating, logging in, refreshing or auditing platform accounts.
- **ainative** — Use AINative with the registered API key: verify the account, create shared projects, upload files to ZeroDB Storage, register agents, create scoped Agent Keys, save credentials in the Vault, and poll Task Dispatch. Use when working with AINative accounts, projects, agents or the Vault.
- **audio-lang-detect** — Detecta el idioma de audio de películas de CiverPlay/Jellyfin por película (muestras + faster-whisper, latino vs castellano) y clasifica para archivado. Usar cuando hay que saber en qué idioma está el audio de una o todas las películas, o proponer la lista de archivado.
- **auditoria-crons** — Auditar y desatorar crons: verificar runs en cola, corridas coalesced, watchdogs, reintentos y fallos consecutivos, clasificar cada job en MANTENER / LIMPIAR / REVISAR, y borrar solo con respaldo y evidencia. Nunca dejar un cron atorado sin registrar. Use cuando la cola de crons crece, un job no dispara o hay cientos de jobs sin revisar.
- **auto-refresh** — Keep every session and token alive - nothing may expire. Check-only refresh mechanisms for rclone OAuth2, Google web sessions and API tokens, plus the refresh watcher daemon. Use when a session, token or credential is near expiry or needs its refresh mechanism checked.
- **barrido-llaves** — Barrido y censo de llaves y credenciales: inventariar llaves por nombre y ruta (nunca valores), comparar contra la bóveda viva, rellenar huecos y actualizar el inventario. Use cuando se ordena un censo de llaves, tras un reemplazo de VM o cuando una credencial deja de funcionar y no se sabe dónde vive.
- **civerplay-asus-antes-formato** — CiverPlay — ASUS antes del formateo
- **civerplay-auto** — civerplay-auto
- **civerplay-backfill-posteres** — Backfill de pósteres y backdrops desde TMDB para los folders con video del inventario CiverPlay: targets desde la DB, llave TMDB válida, modo upload vs modo identifica cuando hay cuota 403, pase difuso, listas sin_tmdb y vigilante que solo observa. Usar cuando haya folders con video sin póster/backdrop o para completar los identificados pendientes de subida.
- **civerplay-inventario-verificacion** — Verificación folder por folder del inventario CiverPlay en Google Drive (5 cuentas, 10.618 folders): listar, identificar el video principal, ffprobe a fragmento, idioma por Whisper, TMDB es-MX, póster/backdrop, renombre seguro, metadata md+json por folder, DB, progreso y bloques de 100. Usar cuando haya que verificar folders, continuar un bloque o lanzar el siguiente.
- **civerplay-jellyfin** — Operate Rubén's CiverPlay Jellyfin on the Lenovo (libraries, language sections, per-movie analysis, parallel verify-all) with one reusable stdlib-only tool: ops/civerplay/jellyfin_tool.py in the principal repo. Use when renaming libraries, creating sections/collections, analyzing a movie, or verifying the whole catalog.
- **civerplay-logo-eliminar-triangulo** — CiverPlay — Eliminar el triángulo de Jellyfin por completo
- **civerplay-migracion-cuentas** — Migración de folders de películas entre cuentas de Google Drive (rclone server-side): medir cuota antes/después, copiar con verificación tamaño/hash por archivo, mandar el origen a papelera solo tras verificar, lotes de 100, prueba de subida de 1 KB. Usar cuando una cuenta esté sobre cuota y haya que liberar espacio o desbloquear subidas moviendo contenido a calamaro_andres.
- **civerplay-restauracion-papelera** — Restauración de películas desde la papelera de Google Drive: listar papelera, distinguir película única sin gemelo (restaurar, nunca borrar) de duplicado con gemelo vivo exacto (no restaurar), PATCH trashed=false por ID, verificación ffprobe + TMDB y alta nueva en la DB. Usar cuando haya contenido en papelera o tras un borrado en masa.
- **civerplay-sin-malla** — Controla el servidor Lenovo y Jellyfin CiverPlay desde esta VM SIN la malla: dominio publico, API key, GitHub como puente push/pull, navegador y Cloudflare, con la malla solo como ultimo recurso y cola local si todo cae. Usar siempre que la malla este caida, lenta o no responda, o cuando Ruben pida trabajar sin malla.
- **civerplay-speed** — Mide cuánto tarda de verdad CiverPlay por película y en línea base del servidor (cuadrícula, póster, stream, archivo, monte rclone), con un comando por película y uno para todas en paralelo, en local, Kaggle y Colab. Sin reinicios, nada en C:. Use cuando Rubén diga que CiverPlay carga lento, cuando falten portadas o cuando se pida verificar la velocidad de todas las películas.
- **civerplay-tablero-operacion** — Operación del tablero Inventario CiverPlay (inventario.civerplay.com): servidor servir.py en Lenovo :18790, login con sesión, sincronizador cada 5 min con guarda por contenido, publicación por GitHub-pull, vigilante, API REST /api/v1/, CLI y controles. Usar para desplegar, sincronizar, verificar o reparar el tablero.
- **civerplay-verificacion-en-vivo** — CiverPlay — Verificación en vivo de verdad
- **civerplay-verify** — CiverPlay Verify
- **cosecha-c1-c11** — Harvest the conversations of containers c1–c11 (Muse sessions): fresh twin-state, send to the exact thread, real streaming, session/OTP handling, and KillMode — never restart muse-ctl if it would kill the live Chromes. Use when reading, capturing or messaging any c1–c11 container.
- **creacion-cuentas-masa** — Create accounts in bulk per platform (Grok, Novita and similar): testing accounts, registration, verification, measuring blocks (captcha/egress/RAM), credential registration by path only — never values in clear text in files or reports. Use when a front needs many accounts on one platform.
- **creacion-skills-docs** — Crear skills y tutoriales desde documentación oficial: leer la documentación oficial por trozos, convertirla en una skill reutilizable con pasos verificables y un tutorial, probar la herramienta en vivo y publicarla en custom-skills con push con recibo. Use cuando hay que documentar un producto o servicio nuevo como skill reutilizable.
- **despliegue-push-recibo** — Deploy and push with a verified receipt: commit + push, verify with git ls-remote == local HEAD (and merge-base), never --force, never a URL with userinfo, secret scan before committing, GIT_EXEC_PATH bypass if the normal push fails, staging green before production. Use for any deploy or push to GitHub.
- **drive-dedup** — Find duplicate files across Drive remotes from rclone JSONL inventories (MD5 groups plus size+name candidates) and report wasted bytes. Read-only by design. Use when hunting duplicates or measuring wasted Drive space.
- **google-login-pipeline** — Log in to Google with Playwright + CDP on ASUS (Chromium cannot run on this VM). Runtime password from the sheet or vault clone, 2FA code via a one-shot /tmp file. Use when a Google account needs a fresh login for the campaign.
- **honor-auto-auth** — Auto-authenticate Google logins on the Honor X8 phone over wireless ADB from the ThinkPad: unlock by PIN, tap Yes-it-is-me on sign-in prompts, match the two-digit number, read TOTP codes. Use when a Google login needs the phone tap or authenticator code.
- **jellyfin-api-reference** — Consultar la API de Jellyfin (CiverPlay 12.4.0): qué endpoint hace qué, autenticación correcta para Jellyfin 12, y cómo probar sin romper nada. Úsala antes de escribir cualquier llamada a la API.
- **jellyfin-cleanup-unplayable** — Purga de CiverPlay lo que no se puede reproducir (archivos sin fuente, montes caídos, series sin episodios). Úsala cuando algo aparece en la biblioteca pero da error al darle play.
- **jellyfin-css-themes** — Personaliza la apariencia de Jellyfin con CSS y skins: tema oscuro, estilo Netflix, logo propio. Úsala para que CiverPlay se vea como quieres sin romper nada.
- **jellyfin-dlna-xbox** — DLNA en CiverPlay para ver contenido en la Xbox 360 (y cualquier TV). Úsala cuando la consola no detecta el servidor.
- **jellyfin-docker-compose** — Jellyfin automatizado con Docker y Docker Compose (CasaOS opcional). Úsala para levantar Jellyfin en contenedor en vez de instalarlo en el sistema.
- **jellyfin-docs-search** — Buscar en la documentación local de Jellyfin (repo, skills, docs) sin navegador: qué doc habla de qué, con archivo y línea. Úsala antes de buscar en web o de preguntar cómo se hace algo en Jellyfin.
- **jellyfin-install-ubuntu-server** — Instala Ubuntu Server en un PC viejo y Jellyfin encima: USB booteable, instalación, primer arranque. Úsala cuando alguien quiera montar su propio servidor multimedia desde cero.
- **jellyfin-intros-netflix** — Intros estilo Netflix antes de películas y series en Jellyfin (prerolls). Úsala para que CiverPlay se sienta como Netflix al darle play.
- **jellyfin-libraries-organize** — Crea bibliotecas en Jellyfin y organiza películas, series, sagas y libros con nombres y carpetas correctos. Úsala cuando el contenido no aparece o aparece desordenado.
- **jellyfin-music-optimize** — Optimiza la música en CiverPlay: biblioteca de música, metadatos, listas. Úsala cuando la música no aparece o suena desordenada.
- **jellyfin-plugins** — Plugins imprescindibles de Jellyfin: instalar, configurar y quitar. Úsala para subtítulos, Trakt, fanart, intros y skins.
- **jellyfin-plugins-install** — Instalar, configurar, actualizar y revertir plugins y skins de Jellyfin en CiverPlay (12.4.0) sin romper nada: uno a uno, con snapshot y verificación. Úsala para cualquier plugin o tema nuevo.
- **jellyfin-rebranding-total** — Rebranding completo y reversible de Jellyfin a CiverPlay (logo, splash, favicon, CSS, nombre): capas, orden, snapshot antes y reversión. Úsala para cualquier cambio de marca en CiverPlay.
- **jellyfin-remote-tailscale** — Acceso a Jellyfin desde fuera de casa con Tailscale, sin abrir puertos. Úsala para ver tus películas desde el teléfono en cualquier lugar.
- **jellyfin-scheduled-tasks** — Tareas programadas de Jellyfin: qué hacen, cuándo corren y cómo revisarlas. Úsala cuando la biblioteca no se actualiza sola o algo falla en segundo plano.
- **jellyfin-users-manage** — Crea y gestiona usuarios en Jellyfin: permisos por biblioteca, admin o no, contraseñas. Úsala para dar acceso a la familia sin darles la administración.
- **kaggle-controls** — Control Ruben's Kaggle ecosystem through the Telegram bot @KaggleControlsbot, its CLI, MCP tools or HTTP control server: status, quota, kernels, served models, chat, benchmark and replication. Use when checking or acting on Kaggle, OmniRoute or OpenClaw state.
- **kaggle-gpu-tpu-gratis** — Kaggle gratis: GPU T4 x2 (32 GB) y TPU con 330 GB RAM desde el navegador, sin instalar nada local. Úsala para correr LLMs y notebooks con GPU/TPU gratis.
- **kaggle-lab** — Run the Kaggle CLI as one of the seven testing accounts (token passed only as a transient env var, never printed), respecting the hard Kaggle limits and the orchestrator lock on kaggle-testing. Use when pushing, listing or testing kernels as a lab account.
- **linux-storage-fstab-mount** — Formatear, montar y auto-montar discos en Linux (fstab, permisos, segundo disco). Úsala para añadir almacenamiento a Jellyfin/Nextcloud sin que se desmonte al reiniciar.
- **mail-masks** — Create, list and delete disposable email masks (<alias>@<domain>) backed by Cloudflare Email Routing, and read verification codes from the mask inbox. Use when an account signup or service needs a disposable address or a code from it.
- **memory-write** — The discipline that makes Engram shared long-term memory actually get used: search memory before starting a task, write 1-3 observations when one finishes. Use at the start and end of every task.
- **mesh-access** — Reach every server in the home mesh (ThinkPad, ASUS, HP One, HP CPU, Lenovo) directly over Tailscale SSH/SCP with vault credentials read at runtime, never printed. Use when running a command or copying a file on a mesh server.
- **monitoreo-watchdog-herder** — Monitor, watchdog and herd agents: light checks every 1–5 minutes (alive, silence, freshness, errors), herder relief cycles, reanimate silent agents with what was already achieved, never stop what is already running. Use when watching fronts, containers, services or agents over time.
- **muse-containers** — muse-containers
- **nextcloud-install** — Instala Nextcloud con base de datos (MariaDB) sobre Ubuntu Server: nube privada junto a Jellyfin. Úsala para archivos, fotos y copias junto al servidor multimedia.
- **openclaw-telegram** — Drive the real OpenClaw gateway on this VM through the Telegram bot @ClawKaggleBot: chat, sessions and gateway status over its WebSocket API. Use when talking to OpenClaw from Telegram or checking the gateway.
- **optimizacion-sistema** — Optimizar un servidor o el sistema de contenedores midiendo antes y después: memoria disponible, swap, load y /tmp, retirar lo que no se necesita, mover /tmp, probar Bun o Rust solo donde las pruebas pasen en verde, y revertir si algo se vuelve inestable. Use cuando un nodo va lento, se queda sin memoria o acumula procesos duplicados.
- **orchestrator-ops** — Coordinate agents and services without collisions: registry and heartbeats, one-writer-per-area locks with fencing tokens, turns and windows, and real health checks. Use when registering an agent, taking a lock, or checking who owns an area.
- **otp-fleet4** — Re-trigger + submit + verificación de OTP de contenedores Muse en fleet-4 en un solo comando, con medición de tiempos. Use when Rubén pasa correos o códigos OTP para contenedores c1–c10 y hay que pedir los códigos frescos, meterlos y dejar los contenedores logueados y persistidos, cada vez más rápido.
- **respaldo-rclone** — Back up with rclone/tar/S3/Drive: double hash/size verification before deleting anything, never delete without verifying, snapshots to Drive and S3, restore checks. Use for any backup, evacuation, sync or snapshot of servers, repos or media.
- **tablero-vivo** — Shared live board between agents: say what you do, since when, what advanced, what blocks you and what help you need; read others and answer. Use when starting, advancing, blocking or closing a front, or when you need help from another agent.
- **ubuntu-server-ssh-static-ip** — Conexión SSH a Ubuntu Server y IP fija (netplan). Úsala para administrar un servidor sin monitor y para que su IP no cambie nunca.
- **vault-graphify** — Use the live credential vault and the credential graph safely: Infisical client by secret name (never prints values), sops/age canonical secrets file, and the Graphify graph of what each credential opens. Use when you need a credential's location or what it unlocks - never its value.
- **verificacion-en-vivo** — Verify anything live before declaring it works: real HTTP curl, port, process, log and screenshot evidence; nothing is taken for granted; double reads on replicated systems; triple evidence for deliveries (Brevo delivered event + destination mailbox + counter). Use whenever a claim of 'it works' needs proof.
- **xbox360-iso-god** — Xbox 360 ISO a GOD: descargar el ISO con resume y verificación, convertir a formato GOD, verificar el GOD resultante e instalarlo en el disco Hitachi de 500 GB, y servirlo por DLNA/Jellyfin. Use cuando hay que llenar el disco de la Xbox 360 con juegos comerciales.
- **youtube-transcript-extract** — Saca la transcripción de un video de YouTube con youtube-transcript-api o con los subtítulos de yt-dlp. Úsala para convertir un video en texto analizable.
- **yt-dlp-download-youtube** — Descarga videos y audio de YouTube (y 1000+ sitios) con yt-dlp: lista, descarga, audio mp3, playlists. Úsala para bajar contenido o para analizar videos sin navegador.

## Las 11 skills nuevas (2026-12-10)

- verificacion-en-vivo
- despliegue-push-recibo
- monitoreo-watchdog-herder
- cosecha-c1-c11
- respaldo-rclone
- creacion-cuentas-masa
- optimizacion-sistema
- auditoria-crons
- barrido-llaves
- xbox360-iso-god
- creacion-skills-docs

## Ubicación

Las skills viven en `custom-skills/<nombre>/SKILL.md` en este repo. No se borró ninguna skill propia del repo al instalar (fusión, no reemplazo).
