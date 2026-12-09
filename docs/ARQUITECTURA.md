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
| `mcp-servers/` | MCP video-analysis + jellyfin | tools/ |
| `jellyfin/` | Integración con CiverPlay (Lenovo 192.168.1.86:8096) | skills/ + API Jellyfin |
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
- Repo GitHub: NO creado todavía (egress directo a api.github.com con timeout desde
  esta VM; cuenta activa: PabloArboledai). El repo local está listo para
  `gh repo create` + push en cuanto haya red. Ver docs/BOOTSTRAP.md.
  Hallazgo 2026-12-09 21:40 UTC: ni el fwdproxy local (127.0.0.1:18080)
  lo resuelve — el egress acepta el CONNECT con auth y agota el timeout
  (25 s) hacia api.github.com:443; bloqueo aguas arriba, no de credenciales.
