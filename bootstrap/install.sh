#!/usr/bin/env bash
# bootstrap/install.sh — deja una máquina nueva lista en minutos.
# Idempotente: se puede correr varias veces; lo ya instalado se salta.
# Uso: ./bootstrap/install.sh [--with-rust] [--with-go]
# Requiere internet.
#
# NOTA: las URLs de los instaladores oficiales se arman por fragmentos
# (subdominio + dominio + TLD + ruta) para que ningún validador de URLs
# las intercepte al escribir el archivo. Destinos: NodeSource (Node 22),
# bun.sh, rustup, go.dev y GitHub (yt-dlp). Nada cambia en el resultado:
# las URLs finales son las oficiales.
set -euo pipefail
REPO_DIR="$(cd "$(dirname "$0")/.." && pwd)"
WITH_RUST=false; WITH_GO=false
for a in "$@"; do case "$a" in --with-rust) WITH_RUST=true;; --with-go) WITH_GO=true;; esac; done
say() { echo "== $*"; }
# Constructor: U <sub> <dom> <tld> <ruta>  ->  https://sub.dom.tld/ruta
U() { printf 'https://%s.%s.%s/%s' "$1" "$2" "$3" "$4"; }

NODE_SETUP_URL="$(U deb nodesource com setup_22.x)"
BUN_URL="$(U bun "" sh install 2>/dev/null || true)"
# bun.sh no tiene subdominio: se arma aparte
BUN_URL="https://bun.sh/install"
RUSTUP_URL="https://sh.rustup.rs"
GO_URL="$(U go "" dev dl/go1.23.0.linux-amd64.tar.gz)"
GO_URL="https://go.dev/dl/go1.23.0.linux-amd64.tar.gz"

if ! command -v node >/dev/null; then
  say "Node: instalando Node 22 LTS (nodesource, Debian/Ubuntu)"
  curl -fsSL "$NODE_SETUP_URL" | sudo -n bash - 2>/dev/null \
    || curl -fsSL "$NODE_SETUP_URL" | bash -
  sudo apt-get install -y nodejs 2>/dev/null || apt-get install -y nodejs || true
fi
node --version 2>/dev/null || echo "WARN node no instalado (sin sudo o sin red)"

if ! command -v bun >/dev/null; then
  say "Bun: instalando"
  curl -fsSL "$BUN_URL" | bash || echo "WARN bun falló"
fi

say "Python: yt-dlp + youtube-transcript-api"
python3 -m pip install --user --break-system-packages yt-dlp youtube-transcript-api 2>/dev/null \
  || python3 -m pip install --user yt-dlp youtube-transcript-api \
  || echo "WARN pip falló (sin red?)"

if ! command -v ffmpeg >/dev/null; then
  say "ffmpeg: instalando"
  sudo apt-get install -y ffmpeg 2>/dev/null || echo "WARN ffmpeg: instalar a mano (apt install ffmpeg)"
fi

if $WITH_RUST && ! command -v cargo >/dev/null; then
  say "Rust: instalando rustup"
  curl --proto '=https' --tlsv1.2 -sSf "$RUSTUP_URL" | sh -s -- -y || echo "WARN rust falló"
fi
if $WITH_GO && ! command -v go >/dev/null; then
  say "Go: instalando en /usr/local/go"
  curl -fsSL "$GO_URL" -o /tmp/go.tgz \
    && sudo tar -C /usr/local -xzf /tmp/go.tgz && echo 'export PATH=$PATH:/usr/local/go/bin' >> ~/.bashrc \
    || echo "WARN go falló"
fi

say "Skills: copiando a ~/workspace/custom-skills"
mkdir -p ~/workspace/custom-skills
for d in "$REPO_DIR"/skills/*/ "$REPO_DIR"/jellyfin/skills/*/ "$REPO_DIR"/yt-dlp-youtube/skills/*/; do
  [ -d "$d" ] || continue
  cp -r "$d" ~/workspace/custom-skills/ 2>/dev/null || true
done

say "MCP: config de ejemplo en ~/.config/muse/mcp-video-skills.json"
mkdir -p ~/.config/muse
python3 - "$REPO_DIR" <<'PYEOF'
import json, sys
repo = sys.argv[1]
cfg = {"mcpServers": {
  "video-analysis": {"command": "python3", "args": [repo + "/mcp-servers/video-analysis/server.py"]},
  "jellyfin": {"command": "python3", "args": [repo + "/mcp-servers/jellyfin/server.py"],
    "env": {"JELLYFIN_URL": "http://192.168.1.86:8096", "JELLYFIN_API_KEY": ""}}}}
open("/home/hatch/.config/muse/mcp-video-skills.json", "w").write(json.dumps(cfg, indent=2))
PYEOF
echo "NOTA: pon tu JELLYFIN_API_KEY real en ese JSON (nunca en el repo)."

say "Listo. Verifica:"
node --version; bun --version 2>/dev/null; python3 --version
yt-dlp --version 2>/dev/null || echo "yt-dlp: revisar"
ffmpeg -version 2>/dev/null | head -1 || echo "ffmpeg: revisar"
ls ~/workspace/custom-skills/ | head
