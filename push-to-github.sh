#!/usr/bin/env bash
# push-to-github.sh — crea el repo en GitHub (si no existe) y pushea.
# Uso: ./push-to-github.sh
# Requiere: gh autenticado + egress directo (en la VM de Muse el egress a
# api.github.com daba timeout el 2026-12-09; corre en una máquina con red
# o cuando el egress vuelva). Nunca --force, nunca secretos (escaneo previo).
set -euo pipefail
cd "$(dirname "$0")"
REPO="PabloArboledai/video-skills-monorepo"

echo "== escaneo de secretos =="
if grep -r -i -E "ghp_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,}" --include="*.md" --include="*.sh" --include="*.py" --include="*.json" .; then
  echo "BLOQUEADO: posible secreto en el repo"; exit 1
fi
echo "limpio"

if gh repo view "$REPO" >/dev/null 2>&1; then
  echo "el repo ya existe: $REPO"
else
  echo "creando $REPO ..."
  gh repo create "$REPO" --public --source=. --remote=origin --description "De cada video de YouTube salen skills, tools y MCP para agentes. Empieza con el curso de Jellyfin (42 videos) + Docker/Jellyfin."
fi
git push -u origin main
echo "== recibo =="
git ls-remote origin HEAD
git ls-remote origin | head -3
