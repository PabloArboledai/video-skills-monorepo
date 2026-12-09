#!/usr/bin/env bash
# push-via-fleet1.sh — pushea este monorepo a GitHub por el puente fleet-1.
# Uso: ./push-via-fleet1.sh
# Por qué existe: el egress directo desde terminal da timeout, pero
# `mesh.py ssh fleet-1` sí llega y desde fleet-1 el egress es total
# (github 200 en 0,05 s). El scp NO funciona (banner timeout); el bundle
# viaja por stdin del canal mesh. Ver docs/CONECTIVIDAD-NUNCA-RENDIRSE.md.
# Nunca --force, nunca secretos. Requiere: mesh.py + llave daniela-fleet.
set -euo pipefail
REPO_DIR="$(cd "$(dirname "$0")" && pwd)"
MESH_REPO="${MESH_REPO:-$HOME/workspace/kaggle-models-monorepo}"
BUNDLE="$HOME/workspace/.push-bridge/video-skills-monorepo.bundle"
REMOTE="https://github.com/PabloArboledai/video-skills-monorepo.git"
mkdir -p "$HOME/workspace/.push-bridge"

echo "== 1. bundle local =="
cd "$REPO_DIR"
git bundle create "$BUNDLE" HEAD
sha256sum "$BUNDLE"

echo "== 2. bundle a fleet-1 por stdin del canal mesh =="
cat "$BUNDLE" | timeout 120 python3 "$MESH_REPO/ops/mesh/mesh.py" ssh fleet-1 \
  'cat > /home/ec2-user/video-skills-monorepo.bundle; sha256sum /home/ec2-user/video-skills-monorepo.bundle'

echo "== 3. clone + push desde fleet-1 =="
HEAD="$(git rev-parse HEAD)"
timeout 180 python3 "$MESH_REPO/ops/mesh/mesh.py" ssh fleet-1 "
set -e
if [ -d /home/ec2-user/video-skills-monorepo ]; then
  cd /home/ec2-user/video-skills-monorepo
  git fetch -q /home/ec2-user/video-skills-monorepo.bundle HEAD 2>/dev/null || git fetch -q /home/ec2-user/video-skills-monorepo.bundle 'refs/heads/*:refs/remotes/bundle/*' || true
  git checkout -q -B main FETCH_HEAD 2>/dev/null || git checkout -q -B main $HEAD
else
  git clone -q /home/ec2-user/video-skills-monorepo.bundle /home/ec2-user/video-skills-monorepo
  cd /home/ec2-user/video-skills-monorepo
  git switch -q -c main $HEAD
fi
git remote set-url origin $REMOTE 2>/dev/null || git remote add origin $REMOTE
if gh repo view PabloArboledai/video-skills-monorepo >/dev/null 2>&1; then
  echo REPO-YA-EXISTE
else
  gh repo create PabloArboledai/video-skills-monorepo --public --source=. --remote=origin --description 'De cada video de YouTube salen skills, tools y MCP para agentes. Empieza con el curso de Jellyfin (42 videos) + Docker/Jellyfin.'
  git remote set-url origin $REMOTE
fi
git push origin main
echo '== RECIBO =='
git ls-remote origin HEAD
"
echo "== HEAD local: $HEAD =="
