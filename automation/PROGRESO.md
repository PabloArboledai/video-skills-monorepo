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
