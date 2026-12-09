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

## 2026-12-09 15:16 MST — primera-corrida

- Absorción: ABSORBIDO 1/100 jellyfin-docs/general/about.md -> automation/absorbidos/000-about.md
- Probe: log `automation/logs/2026-12-09-1516-probe-primera-corrida.log` (solo lectura, vía fleet-1)
- Fallos en probe: ver log; vía alternativa: reintentar por fleet-1 en el siguiente ciclo, no rendirse.
