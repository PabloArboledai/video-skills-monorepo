# BOOTSTRAP — instalarlo todo en una máquina nueva en minutos

## 1. Clonar (cuando el repo esté en GitHub)

```bash
git clone https://github.com/PabloArboledai/video-skills-monorepo.git
cd video-skills-monorepo
```

> Estado 2026-12-09: el repo aún NO está en GitHub (egress directo desde terminal con timeout desde
> la VM de Muse; `gh api user` da timeout). El contenido vive en
> `~/workspace/video-skills-monorepo` (esta VM) listo para crear y pushear:
> ```bash
> gh repo create PabloArboledai/video-skills-monorepo --public --source=. --remote=origin
> git push -u origin main   # verificar con: git ls-remote origin
> ```
> Si el repo ya existe, clona en vez de crear. Nunca `--force`.

## 2. Instalar stacks (idempotente)

```bash
./bootstrap/install.sh            # Node 22, Bun, Python 3, yt-dlp, ffmpeg
./bootstrap/install.sh --with-rust --with-go   # + Rust y Go
```

Qué hace: instala lo que falta, copia las skills a
`~/workspace/custom-skills` y deja la config MCP en
`~/.config/muse/mcp-video-skills.json` (falta poner la `JELLYFIN_API_KEY`).

## 3. Configurar Jellyfin (CiverPlay)

```bash
export JELLYFIN_URL=http://192.168.1.86:8096
export JELLYFIN_API_KEY='<key de admin>'   # desde la bóveda, nunca en el repo
./jellyfin/tools/jellyfin-status.sh
```

## 4. Analizar un video o playlist nuevo

```bash
./video-analysis-pipeline/pipeline.sh <URL> ./out-nuevo
# Requiere internet: en la VM de Muse el egress directo desde terminal tiene timeout;
# corre el pipeline en Lenovo/ASUS/HP One/fleet y commitea el resultado.
```

## 5. Verificar que todo quedó

```bash
ls skills/ jellyfin/skills/ yt-dlp-youtube/skills/     # skills instaladas
python3 -m py_compile mcp-servers/*/server.py video-analysis-pipeline/*.py
bash -n bootstrap/install.sh video-analysis-pipeline/pipeline.sh
```

## Si algo falla
- Sin egress directo desde terminal: nada de lo anterior descarga nada; el repo ya trae los
  tutoriales y skills, solo el pipeline y el `install.sh` necesitan red.
- Sin sudo: Node/Bun/Python se pueden instalar por usuario (nvm, bun
  oficial, pip --user); el script lo intenta y avisa con WARN.
- Nada se instala en /etc a mano ni en /tmp persistente.
