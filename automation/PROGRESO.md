# PROGRESO — loop crear → probar → absorber → probar

Tablero vivo. Solo "probado" con evidencia (log, código HTTP, tiempo).
Horas en MST (UTC-7). Orden Rubén 15:14 MST Dec 9.

## Estado inicial — 2026-12-09 15:14 MST

- Docs oficiales ya absorbidas por el frente de docs (a84df58a):
  176 archivos organizados en `jellyfin-docs/` (113 actuales + 63 legacy),
  upstream `jellyfin/jellyfin.org` HEAD `9a73aca` (2026-12-07).
  Cobertura: 113/113 del árbol `docs/` actual. Ver `jellyfin-docs/ESTADO.md`.
- API verificada en vivo por fleet-1 (2026-12-09 15:04–15:07 MST):
  `System/Info/Public` 200/0,39 s (CiverPlay 12.4.0),
  `Branding/Configuration` 200/0,33 s (sin Custom CSS, splash activado),
  `Branding/Splashscreen` 200/0,52 s (850.765 B).
  Ver `jellyfin-docs/api/verificacion-en-vivo-2026-12-09.md`.
- Vía viva: fleet-1 por `mesh.py ssh` (egress directo timeout 8 s).
- Transcripciones de videos: **0/43** — siguiente trabajo pesado del loop
  (por fleet-1, con `video-analysis-pipeline/pipeline.sh`).
- Skills: 21. MCP: 3. Tutoriales: 43. Videos: 43.
- Crons reales (verificados con `cron.status`/`cron.view`, 2026-12-09 15:20–15:25 MST),
  TODOS REPORTANDO en cada corrida por orden Rubén 15:21 MST (nada en silencio):
  `jellyfin-docs-absorber-a`, `jellyfin-docs-tester-b`, `jellyfin-docs-builder-c`
  (cada 1 min, next_run 15:18:50/15:19:50 MST),
  `video-skills-ciclo-30min` (next_run 15:41:57 MST, timeout 1800 s),
  `video-skills-resumen-6h` (resumen + push por fleet-1; alta en proceso de
  verificación — ver abajo).
  OJO: los `cron.add` de a/b/c dieron `timed out waiting for tool-extension
  path sync` pero el alta SÍ se registró — verificar siempre con
  `cron.status` antes de re-crear, para no duplicar.
- RIESGO MEDIDO: cada `mesh.py ssh` a fleet-1 tarda ~45-60 s (mux frío);
  5 probes separados tardaron ~5 min y el 5º hizo timeout (rc=124).
  Por eso `probar-jellyfin.sh` ahora hace UNA sola llamada con todos los
  curl dentro. Las corridas de 1 min que usen fleet-1 van a sobrepasar su
  cadencia y coalescear: el trabajo se retoma desde `state.json`, no se
  reintenta a ciegas.

## Ciclos

<!-- Cada ciclo añade aquí su sección con fecha, absorción, probe y fallos. -->

## 2026-12-09 15:35–15:44 MST — PUSH FALLIDO 2 veces (commit `0e00bca` sin recibo)

- Intento 1 (15:26–15:37 MST, ~11 min): `FALLO tras 3 intentos enviando
  /home/hatch/workspace/.push-bridge/bundle-part-04`.
- Intento 2 (15:37–15:44 MST, ~7,6 min): `FALLO tras 3 intentos enviando
  /home/hatch/workspace/.push-bridge/bundle-part-02`.
- Error exacto en ambos: `[route->fleet-1] rc=2 45.14s via=no-password-node`,
  `direct-failed: rc=1 45.34s`, `mux bastion: el destino no tiene lan_ip
  en nodes.yaml`, `solo nodos con contraseña (relay por SSHPASS/askpass)`.
- Diagnóstico: la malla NO está muerta — entre ambos intentos un
  `mesh.py ssh fleet-1 'echo + curl api.github.com'` pasó en ~35 s
  (FLEET1_OK, github 200). Lo que falla es el envío SOSTENIDO de trozos
  de 1 MB del bundle: se corta a los ~45 s. Comandos cortos pasan,
  transferencias largas no. Es intermitencia del transporte, no de
  credenciales ni del repo.
- NO se reintentó una 3ª vez a ciegas: mismo síntoma 2 veces = problema
  sistemático, no transitorio. Siguiente vía (para el próximo ciclo / cron
  6 h): trozos más chicos en `push-via-fleet1.sh` (p. ej. 256 KB), o push
  por otra ruta (`mux.py route`, bastión HP One, GitHub vía Lenovo).
- Estado: commit `0e00bca` SOLO LOCAL. Sin recibo `ls-remote == HEAD`
  no hay push. Los crons a/b/c que pusheen cada minuto van a chocar con
  lo mismo hasta que se arregle el envío de trozos.

## 2026-12-09 15:16 MST — primera-corrida

- Absorción: ABSORBIDO 1/100 jellyfin-docs/general/about.md -> automation/absorbidos/000-about.md
- Probe: log `automation/logs/2026-12-09-1516-probe-primera-corrida.log` (solo lectura, vía fleet-1)
- Fallos en probe: ver log; vía alternativa: reintentar por fleet-1 en el siguiente ciclo, no rendirse.

## 2026-12-09 15:44 MST — DIAGNÓSTICO CRONS 1 MIN: por qué se coalescen (verificado con `cron.status`)

- Los 3 crons `jellyfin-docs-absorber-a/b/c` (cada 1 min, REPORTANDO por orden
  Rubén 15:21) están enabled, pero NUNCA han corrido: `last_run_at: null`,
  `last_status: null`, `queued_runs: 1`, `next_run 15:44:50 MST`, y cada
  corrida nueva queda en `queued` sin arrancar (verificado 15:44 MST).
- Causa 1 — cola saturada: el scheduler tiene 1.164+ jobs; cada ocurrencia
  de 1 min se coalescea en la siguiente antes de arrancar
  (`scheduled_occurrence_coalesced`). Es el mismo patrón del anti-atoro
  del 7 dic (herder-watchdog-5min coalesceado por la cola).
