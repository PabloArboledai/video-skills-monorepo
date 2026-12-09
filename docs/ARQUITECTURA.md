# Arquitectura — video-skills-monorepo

## Idea en una línea
Cada video de YouTube se convierte en: **metadata + transcripción +
tutorial + skill + tool + (si aplica) MCP**. Todo versionado, todo
reutilizable en cualquier máquina nueva en minutos.

## Flujo de datos

```
URL de video / playlist
        │
        ▼
video-analysis-pipeline/pipeline.sh
  ├─ yt-dlp --flat-playlist            → playlist.tsv
  ├─ yt-dlp --write-info-json/subs     → videos/<slug>/metadata.json, descripción, .vtt
  └─ transcript_fetch.py               → videos/<slug>/transcript.txt
        │
        ▼
videos/<slug>/            metadata + descripción + transcripción + capítulos
tutorials/<slug>.md       tutorial ejecutable para agentes
skills/<tema>/SKILL.md    skill reutilizable (formato Muse)
tools/*.sh|*.py           CLI ejecutable de la skill
mcp-servers/<dominio>/    servidor MCP (Python stdlib, sin dependencias)
jellyfin/                 lo mismo, aplicado a CiverPlay real (Lenovo)
yt-dlp-youtube/           ecosistema yt-dlp / YouTube (transcripción dictada:
                          "YETEP"/"YT de LP" = yt-dlp, ver README de esa carpeta)
```

## Módulos

| Módulo | Contenido | Depende de |
|---|---|---|
| `videos/` | Un folder por video: metadata.json, descripción.txt, transcripción, capítulos | pipeline |
| `tutorials/` | Un TUTORIAL.md por video | videos/ |
| `skills/` | Una skill por técnica extraíble | tutorials/ |
| `tools/` | CLIs por skill | skills/ |
| `mcp-servers/` | MCP video-analysis + jellyfin + jellyfin-docs | tools/ |
| `jellyfin/` | Integración con CiverPlay (Lenovo 192.168.1.86:8096) | skills/ + API Jellyfin |
| `jellyfin-docs/` | Docs oficiales Jellyfin completas (176 archivos) + buscador local + API | fleet-1 (mesh.py) |
| `jellyfin-rebranding/` | Rebranding total CiverPlay: UI vs API vs CSS vs parcheo, kit v3, scripts reversibles | jellyfin-docs/api/ |
| `jellyfin-plugins-skins/` | 12 plugins + 7 temas, licencias y manifests verificados | — |
| `yt-dlp-youtube/` | yt-dlp, youtube-transcript-api, playlists | — |
| `video-analysis-pipeline/` | La herramienta de análisis reutilizable | yt-dlp |
| `sources/` | Fuentes y enlaces verificados por video | videos/ |
| `docs/` | INDICE, RESUMEN, ARQUITECTURA, BOOTSTRAP, INTEGRACIONES | todo |
| `bootstrap/` | install.sh idempotente para máquina nueva | — |

## Principios
- **Evidencia antes que afirmación:** cada tutorial cita su fuente real
  (transcripción completa / parcial / solo descripción). Lo no verificado se
  marca NO VERIFICADO, no se inventa.
- **Reversible siempre:** cada cambio trae su reversión; nada toca CiverCode.
- **Sin secretos en el repo:** API keys y contraseñas solo por entorno o bóveda.
- **Sin red no se finge:** si el egress directo desde terminal tiene timeout (como en la VM de Muse
  el 2026-12-09), el pipeline se corre en una máquina con internet y el
  resultado se commitea; nunca se inventa una transcripción.
- **Un agente = un trabajo:** skills y tools pequeñas, con `--help` y verificación.

