---
name: jellyfin-reporting-issues
description: "Cuando hay que reportar un bug de Jellyfin en GitHub, pedir una función nueva, o saber qué etiqueta le toca a un issue. Todo sale de la doc oficial; nada inventado."
---

# jellyfin-reporting-issues

## Cuándo usarla
Cuando hay que reportar un bug de Jellyfin en GitHub, pedir una función nueva, o saber qué etiqueta le toca a un issue. Todo sale de la doc oficial; nada inventado.

## Fuente
`jellyfin-docs/general/contributing/issues.md` (upstream `jellyfin/jellyfin.org` @ `9a73aca`, 2026-12-07), absorbido como `automation/absorbidos/021-issues.md` (22/100, 2026-12-10 06:09 MST).

## Verificación en vivo (2026-12-10 06:20 MST, vía fleet-1, solo lectura)
- `https://github.com/jellyfin/jellyfin/issues` → **200, 0,72 s, 309.268 B**
- `https://github.com/jellyfin/jellyfin/issues/new/choose` → **200, 0,29 s, 45.883 B**
- `https://features.jellyfin.org` → **200, 0,62 s, 57.579 B**
- Egress directo desde esta VM: 000 (timeout 20 s, las 3 URLs) — vía fleet-1 es la que funciona, como ya documenta `automation/PROGRESO.md`.
- Evidencia: `automation/logs/2026-12-10-0620-probe-builder-c-issues-fleet1.log` (y el intento directo fallido en `automation/logs/2026-12-10-0619-probe-builder-c-issues.log`).

## Regla base: qué va a issues y qué no
- Los issues de GitHub son **solo para reportes de bugs de software**.
- Todo lo demás — incluida la resolución inicial de problemas — va a los canales de ayuda (`/docs/general/getting-help`).
- Las peticiones de funciones o mejoras **no** van a GitHub issues: van a la instancia Fider en https://features.jellyfin.org (seguimiento, votación y reporte ahí).

## Antes de abrir un issue: buscar y votar
1. Buscar en los issues existentes (https://github.com/jellyfin/jellyfin/issues) si el problema ya se reportó. Los duplicados ensucian el repositorio.
2. Si existe uno igual o muy parecido: usar la reacción :+1: para confirmar que también te afecta, y si quieres, comentar describiendo tu versión del problema o tu caso de uso.
3. Si el issue existente está cerrado: leerlo por si el workaround aceptado aplica a tu caso. Si no aplica, dejar un comentario y el issue se reabrirá.
4. Ojo con los tiempos: los PR van primero a `dev`, pero las releases se construyen desde `master`; el arreglo de un issue no estará disponible de inmediato en las fuentes oficiales, sino en la siguiente release.

## Abrir un issue
- Formulario: https://github.com/jellyfin/jellyfin/issues/new/choose
- Los bugs se etiquetan con `[bug]` al principio del título. El equipo Jellyfin lo quita después, al asignar etiquetas. Si sabes qué otras etiquetas aplican, añádelas después de `[bug]`.

## Qué debe llevar un reporte de bug
Incluir todo el detalle relevante que se pueda — es lo que permite investigar y clasificar:
- Cómo instalaste Jellyfin (actualización o instalación nueva).
- Plataforma y sistema operativo (Debian, Arch, Docker, etc.).
- Qué estabas haciendo cuando apareció el problema.
- Salida de logs relevante.
- Configuraciones no estándar que uses.
- El bug debe ser **reproducible**: determinar cómo replicarlo antes de reportarlo, e incluir el caso de prueba más pequeño posible que lo demuestre. Un bug de una sola vez no se ignora, pero si es difícil o imposible de reproducir, es muy difícil de arreglar.
- Si necesitas ayuda para resolver el problema o para abrir el issue, contacta a la comunidad (`/docs/general/getting-help`).

## Etiquetas de issues (las asigna el equipo, no el usuario)
Por permisos de GitHub, los usuarios no pueden asignar etiquetas; las añade un miembro del equipo durante el triage.
- **Categorías:** `backend` (código del backend del servidor), `build` (proceso de build).
- **Criticidad:** `regression` (regresión del último build, atención inmediata), `bug` (bug que afecta el uso normal).
- **Gestión:** `good first issue` (muy directo, buen punto de entrada), `help wanted` (sin experto claro, se busca ayuda externa), `roadmap` (meta-issue del roadmap futuro), `investigation` (investigación en el código).
- **Pull requests (solo PRs, uso administrativo):** `requires testing` (PR sin probar en entorno vivo; los PR grandes que afectan el backend deben probarse antes de mergear para evitar regresiones).