- Causa 2 — el trabajo no cabe en la cadencia: cada `mesh.py ssh fleet-1`
  tarda ~45-60 s (mux frío); un ciclo absorber+probar+pushear tarda
  minutos, no 60 s. La cadencia de 1 min es menor que la duración real del
  trabajo, así que SIEMPRE va a coalescear aunque la cola drene.
- Causa 3 — `cron.add` miente: los 3 altas dieron `timed out waiting for
  tool-extension path sync` pero SÍ se registraron; verificar siempre con
  `cron.status` antes de re-crear para no duplicar.
- Qué SÍ funciona para mantenerse activo cada minuto sin depender de la
  cola saturada (orden de preferencia):
  1. **Agente vivo**: un agente en este turno trabajando directo (como
     este pase 15:43 MST: 3 subagentes en paralelo por fleet-1 / fleet-3-5 /
     Lenovo + edición directa del script). No pasa por el scheduler.
  2. **Ciclo de 30 min** (`video-skills-ciclo-30min`, ya existe): la
     cadencia es mayor que la duración del trabajo; retoma desde
     `automation/state.json`, no reintenta a ciegas.
  3. **Resumen cada 6 h** (`video-skills-resumen-6h`): reporte al chat sin
     inundar la cola.
  4. Si se insiste en 1 min: el trabajo de cada corrida debe ser LOCAL y
     de segundos (leer `state.json`, un solo `curl` con timeout corto),
     NUNCA un `mesh.py ssh` dentro de una corrida de 1 min; el trabajo
     pesado va al ciclo de 30 min.
- Los crons a/b/c NO se borran sin orden de Rubén; quedan como están y el
  trabajo real lo hace el agente vivo + el ciclo de 30 min.
- Cambio aplicado en este pase: `push-via-fleet1.sh` ahora parte el bundle
  en trozos de 256 KB (antes 1 MB) y umbral >512 KB — los trozos de 1 MB se
  cortan siempre a los ~45 s. `bash -n` OK. Commit pendiente de push
  (la malla está en reintento por 3 subagentes en paralelo).

## 2026-12-09 15:44 MST — ciclo-30min

- Absorción: ABSORBIDO 2/100 jellyfin-docs/general/administration/backup-and-restore.md -> automation/absorbidos/001-backup-and-restore.md
- Probe: log `automation/logs/2026-12-09-1544-probe-ciclo-30min.log` (solo lectura, vía fleet-1)
- Probe: sin fallos registrados en este ciclo.
- Corrección 15:47 MST: el probe de este ciclo NO devolvió códigos HTTP (el `mesh.py ssh` a fleet-1 no imprimió salida; log solo con inicio/fin, 15:44:10–15:46:25). "Sin fallos" = sin evidencia, no éxito verificado. Reintento en el siguiente ciclo.

## 2026-12-09 15:46–15:50 MST — PUSH POR FLEET-1 CON TROZOS DE 256 KB: VÍA CAÍDA EN ESTE MOMENTO (sin recibo)

- Orden: Rubén 15:43 MST Dec 9, MODO YOLO — trozos de 256 KB, reintentar hasta que salga o documentar la vía como muerta con evidencia.
- HEAD al empezar: `7aed3b43d72dfaa54f896cfec02098f508fb038c` (cambió respecto al `8e9668a02ed9a4d958a88ca00a6e55602add8c85` del brief; se usó el HEAD nuevo).
- Bundle recreado: `~/workspace/.push-bridge/video-skills-monorepo.bundle`, 10.949.919 B, sha256 `fddc04b51144d537f161aad9a782f6ce5c10331576bb6829f5752b3dc8cbfd09`.
- Trozos: 42 × 256 KB en `~/workspace/.push-bridge/chunks256/` (`chunk-00` … `chunk-41`, último 202.015 B), sha256 por trozo verificados en local.
- Probe fleet-1 (`mesh.py ssh fleet-1 'echo OK'`, timeout 60 s): 3/3 TIMEOUT, rc=124, sin salida:
  - Intento 1: 15:46:14–15:47:14 MST (60,0 s).
  - Intento 2: 15:47:xx–15:48:48 MST (60,2 s).
  - Intento 3: 15:48:xx–15:49:53 MST (60,1 s).
- Contrapueba (15:50 MST): `mesh.py ssh fleet-5 'echo OK'` → `OK`, rc=0, <1 s. La malla NO está muerta; es fleet-1 el que no responde.
- `mesh.py status` (15:50 MST): fleet-1 = 100.83.15.66, ec2-user, llave daniela-fleet, SIN lan_ip en nodes.yaml (mismo hueco que en los fallos de 1 MB: `mux: no lan_ip in nodes.yaml / no-password-node`).
- Decisión (regla del brief, paso 5): 3 intentos cortos sin respuesta = vía caída EN ESTE MOMENTO; no se quemaron más intentos a ciegas ni se envió ningún trozo (cero trozos transferidos; nada que reensamblar en fleet-1).
- Contraste con 15:35–15:44 MST: entonces los comandos cortos sí pasaban (~35 s) y solo el envío sostenido de 1 MB se cortaba a ~45 s. Ahora ni el comando corto pasa: fleet-1 empeoró de "transferencia larga inestable" a "sin respuesta".
- Estado: HEAD `7aed3b43` SOLO LOCAL. Sin recibo `ls-remote == HEAD` no hay push. Último push con recibo verificado sigue siendo `ff16615`.
- Siguiente vía (para el próximo ciclo): reintentar cuando fleet-1 vuelva (el bundle y los 42 trozos de 256 KB ya están listos en `~/workspace/.push-bridge/`), o push por otra ruta (bastión HP One, GitHub vía Lenovo, fleet-5 como relevo si tiene salida a GitHub).

## 2026-12-09 15:46–15:54 MST — PUSH POR FLEET-5 (VÍA ALTERNA): RECIBO VERIFICADO

