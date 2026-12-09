# INTEGRACIONES — repos existentes y qué se reutiliza

Inventario 2026-12-09 (repos en `~/workspace/` y GitHub de Rubén).
Decisión por repo: **referencia con enlace** (no submódulos, no vendored):
el egress directo desde terminal tiene timeout en esta VM y los submódulos no se pueden
verificar/clonar ahora; además no se rompe nada existente. Cuando haya red,
se puede pasar a submódulo lo que aquí se marca como tal.

## Relevantes (Jellyfin / video / mesh)

| Repo | Qué aporta | Decisión |
|---|---|---|
| `civerplay-drive-bridge` (`~/workspace/civerplay-drive-bridge`, commit e4bc9a6) | Reemplazo de WinFsp: `rclone serve http` + `.strm` en Jellyfin, sin driver de kernel; Rust + Bun; probado en vivo | Referencia: `jellyfin/docs/` lo cita; la skill `jellyfin-cleanup-unplayable` asume montes sanos gracias a este puente. Submódulo candidato cuando haya red |
| `xbox360-laboratorio` (`~/workspace/xbox360-laboratorio`) | Laboratorio Xbox 360 (red, DLNA) | Referencia: skill `jellyfin-dlna-xbox` |
| `kaggle-models-monorepo` (GitHub PabloArboledai) | Monorepo principal: mesh, bóveda, `ops/mesh/`, `docs/MESH_ACCESS.md`, `docs/SERVER_MAP.md` | Referencia: rutas de mesh y bóveda; nada copiado, nada duplicado |
| `your_files/civerplay-jellyfin-kit/` | Kit de skin CiverPlay (custom.css + README Branding/favicon/login/app), logo leoncito claqueta neón morada/azul v3 aprobada 2026-12-09 | Referencia: skill `jellyfin-css-themes` lo cita; no se copia (vive en your_files) |
| `engram-mesh-infrastructure`, `mesh-shared-vault`, `sync-mesh-platform` | Infra de mesh y bóveda compartida | Referencia general; sin código reutilizado aquí |

## No relevantes para este monorepo (se listan para no re-inventarlos)

| Repo | Por qué no entra |
|---|---|
| `omniroute-live`, `omniroute-bun`, `omniroute-v3854` | Enrutador de modelos; otro frente |
| `aws-fleet-migration-kit`, `aws-migration-kit` | Migración AWS; otro frente |
| `openclaw-official`, `openclaw-research` | OpenClaw/Telegram; otro frente |
| `kaggle-model-api`, `grok3-api-py`, `grok3_api` | APIs de modelos; otro frente |
| `mapa-vivo`, `agent-hub`, `conversation-capsule-vault` | Mapas/agentes; otro frente |

## Reglas
- No se toca CiverCode en ningún servidor.
- No se para nada que corre.
- Todo lo que se reutiliza se cita con ruta y commit; nada se copia sin atribución.
- Los secretos (API keys, contraseñas) no se mueven entre repos: se leen de
  la bóveda en runtime.