## Estado actual (2026-12-09)
- Playlist del curso Jellyfin (Human Technology, 42 videos) + video suelto
  Docker/Jellyfin (Odisea Homelab #3): títulos y posiciones verificados en
  la página oficial de la playlist; canal confirmado (Human Technology).
- Transcripciones: NO disponibles desde esta VM (yt-dlp con egress directo desde terminal con timeout; la vía
  del navegador no expone video IDs ni subtítulos). Solo 1 descripción
  completa verificada (video #35, vía búsqueda web). El resto de tutoriales
  se reconstruyen a partir del título + documentación oficial y se marcan
  como NO VERIFICADO contra transcripción. Pendiente: correr `pipeline.sh`
  en una máquina con internet y regenerar.
- Repo GitHub: CREADO y pusheado por el puente fleet-1
  (https://github.com/PabloArboledai/video-skills-monorepo, cuenta
  PabloArboledai; primer recibo `257c185`, luego `ff16615` por
  `./push-via-fleet1.sh`). El egress directo desde terminal sigue con
  timeout; ver `docs/CONECTIVIDAD-NUNCA-RENDIRSE.md`.
  Hallazgo 2026-12-09 21:40 UTC: ni el fwdproxy local (127.0.0.1:18080)
  lo resuelve — el egress acepta el CONNECT con auth y agota el timeout
  (25 s) hacia api.github.com:443; bloqueo aguas arriba, no de credenciales.

## Módulo Jellyfin docs + rebranding (2026-12-09 15:12 MST)
- `jellyfin-docs/`: docs oficiales completas — `jellyfin/jellyfin.org`
  (HEAD `9a73aca`, 2026-12-07, 113 .md/.mdx) + `jellyfin/jellyfin-docs`
  archivado 2023-09 en `legacy/` (63 .md). 21/21 secciones pedidas,
  176 archivos organizados con cabecera, buscador `search-docs.py`
  (webhook: 9 resultados en ~427 ms, sin navegador ni red). Detalle y
  tabla de vías en `jellyfin-docs/ESTADO.md`.
- `jellyfin-docs/api/`: Branding, System, Library, Users, Plugins, Tasks
  con método, auth, curl y respuesta; huecos UI-vs-API; rutas de código
  fuente (`BrandingController.cs`, `ImageController.cs`, `index.html`).
- `jellyfin-rebranding/`: la UI oficial solo permite splash 16:9 mín.
  1920×1080 + aviso legal; NO hay endpoint ni campo de logo. Cómo
  reemplazarlo igual por API/CSS/parcheo/proxy en `tabla-vias.md`, kit
  CiverPlay v3 por sitio en `kit-civerplay.md`, reversión por capa en
  `reversible.md`, scripts `aplicar/revertir/verificar-branding.sh`
  (dry-run por defecto, nunca ejecutados contra producción).
- Estado vivo verificado 2026-12-09 ~15:04 MST: CiverPlay 12.4.0,
  `ServerName: CiverPlay`, branding `CustomCss: ""` (0 B — el rebrand
  NO está aplicado), splash servido (850.765 B), `/System/Info` sin
  auth = 401. El kit no trae splash 16:9 (splash.png es vertical);
  receta Pillow para derivarlo en `jellyfin-rebranding/`.
- `jellyfin-plugins-skins/`: 12 plugins (8 oficiales + 4 comunidad) y
  7 temas + 2 extras, licencias leídas del LICENSE real, manifests
  verificados 200; los `skin.json` de guías 2026 dan 404 — la vía
  segura es CSS `@import`.
- Skills nuevas (21 total): `jellyfin-docs-search`,
  `jellyfin-api-reference`, `jellyfin-rebranding-total`,
  `jellyfin-plugins-install`. MCP nuevo `jellyfin-docs` (buscar-doc,
  leer-sección, listar-endpoints, 27 endpoints).
- **Corrección auth Jellyfin 12:** `X-Emby-Token` da 401; válido
  `Authorization: MediaBrowser Token="<key>"`. Corregido en MCP
  `jellyfin` + `jellyfin/tools/` + scripts de rebranding (se envían
  ambos headers; el nuevo manda, el legacy queda por compat 10.x).