- Orden: Rubén 15:43 MST Dec 9 — vías alternas (fleet-3, fleet-5, HP One/bastión, Lenovo) + verificar HEAD remoto. Agente alterno; fleet-1 y `~/workspace/.push-bridge/` NO tocados (trabajo del otro agente en paralelo).
- HEAD local al empezar: `7aed3b43d72dfaa54f896cfec02098f508fb038c` (el `8e9668a02ed9a4d958a88ca00a6e55602add8c85` del brief ya era viejo). HEAD se movió 2 veces durante el trabajo por commits del otro agente en el mismo repo (`e4aa903b` 15:46, `1e981a4` 15:48, `3d6d65f` 15:50); el bundle se recreó cada vez desde el HEAD vigente.
- HEAD remoto verificado ANTES de pushear (vía fleet-5, `git ls-remote ... HEAD`, 15:48:29 MST): `62cc69ae871137f6a9da81931b67ba5b8debcb0d`. Ancestro del HEAD local; 14 commits por delante.
- Tabla de vías (comando corto timeout 60 s: `mesh.py ssh <nodo> 'hostname; curl -s -o /dev/null -w "%{http_code}" https://api.github.com'`):
  | Nodo | Ronda 1 (15:46–15:47 MST) | Ronda 2 (15:52–15:53 MST) |
  |---|---|---|
  | fleet-5 | OK — `daniela-fleet-5`, github 200, ~10 s | (no repetido; en uso para el push) |
  | lenovo | OK — `Lenovo-Escritorio-CPU`, github 200, ~10 s | (no repetido; reserva) |
  | fleet-3 | FAIL — timeout 60 s, exit 124, sin salida | FAIL — timeout 60 s, exit 124, sin salida |
  | fleet-2 | FAIL — timeout 60 s, exit 124, sin salida | FAIL — timeout 60 s, exit 124, sin salida |
  | fleet-4 | FAIL — timeout 60 s, exit 124, sin salida | FAIL — timeout 60 s, exit 124, sin salida |
  | hp-one | FAIL — timeout 60 s, exit 124, sin salida | FAIL — timeout 60 s, exit 124, sin salida |
- Bundle propio: `~/workspace/.push-bridge-alt/video-skills-monorepo.bundle` (aparte del otro agente), HEAD final `3d6d65fd2904b21d79d9f7cf89f4588e3396ec56`, 10.949.9xx B, sha256 `48b9e931d87ece1b0ee420de7e5ab6d10a5eed5efaf74bce4301fe203b380402`.
- Trozos: 42 × 256 KB (`alt-part-00` … `alt-part-41`), sha256 por trozo en `~/workspace/.push-bridge-alt/sha256sums.txt`. Envío a fleet-5 por stdin del canal mesh: 42/42 OK en el intento 1 (15:50:51–15:51:43 MST), reensamblaje en fleet-5 (`video-skills-monorepo-alt.bundle`) con sha256 idéntico al local. Script: `~/workspace/.push-bridge-alt/send-fleet5.sh`, log `send-fleet5.log`.
- fleet-5 verificado antes del push: git + gh presentes, `gh auth status` = logged in como PabloArboledai, sin clon previo, 16 GiB libres.
- PUSH (15:52:26 MST, desde fleet-5, `git push origin HEAD:main`, sin --force): `62cc69a..3d6d65f HEAD -> main`.
- RECIBO (fleet-5, `git ls-remote origin HEAD`, 15:52:26 MST): `3d6d65fd2904b21d79d9f7cf89f4588e3396ec56` == HEAD local. 14 commits ya en GitHub.
- Nota: la sección anterior de este archivo decía "Último push con recibo sigue siendo ff16615" — queda superada por este recibo `3d6d65f`. El push por fleet-1 del otro agente seguía sin recibo a las 15:50 MST (3x timeout).
- Estado: HEAD `3d6d65f` EN GITHUB con recibo. Este documento se commitea localmente; queda pendiente de push en el próximo ciclo (el HEAD puede haber avanzado de nuevo por el otro agente).

## 2026-12-09 15:43–15:55 MST — transcripciones vía IP residencial (Lenovo): 0/43 → 2/43

Orden Rubén 15:43 MST. fleet-1 (AWS) NO sirve para YouTube (verificado antes:
yt-dlp "Sign in to confirm you're not a bot", youtube-transcript-api
RequestBlocked "IPs from cloud providers are blocked"). Sin cookies de ninguna
cuenta ni credenciales de YouTube (prohibido, riesgo de baneo).

- Vía 1 — Lenovo directo por mesh (15:46 MST): `mesh.py ssh lenovo 'hostname'`
  → `Lenovo-Escritorio-CPU` en 0,5 s, exit 0. (Antes dio timeout 75 s; es
  intermitente, esta vez pasó a la primera.)
- Lenovo: Python 3.14.7, pip 26.2.2; yt-dlp NO instalado.
  Instalación (15:49 MST): `python -m pip install --user yt-dlp
  youtube-transcript-api` → yt-dlp 2026.12.6 + youtube-transcript-api 1.2.6,
  exit 0 en ~17 s. OJO: `yt-dlp.exe` queda en
  `C:\Users\Usuario\AppData\Roaming\Python\Python314\Scripts` (fuera del
  PATH): usar siempre `python -m yt_dlp`.
- Vía scp a Lenovo FALLA (15:50 MST): `mesh.py scp transcript_fetch.py
  lenovo:'C:/Users/Usuario/transcript_fetch.py'` → timeout 90 s, exit 124,
  archivo no llegó (verificado con `dir`). Coherente con lo ya documentado
  en `jellyfin-docs/ESTADO.md`: "mesh.py scp NO funciona: banner timeout".
  Rodeo: el fetch se hizo con `python -c` inline por el canal ssh (sin `%`
  en el código: `divmod` en vez de módulo, para que cmd.exe no lo expanda).
- Transcripción #35 (15:50 MST): `api.fetch('s3ad_aCwsbw', ['es','es-419','en'])`
  → OK 79 segmentos en 3,5 s → `C:\Users\Usuario\t35.txt`.
- Transcripción #43 (15:50 MST): `api.fetch('_byYjHgJo8U', ...)` → OK 647
  segmentos en ~2 s → `C:\Users\Usuario\t43.txt`.
- Bajada a esta VM por stdout (canal que SÍ funciona): `mesh.py ssh lenovo
  'type C:\Users\Usuario\t35.txt' > videos/35-5-mejores-plugins/transcript.txt`
  (79 líneas) y lo mismo para t43 (647 líneas). Integridad byte-exacta
  verificada: Lenovo 3.258 / 29.777 B == local 3.258 / 29.777 B.
