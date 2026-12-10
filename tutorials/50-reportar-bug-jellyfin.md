# Tutorial 50 — Cómo reportar un bug en Jellyfin (desde docs oficiales, no video)

Fuente: `jellyfin-docs/general/contributing/issues.md` (upstream 9a73aca). Estado: pasos reconstruidos de la doc oficial, sin inventar nada. Verificación en vivo 2026-12-10 06:20 MST (vía fleet-1): `github.com/jellyfin/jellyfin/issues` 200, `.../issues/new/choose` 200, `features.jellyfin.org` 200. Log: `automation/logs/2026-12-10-0620-probe-builder-c-issues-fleet1.log`.

## Objetivo
Que tu reporte llegue al lugar correcto, con la información que el equipo necesita para reproducirlo y arreglarlo — y no se cierre como duplicado o como discusión fuera de lugar.

## El orden que no falla
1. **¿Es un bug?** Si es duda, ayuda o troubleshooting inicial, no abras un issue: ve a los canales de ayuda (`/docs/general/getting-help`). Los issues son solo para reportes de bugs de software.
2. **¿Es una función nueva?** Tampoco va a GitHub: va a https://features.jellyfin.org (Fider, para seguimiento y votación).
3. **Busca antes de abrir**: revisa https://github.com/jellyfin/jellyfin/issues. Si ya existe, vota con :+1: y comenta tu caso en vez de duplicarlo. Si está cerrado, lee el workaround; si no te sirve, comenta y se reabrirá.
4. **Reproduce el bug primero** y prepara el caso de prueba más pequeño posible que lo demuestre.
5. **Abre el issue** en https://github.com/jellyfin/jellyfin/issues/new/choose, con el título empezando por `[bug]`.
6. **Incluye en el reporte**: cómo instalaste (actualización o desde cero), plataforma y SO, qué hacías cuando apareció, logs relevantes y configuraciones no estándar.
7. **Etiquetas**: no las puedes poner tú (permisos de GitHub); las asigna el equipo en el triage. Si sabes cuáles aplican, menciónalas tras `[bug]`: `backend` / `build`, `regression` / `bug`, `good first issue` / `help wanted` / `roadmap` / `investigation`.

## Verificación
Tu reporte está bien hecho si: no es duplicado (buscaste antes), es reproducible (incluiste el caso mínimo), lleva `[bug]` en el título y trae instalación, plataforma, pasos, logs y configs no estándar. Sin esa información, el equipo no puede investigar.
