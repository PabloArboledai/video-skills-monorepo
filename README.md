# video-skills-monorepo

De cada video de YouTube salen **skills, tools y MCP** que cualquier agente
puede usar. Empieza con el curso de Jellyfin (42 videos) + 1 video de
Docker/Jellyfin, y la herramienta para analizar cualquier otro video.

## En 5 minutos

```bash
git clone https://github.com/PabloArboledai/video-skills-monorepo.git
cd video-skills-monorepo
cat docs/RESUMEN.md            # qué enseña todo esto
cat docs/INDICE.md             # los 43 videos y sus tutoriales
./bootstrap/install.sh         # stacks + skills + MCP (máquina nueva)
```

## Qué hay

| Carpeta | Qué es |
|---|---|
| `videos/` | Un folder por video: metadata, descripción, transcripción, fuentes |
| `tutorials/` | Un tutorial ejecutable por video (43) |
| `skills/` | 35 skills: Jellyfin, Ubuntu, Nextcloud, discos/fstab, Docker, nombres de medios, NFO, operación servidor… |
| `jellyfin/` | Integración con CiverPlay real (Lenovo 192.168.1.86:8096): skills, tools, docs |
| `yt-dlp-youtube/` | yt-dlp + transcripciones (lo dictado como "YETEP"/"YT de LP" = yt-dlp) |
| `tools/` | CLIs + generador de tutoriales |
| `mcp-servers/` | 4 MCP: video-analysis, jellyfin, jellyfin-docs, jellyfin-catalogo (Python stdlib) |
| `jellyfin-personalizacion/` | Catálogo 301 entradas (290 con repo), clones en Lenovo, presets |
| `automation/` | Absorción docs Jellyfin 100/100 + absorbidos con checklist |
| `tutorials/` | 58 tutoriales |
| `video-analysis-pipeline/` | `pipeline.sh <url>` reproduce todo el análisis |
| `sources/` | Fuentes y enlaces verificados por video |
| `docs/` | INDICE, RESUMEN, ARQUITECTURA, BOOTSTRAP, INTEGRACIONES |
| `bootstrap/` | `install.sh` idempotente para máquina nueva |

## Reglas

- **Evidencia antes que afirmación:** lo no verificado se marca NO VERIFICADO.
- **Reversible siempre.** Nada toca CiverCode.
- **Sin secretos en el repo:** keys por entorno o bóveda.
- Corrección de dictado: "YETEP" / "YTPL" / "YT de LP" = **yt-dlp** y
  ecosistema YouTube (ver `yt-dlp-youtube/README.md`).

## Estado

- Repo GitHub: pendiente de crear (egress directo desde terminal con timeout desde la VM de Muse
  el 2026-12-09; cuenta activa: PabloArboledai). Ver `docs/BOOTSTRAP.md`.
- Transcripciones: 0/43 (mismo bloqueo; `pipeline.sh` listo para correr
  en una máquina con internet y regenerar todo).
