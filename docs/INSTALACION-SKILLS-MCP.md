# Instalación de skills y MCP — 2026-12-09 15:12 MST

Agente de difusión: ca0c3b91. Orden Rubén 15:09–15:11 MST.

## Skills instaladas en ~/workspace/custom-skills/ — 21/21, 0 colisiones

Origen canónico: `~/workspace/video-skills-monorepo`
(`skills/` 12, `jellyfin/skills/` 3, `yt-dlp-youtube/skills/` 2… total 21
con las 4 nuevas de Jellyfin docs/API/plugins/rebranding).
Ninguna colisionaba con las 23 ya existentes (civerplay-jellyfin,
civerplay-auto, mesh-access, kaggle-lab, etc.). Total tras instalar: 44.

Lista instalada (carpeta = nombre de skill):

- jellyfin-api-reference, jellyfin-css-themes, jellyfin-docker-compose,
  jellyfin-docs-search, jellyfin-install-ubuntu-server,
  jellyfin-intros-netflix, jellyfin-libraries-organize,
  jellyfin-plugins-install, jellyfin-plugins, jellyfin-rebranding-total,
  jellyfin-remote-tailscale, jellyfin-scheduled-tasks, jellyfin-users-manage
- linux-storage-fstab-mount, nextcloud-install, ubuntu-server-ssh-static-ip
- jellyfin-cleanup-unplayable, jellyfin-dlna-xbox, jellyfin-music-optimize
- youtube-transcript-extract, yt-dlp-download-youtube

Cada carpeta trae su `SKILL.md` íntegro del repo (origen citado arriba).
Para actualizar: volver a copiar desde el repo (el repo manda) y
re-verificar con `ls ~/workspace/custom-skills/ | grep jellyfin`.

## MCP — plantilla + instalación local

- Plantilla en el repo: `mcp-servers/mcp-video-skills.json`
  (3 servidores, placeholders `<REPO>` y `<JELLYFIN_API_KEY>`, nunca valores).
- Instalada en local: `~/.config/muse/mcp-video-skills.json`
  (ruta del repo expandida, key como placeholder — cada agente pone
  la suya desde bóveda).
- Verificación 15:12 MST: `tools/list` por JSON-RPC OK en los 3
  (jellyfin-docs: buscar-doc, leer-seccion, listar-endpoints;
  jellyfin: server_status, list_libraries, search;
  video-analysis: get_video_metadata, get_transcript).

## Bootstrap — estado

- `bootstrap/install.sh`: sintaxis OK (`bash -n`). Ejecución completa
  NO VERIFICADA en esta VM: necesita red (pip install yt-dlp, etc.) y
  el egress directo da timeout. yt-dlp NO instalado aquí.
  Vía alternativa: correrlo en fleet-1 o en máquina con internet.
- Stacks ya presentes y verificados: node v24.22.1, bun 1.4.4,
  python3 3.12.3, ffmpeg 8.1.2.