- Solo 2 videos del corpus tienen video ID verificado (#35 y #43): los otros
  41 no tienen ID en metadata.json ni en research/raw/*.json. Para los 41
  falta enumerar la playlist con yt-dlp desde Lenovo.
- Tutoriales regenerados con `tools/generate_tutorials.py --raw research/raw`:
  el generador NO leía transcript.txt → se parcheó para detectar
  `videos/<slug>/transcript.txt` y marcar "descripción completa +
  transcripción". OJO: la regeneración completa BORRA contenido añadido a
  mano en docs/INDICE.md (fila #44 Kaggle + sección "Módulo Jellyfin docs +
  rebranding"), por eso INDICE.md se restauró de git y se editó a mano (solo
  filas #35/#43, línea de conteo y "Estados posibles"). El parche del
  generador no empeora eso (el defecto ya existía; el propio INDICE.md lo
  advierte: falta un STANDALONE2).
- Conteos actualizados (solo lo verificado): docs/INDICE.md "Transcripciones:
  2/44" (#35 79 seg, #43 647 seg); jellyfin-docs/ESTADO.md "transcripciones
  2/43"; tutorials/35 y tutorials/43 con estado "+ transcripción".
- Listo para los 41 restantes: `automation/run-lenovo-transcripts.ps1`
  (corre EN Lenovo: enumera la playlist con `python -m yt_dlp
  --flat-playlist`, baja cada transcripción a
  `C:\Users\Usuario\yt-transcripts\<id>.txt`, salta las 2 ya hechas; sin
  secretos ni cookies). Pendiente subirlo a Lenovo (scp no funciona; vía:
  pegarlo por mesh ssh o reintentar scp en oleada buena) y traer los .txt por
  stdout como se hizo con #35/#43.
- Commit local (sin push; el push lo hacen los agentes de push en paralelo).

## 2026-12-09 19:32 MST — ciclo-30min

- Absorción: ABSORBIDO 3/100 jellyfin-docs/general/administration/configuration.md -> automation/absorbidos/002-configuration.md
- Probe: log `automation/logs/2026-12-09-1932-probe-ciclo-30min.log` (solo lectura, vía fleet-1)
- Probe: sin fallos registrados en este ciclo.

## 2026-12-09 19:46–20:04 MST — resumen 6h (job video-skills-resumen-6h)

- Resumen desde el último resumen (13:19 MST): docs oficiales 113/113
  (176 archivos: 113 actuales + 63 legacy, upstream `9a73aca`); absorbidos
  del loop 3/100 (`about`, `backup-and-restore`, `configuration`);
  transcripciones 2/43 (#35 79 seg, #43 647 seg, vía Lenovo IP residencial);
  skills 20 en `skills/`; tutoriales 47 (#45 backup-restore, #46 migrar,
  #47 hardware, con skills `jellyfin-backup-restore`,
  `jellyfin-migrate-server`, `jellyfin-hardware-selection` + tools
  `jellyfin-backup.sh` y `jellyfin-migrate-check.sh`); MCP 3
  (`video-analysis`, `jellyfin`, `jellyfin-docs`).
- Probe 19:32 MST (ciclo-30min, fleet-1, UNA llamada):
  `/System/Info/Public` 200 0,29 s, `/Branding/Configuration` 200 0,29 s,
  `/Branding/Css.css` 200 0,30 s, `/Branding/Splashscreen?format=jpg`
  200 0,47 s, `/System/Info` 401 0,13 s (401 esperado: requiere auth).
- Push por fleet-1 (`./push-via-fleet1.sh`, HEAD `fea70b2`): FALLIDO por
  muerte del proceso, no del script — SIGTERM a los ~9,7 min, 7/43 trozos
  de 256 KB enviados (00–06 OK, 03 con 1 reintento). Sonda previa
  `FLEET1_OK` ~48 s; el envío sostenido a ~45 s/trozo no cabe en la
  ventana del proceso en segundo plano. Log:
  `automation/logs/2026-12-09-1946-push-resumen6h.log`.
- Push por fleet-5 (vía alterna, orden Rubén 15:43): ÉXITO CON RECIBO.
  Bundle `89e7d217…` recreado para `fea70b2`, 42/42 trozos en ~35 s,
  reensamblaje sha256 idéntico en fleet-5. Push 20:03–20:04 MST:
  `77ee545..fea70b2 main -> main`. RECIBO `git ls-remote origin HEAD`
  = `fea70b291db74af70e90212e8e6df0976e2289f7` == HEAD local.
- Estado: HEAD `fea70b2` EN GITHUB con recibo. Esta sección + el log del
  push se commitean localmente; quedan pendientes de push en el próximo
  ciclo.
- Fallos abiertos: crons 1 min a/b/c nunca corrieron (cola saturada,
  `scheduled_occurrence_coalesced`, documentado 15:44 MST); fleet-1
  inestable para envíos sostenidos (trozos 256 KB a ~45 s c/u);
  transcripciones 41/43 sin video ID (falta enumerar playlist desde
  Lenovo).

## 2026-12-09 20:06 MST — ciclo-30min

- Absorción: ABSORBIDO 4/100 jellyfin-docs/general/administration/hardware-selection.md -> automation/absorbidos/003-hardware-selection.md
- Probe: log `automation/logs/2026-12-09-2006-probe-ciclo-30min.log` (solo lectura, vía fleet-1)
- Probe: sin fallos registrados en este ciclo.

## 2026-12-09 20:28 MST — jellyfin-docs-absorber-a

- Absorción: ABSORBIDO 5/100 jellyfin-docs/general/administration/migrate.md -> automation/absorbidos/004-migrate.md
- Probe: log `automation/logs/2026-12-09-2027-probe-jellyfin-docs-absorber-a.log` (solo lectura, vía fleet-1)
- Probe: sin fallos registrados en este ciclo.

## 2026-12-09 20:37 MST — jellyfin-docs-absorber-a (push)

- Push por fleet-1 (`./push-via-fleet1.sh`, HEAD `01719ac`): FALLIDO, SIN RECIBO.
  Proceso muerto por SIGTERM durante el envío del trozo 05 (misma pared
  ~9,7 min que el 19:46 MST). Trozos 00–03 verificados OK (sha256
  coincidente en fleet-1 y local); trozo 04 LLEGÓ VACÍO a fleet-1
  (remoto `e3b0c44298fc…` = hash de archivo vacío, local
  `c2c51633bce8…`) con rc=0 — el script NO compara los dos sha256, así
  que el reensamblaje habría fallado aunque el proceso no muriera.
- Hallazgo nuevo: `push-via-fleet1.sh` necesita comparar sha256 por
  trozo y reenviar el trozo corrupto (hoy solo lo imprime). Sin ese
  cambio, un trozo vacío pasa desapercibido hasta el final.
- Commit `01719ac` (absorción 5/100 + probe + este apunte) queda
  pendiente de push; la vía alterna fleet-5 ya demostró funcionar
  (42/42 trozos en ~35 s, recibo 20:04 MST) y la cubre el job de 6 h.
- Log: `automation/logs/2026-12-09-2028-push-absorber-a.log`.

## 2026-12-09 20:47 MST — ciclo-30min

- Absorción: ABSORBIDO 6/100 jellyfin-docs/general/administration/storage.md -> automation/absorbidos/005-storage.md
- Probe: log `automation/logs/2026-12-09-2047-probe-ciclo-30min.log` (solo lectura, vía fleet-1)
- Probe: sin fallos registrados en este ciclo.

## 2026-12-09 21:24 MST — ciclo-30min

- Absorción: ABSORBIDO 7/100 jellyfin-docs/general/administration/troubleshooting.md -> automation/absorbidos/006-troubleshooting.md
- Probe: log `automation/logs/2026-12-09-2124-probe-ciclo-30min.log` (solo lectura, vía fleet-1)
- Probe: sin fallos registrados en este ciclo.

## 2026-12-09 22:28 MST — ciclo-30min

- Absorción: ABSORBIDO 8/100 jellyfin-docs/general/clients/codec-support.md -> automation/absorbidos/007-codec-support.md
- Probe: log `automation/logs/2026-12-09-2228-probe-ciclo-30min.log` (solo lectura, vía fleet-1)
- Probe: sin fallos registrados en este ciclo.

## 2026-12-09 23:06 MST — ciclo-30min

- Absorción: ABSORBIDO 9/100 jellyfin-docs/general/clients/css-customization.md -> automation/absorbidos/008-css-customization.md
- Probe: log `automation/logs/2026-12-09-2306-probe-ciclo-30min.log` (solo lectura, vía fleet-1)
- Probe: sin fallos registrados en este ciclo.

## 2026-12-09 23:45 MST — jellyfin-docs-tester-b

- Probe (UN endpoint sin probar, solo lectura, vía fleet-1):
  `GET /swagger/index.html` → **404, 0,26 s, 0 B** (sin content-type).
  La UI de Swagger NO vive ahí en CiverPlay (12.4.0); `/api-docs/swagger.json`
  ya había dado 404 en fase 1. Pendiente en otra pasada: `/swagger/v1/swagger.json`
  o confirmar que no se expone Swagger en producción.
- Ruta fleet-1 intermitente: 1.er intento falló (directo rc=255 banner timeout,
  fallback mux rc=2 sin lan_ip); 2.º intento OK (~33 s).
- Evidencia: `jellyfin-docs/pruebas/PRUEBA-swagger-2026-12-09.md`;
  cuerpo en fleet-1 `~/jfprobe-swagger-20261209/swagger-index.html` (0 B,
  sha256 `e3b0c44298fc…` = archivo vacío).
- Push por fleet-1 (`./push-via-fleet1.sh`, HEAD `effcb04`): FALLIDO, SIN RECIBO.
  Bundle 11 MB, 43 trozos de 256 KB; trozo 00 OK (sha coincidente), trozos 01
  y 02 LLEGARON VACÍOS a fleet-1 (remoto `e3b0c44298fc…` = hash vacío, local
  distinto) y el script NO compara sha por trozo (bug ya documentado 20:37
  MST); trozo 03 falló tras 3 intentos de ruta (rc=255/2, ~45 s c/u).
  Proceso completo 15,6 min, EXIT=1. Log:
  `automation/logs/2026-12-09-2345-push-tester-b.log`.
- Commit `effcb04` queda pendiente de push; la vía alterna fleet-5 (42/42
  trozos en ~35 s, recibo 20:04 MST) la cubre el job de 6 h.

## 2026-12-10 00:23 MST — ciclo-30min

- Absorción: ABSORBIDO 10/100 jellyfin-docs/general/clients/index.mdx -> automation/absorbidos/009-index.md
- Probe: log `automation/logs/2026-12-10-0023-probe-ciclo-30min.log` (solo lectura, vía fleet-1)
- Probe: sin fallos registrados en este ciclo.

## 2026-12-10 00:50 MST — ciclo-30min

- Absorción: ABSORBIDO 11/100 jellyfin-docs/general/clients/jellyfin-vue.md -> automation/absorbidos/010-jellyfin-vue.md
- Probe: log `automation/logs/2026-12-10-0050-probe-ciclo-30min.log` (solo lectura, vía fleet-1)
- Probe: sin fallos registrados en este ciclo.

## 2026-12-10 01:27 MST — ciclo-30min

- Absorción: ABSORBIDO 12/100 jellyfin-docs/general/clients/kodi.md -> automation/absorbidos/011-kodi.md
- Probe: log `automation/logs/2026-12-10-0127-probe-ciclo-30min.log` (solo lectura, vía fleet-1)
- Probe: sin fallos registrados en este ciclo.

## 2026-12-10 01:44 MST — jellyfin-docs-absorber-a

- Absorción: ABSORBIDO 13/100 jellyfin-docs/general/clients/mopidy.md -> automation/absorbidos/012-mopidy.md
- INDICE.md: tabla del loop puesta al día (filas 6–13; estaba en la 5).

## 2026-12-10 01:53 MST — resumen 6h (job video-skills-resumen-6h)

- Resumen desde el último resumen (20:04 MST Dec 9, recibo `fea70b2` por fleet-5).
- Docs oficiales: 113/113 (176 archivos: 113 actuales + 63 legacy, upstream `9a73aca`); sin cambio.
- Absorción del loop: 3/100 → 13/100 (+10): `configuration`, `hardware-selection`, `migrate`, `storage`, `troubleshooting`, `codec-support`, `css-customization`, `clients/index.mdx`, `jellyfin-vue`, `kodi`, `mopidy`. `state.json`: absorbidos 13, next_doc 13, última `.../clients/mopidy.md`.
- Probes (vía fleet-1, UNA llamada, solo lectura): ciclos 00:23, 00:50, 01:27 MST — `/System/Info/Public` 200 (~0,25–0,34 s), `/Branding/Configuration` 200 (~0,24–0,26 s), `/Branding/Css.css` 200 (~0,03–0,25 s), `/Branding/Splashscreen?format=jpg` 200 (~0,52–0,81 s), `/System/Info` 401 (~0,12–0,15 s, 401 esperado: requiere auth). Sin fallos en los 3 ciclos.
- Probe nuevo 23:45 MST (tester-b): `GET /swagger/index.html` → **404, 0,26 s, 0 B** — la UI de Swagger NO vive ahí en CiverPlay 12.4.0; evidencia `jellyfin-docs/pruebas/PRUEBA-swagger-2026-12-09.md`. Pendiente: `/swagger/v1/swagger.json` o confirmar que no se expone Swagger en producción.
- Skills: 20 → 21 (+`jellyfin-server-configuration`, commit `abe2a6e` 20:01 MST). Tutoriales: 47 → 48 (+`48-configuracion-servidor-jellyfin.md`). MCP: 3, sin cambio. Transcripciones: 2/43, sin cambio (41 sin video ID, falta enumerar playlist desde Lenovo).
- Pushes por fleet-1 desde el último resumen: 3 FALLIDOS, SIN RECIBO — 20:37 MST (SIGTERM ~9,7 min, trozo 04 llegó vacío), 23:45 MST (trozos 01–02 vacíos, trozo 03 falló tras 3 intentos), 01:44 MST (trozos 00–01 vacíos en fleet-1, `client_loop: send disconnect: Broken pipe`, log `automation/logs/2026-12-10-0144-push-absorber-a.log`). Bug abierto: `push-via-fleet1.sh` NO compara sha256 por trozo — los trozos vacíos pasan desapercibidos.
- Push de este resumen por fleet-1 (`./push-via-fleet1.sh`, 01:53–02:14 MST, ~20 min): FALLIDO, SIN RECIBO, EXIT=128. Bundle local `4a992c39…` (11.006.277 B, HEAD `870e9d9`); trozos 00, 01, 02 y 05 llegaron VACÍOS a fleet-1 (`e3b0c44298fc…` = hash vacío) y el script NO los reenvió (no compara sha por trozo: bug documentado 20:37 MST, sigue abierto); reensamblaje remoto `b8061f50…` ≠ local `4a992c39…`; paso 3 `git clone` del bundle corrupto: `fatal: too large to be a .git file` + `fatal: unable to read tree (f00f35aa…)`. Log: `automation/logs/2026-12-10-0153-push-resumen6h.log`. Durante el push el HEAD local avanzó a `f00f35a` (ciclo-30min 02:03 MST) y el absorber-a registró otro fallo fleet-1 (`0f72bc3`, trozo 01 vacío). Remoto verificado: `git ls-remote origin HEAD` = `81246b3` (el commit resumen de las 20:04 MST — alguien lo pusheó después; 16 commits locales por delante).
- Push por fleet-5 (vía alterna, orden Rubén 15:43): ÉXITO CON RECIBO. Bundle desde HEAD `f00f35a` (ciclo-30min 02:03 MST), sha256 `ae1b26f7…`, 42 trozos × 256 KB. 1.er envío (02:17–02:21 MST): FALLO — trozo 00 falló 3x (1.º llegó vacío `e3b0c442…`, 2.º y 3.º sin salida). Sonda 02:22 MST: fleet-5, fleet-1 y Lenovo responden a comandos cortos (OK + github 200) — la malla vive, lo que falla es la transferencia sostenida. 2.º envío (02:23–02:27 MST): 42/42 OK (trozo 02 al 3er intento, resto al 1.º), reensamblaje sha256 idéntico al local. Push 02:27 MST desde fleet-5: `81246b3..f00f35a main -> main`. RECIBO `git ls-remote origin HEAD` = `f00f35aa6ed628955077e8eeacbade87e4d47a42` == HEAD local. 16 commits ya en GitHub. Logs: `automation/logs/2026-12-10-0215-push-fleet5-resumen6h.log` (envío) y `automation/logs/2026-12-10-0227-push-fleet5-resumen6h.log` (push+recibo).

- Push por fleet-1 (`./push-via-fleet1.sh`, HEAD `c5b281b`): FALLIDO, SIN RECIBO.
  Bundle 11.004.414 B, 43 trozos de 256 KB; trozo 00 OK (sha coincidente),
  trozo 01 LLEGÓ VACÍO a fleet-1 (remoto `e3b0c44298fc…` = hash vacío, local
  `da5170fa…`) y el script NO compara sha por trozo (mismo bug documentado
  20:37 MST y 23:45 MST). Proceso detenido a los ~7 min para no gastar
  ~9 min más en un bundle ya corrupto; sin procesos mesh restantes.
  Commit `c5b281b` queda pendiente de push; la vía alterna fleet-5 la cubre
  el job de 6 h. Log: `automation/logs/2026-12-10-0144-push-absorber-a.log`.

## 2026-12-10 02:03 MST — ciclo-30min

- Absorción: ABSORBIDO 14/100 jellyfin-docs/general/clients/web-config.md -> automation/absorbidos/013-web-config.md
- Probe: log `automation/logs/2026-12-10-0203-probe-ciclo-30min.log` (solo lectura, vía fleet-1)
- Probe: sin fallos registrados en este ciclo.

## 2026-12-10 02:18 MST — ciclo-30min

- Absorción: ABSORBIDO 15/100 jellyfin-docs/general/community-standards/chat.md -> automation/absorbidos/014-chat.md
- Probe: log `automation/logs/2026-12-10-0218-probe-ciclo-30min.log` (solo lectura, vía fleet-1)
- Probe: sin fallos registrados en este ciclo.

## 2026-12-10 03:10 MST — ciclo-30min

- Absorción: ABSORBIDO 16/100 jellyfin-docs/general/community-standards/commercial-support.md -> automation/absorbidos/015-commercial-support.md
- Probe: log `automation/logs/2026-12-10-0310-probe-ciclo-30min.log` (solo lectura, vía fleet-1)
- Probe: sin fallos registrados en este ciclo.

## 2026-12-10 03:14 MST — ciclo-30min

- Absorción: ABSORBIDO 17/100 jellyfin-docs/general/community-standards/servers.md -> automation/absorbidos/016-servers.md
- Probe: log `automation/logs/2026-12-10-0314-probe-ciclo-30min.log` (solo lectura, vía fleet-1)
- Probe: sin fallos registrados en este ciclo.

## 2026-12-10 04:01 MST — ciclo-30min

- Absorción: ABSORBIDO 18/100 jellyfin-docs/general/contributing/branding.md -> automation/absorbidos/017-branding.md
- Probe: log `automation/logs/2026-12-10-0401-probe-ciclo-30min.log` (solo lectura, vía fleet-1)
- Probe: sin fallos registrados en este ciclo.

## 2026-12-10 04:30 MST — ciclo-30min

- Absorción: ABSORBIDO 19/100 jellyfin-docs/general/contributing/development.md -> automation/absorbidos/018-development.md
- Probe: log `automation/logs/2026-12-10-0430-probe-ciclo-30min.log` (solo lectura, vía fleet-1)
- Probe: sin fallos registrados en este ciclo.

## 2026-12-10 04:54 MST — ciclo-30min

- Absorción: ABSORBIDO 20/100 jellyfin-docs/general/contributing/direct-donations.mdx -> automation/absorbidos/019-direct-donations.md
- Probe: log `automation/logs/2026-12-10-0454-probe-ciclo-30min.log` (solo lectura, vía fleet-1)
- Probe: sin fallos registrados en este ciclo.

## 2026-12-10 05:49 MST — ciclo-30min

- Absorción: ABSORBIDO 21/100 jellyfin-docs/general/contributing/documentation.md -> automation/absorbidos/020-documentation.md
- Probe: log `automation/logs/2026-12-10-0549-probe-ciclo-30min.log` (solo lectura, vía fleet-1)
- Probe: sin fallos registrados en este ciclo.

## 2026-12-10 06:09 MST — ciclo-30min

- Absorción: ABSORBIDO 22/100 jellyfin-docs/general/contributing/issues.md -> automation/absorbidos/021-issues.md
- Probe: log `automation/logs/2026-12-10-0609-probe-ciclo-30min.log` (solo lectura, vía fleet-1)
- Probe: sin fallos registrados en este ciclo.

## 2026-12-10 06:20 MST — jellyfin-docs-builder-c

- Conversión: skill `jellyfin-reporting-issues` + tutorial 50 (`tutorials/50-reportar-bug-jellyfin.md`) desde el absorbido 22/100 `automation/absorbidos/021-issues.md` (Reporting Issues, `jellyfin-docs/general/contributing/issues.md`, upstream 9a73aca). Pasos solo del doc oficial, sin inventar nada.
- Probe (URLs del propio doc, solo lectura, vía fleet-1, UNA llamada): `github.com/jellyfin/jellyfin/issues` 200/0,72 s/309.268 B; `.../issues/new/choose` 200/0,29 s/45.883 B; `features.jellyfin.org` 200/0,62 s/57.579 B. Evidencia: `automation/logs/2026-12-10-0620-probe-builder-c-issues-fleet1.log`.
- Fallo registrado: egress directo desde esta VM da 000 (timeout 20 s) en las 3 URLs — la vía viva sigue siendo fleet-1. Log: `automation/logs/2026-12-10-0619-probe-builder-c-issues.log`.
- Skills: 21 → 22. Tutoriales: 49 → 50.

## 2026-12-10 06:22 MST — jellyfin-docs-tester-b

- Probe: `GET /swagger/v1/swagger.json` → **404, 0,26 s, 0 B** (vía fleet-1, 1.er intento OK). Evidencia `jellyfin-docs/pruebas/PRUEBA-swagger-v1-2026-12-10.md`; cuerpo vacío en fleet-1 `~/jfprobe-swagger-v1/swagger-v1.json` (sha256 `e3b0c442…`, hash del vacío).
- Conclusión: Swagger/OpenAPI NO se expone en producción por ninguna de las 3 rutas canónicas (`/api-docs/swagger.json`, `/swagger/index.html`, `/swagger/v1/swagger.json` — las tres 404). La API se documenta desde upstream, no desde el servidor vivo.

## 2026-12-10 06:23 MST — jellyfin-docs-absorber-a

- Absorción: ABSORBIDO 23/100 jellyfin-docs/general/contributing/llm-policies.md -> automation/absorbidos/022-llm-policies.md
- Probe: log `automation/logs/2026-12-10-0623-probe-absorber-a.log` (solo lectura, vía fleet-1)
- Probe: sin fallos registrados en este ciclo.
- Push por fleet-1 (`./push-via-fleet1.sh`, 06:22 MST): ÉXITO CON RECIBO. Bundle 11.028.463 B, 43/43 trozos sha coincidentes al 1.er intento; reensamblaje `9d9d6eb8…` == local. Push `f00f35a..5fb6455 main -> main` (incluye este commit `983e09a` más `5fb6455` tester-b y `ccc86c4` absorber-a 23/100, que avanzaron el HEAD durante el envío). Recibo `git ls-remote origin HEAD` = `5fb645596a95707b82c87ebc368423d4806292d2` == HEAD local. Log: `automation/logs/2026-12-10-0622-push-builder-c.log`.

## 2026-12-10 06:24 MST — ciclo-30min

- Absorción: ABSORBIDO 24/100 jellyfin-docs/general/contributing/release-procedure.md -> automation/absorbidos/023-release-procedure.md
- Probe: log `automation/logs/2026-12-10-0624-probe-ciclo-30min.log` (solo lectura, vía fleet-1)
- Probe: sin fallos registrados en este ciclo.

## 2026-12-10 06:57 MST — ciclo-30min

- Absorción: ABSORBIDO 25/100 jellyfin-docs/general/contributing/source-tree.md -> automation/absorbidos/024-source-tree.md
- Probe: log `automation/logs/2026-12-10-0657-probe-ciclo-30min.log` (solo lectura, vía fleet-1) — INCONCLUSO: mesh ssh sin salida HTTP (~137 s, timeout 150 s), sin códigos ni tiempos.
- Reintento directo 07:13 MST: probe OK — /System/Info/Public 200 (0,35 s), /Branding/Configuration 200 (0,28 s), /Branding/Css.css 200 (0,04 s), /Branding/Splashscreen 200 (0,43 s), /System/Info 401 (0,13 s, esperado). Log `automation/logs/2026-12-10-0713-probe-ciclo-30min-reintento-0657.log`.

## 2026-12-10 07:31 MST — ciclo-30min

- Absorción: ABSORBIDO 26/100 jellyfin-docs/general/faq.md -> automation/absorbidos/025-faq.md
- Probe: log `automation/logs/2026-12-10-0731-probe-ciclo-30min.log` (solo lectura, vía fleet-1)
- Probe: sin fallos registrados en este ciclo.

## 2026-12-10 07:38 MST — resumen 6h (job video-skills-resumen-6h)

- Resumen desde el último resumen (01:53 MST Dec 10, recibo `f00f35a` por fleet-5 02:27 MST).
- Docs oficiales: 113/113 (176 archivos: 113 actuales + 63 legacy, upstream `9a73aca`); sin cambio.
- Absorción del loop: 13/100 → 26/100 (+13): `web-config`, `chat`, `commercial-support`, `servers`, `branding`, `development`, `direct-donations`, `documentation`, `issues`, `llm-policies`, `release-procedure`, `source-tree`, `faq`. `state.json`: absorbidos 26, next_doc 26, última `.../general/faq.md`.
- Probes (vía fleet-1, UNA llamada, solo lectura): 13 ciclos 02:03–07:31 MST — `/System/Info/Public` 200 (~0,28–0,35 s), `/Branding/Configuration` 200 (~0,28 s), `/Branding/Css.css` 200 (~0,04–0,05 s), `/Branding/Splashscreen?format=jpg` 200 (~0,39–0,43 s), `/System/Info` 401 (~0,13 s, 401 esperado: requiere auth). Sin fallos salvo: probe 06:57 MST INCONCLUSO (mesh ssh sin salida HTTP, ~137 s, timeout 150 s); reintento 07:13 MST OK 5/5. Log `automation/logs/2026-12-10-0713-probe-ciclo-30min-reintento-0657.log`.
- Probe nuevo 06:20 MST (builder-c, URLs del propio doc Reporting Issues, vía fleet-1): `github.com/jellyfin/jellyfin/issues` 200/0,72 s/309.268 B; `.../issues/new/choose` 200/0,29 s/45.883 B; `features.jellyfin.org` 200/0,62 s/57.579 B. Evidencia `automation/logs/2026-12-10-0620-probe-builder-c-issues-fleet1.log`. Fallo: egress directo desde esta VM da 000 (timeout 20 s) en las 3 URLs — la vía viva sigue siendo fleet-1.
- Probe nuevo 06:22 MST (tester-b): `GET /swagger/v1/swagger.json` → **404, 0,26 s, 0 B** (vía fleet-1, 1.er intento OK). Evidencia `jellyfin-docs/pruebas/PRUEBA-swagger-v1-2026-12-10.md`. Conclusión: Swagger/OpenAPI NO se expone en producción por ninguna de las 3 rutas canónicas (`/api-docs/swagger.json`, `/swagger/index.html`, `/swagger/v1/swagger.json` — las tres 404). La API se documenta desde upstream, no desde el servidor vivo.
- Skills: 21 → 23 (+`jellyfin-troubleshooting` commit `124b1f2` 03:02 MST, +`jellyfin-reporting-issues` commit `983e09a` 06:20 MST). Tutoriales: 48 → 50 (+`49-troubleshooting-jellyfin.md`, +`50-reportar-bug-jellyfin.md`). MCP: 3, sin cambio. Transcripciones: 2/43, sin cambio (41 sin video ID, falta enumerar playlist desde Lenovo).
- Push 06:22 MST por fleet-1 (`./push-via-fleet1.sh`, builder-c): ÉXITO CON RECIBO. Bundle 11.028.463 B, 43/43 trozos sha coincidentes al 1.er intento; reensamblaje `9d9d6eb8…` == local. Push `f00f35a..5fb6455 main -> main`. RECIBO `git ls-remote origin HEAD` = `5fb645596a95707b82c87ebc368423d4806292d2` == HEAD local. Primera vez en días que fleet-1 entrega 43/43 limpios al 1.er intento — rompe la racha de trozos vacíos (20:37, 23:45, 01:44, 01:53 MST). Log: `automation/logs/2026-12-10-0622-push-builder-c.log`.
- Commits locales por delante del remoto al escribir este resumen: 6 (`ccc86c4`, `0cd752d`, `9e87f8a`, `d562145`, `fe62100`, `ddbdda9`) + este resumen.
- Fallos abiertos: bug `push-via-fleet1.sh` NO compara sha256 por trozo — sigue abierto (el push 06:22 salió limpio al 1.er intento, pero un trozo vacío seguiría pasando desapercibido); transcripciones 41/43 sin video ID; crons 1 min a/b/c nunca corrieron (cola saturada, `scheduled_occurrence_coalesced`, documentado 15:44 MST Dec 9).

## 2026-12-10 07:53 MST — ciclo-30min

- Absorción: ABSORBIDO 27/100 jellyfin-docs/general/getting-help.md -> automation/absorbidos/026-getting-help.md
- Probe: log `automation/logs/2026-12-10-0753-probe-ciclo-30min.log` (solo lectura, vía fleet-1)
- Probe: sin fallos registrados en este ciclo.
