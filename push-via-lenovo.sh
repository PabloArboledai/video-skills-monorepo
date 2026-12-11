#!/bin/bash
# push-via-lenovo.sh — push a GitHub usando Lenovo como puente (CERO AWS).
#
# Lenovo tiene internet, git y gh logueado como PabloArboledai
# (verificado 2026-12-11). En destino se clona/pull desde GitHub y solo
# viaja un bundle con los commits nuevos (binario por stdin de mesh ssh,
# sha256 verificado en la prueba de 64 KB del 2026-12-11).
#
# Uso: bash push-via-lenovo.sh
# La base del bundle se detecta sola: HEAD del clon de Lenovo tras pull.
set -euo pipefail
cd "$(dirname "$0")"
MESH="python3 $HOME/workspace/kaggle-models-monorepo/ops/mesh/mesh.py"
BRIDGE=".push-bridge-lenovo"
mkdir -p "$BRIDGE"
HEAD_LOCAL=$(git rev-parse HEAD)
echo "== HEAD local: $HEAD_LOCAL =="

echo "== 1. clon/pull en Lenovo desde GitHub =="
$MESH ssh lenovo "if exist C:\Users\Usuario\video-skills-monorepo (cd /d C:\Users\Usuario\video-skills-monorepo && git pull --ff-only) else (cd /d C:\Users\Usuario && gh repo clone PabloArboledai/video-skills-monorepo)" 2>&1 | tail -n 4
BASE=$($MESH ssh lenovo "cd /d C:\Users\Usuario\video-skills-monorepo && git rev-parse HEAD" 2>&1 | tail -n 1 | tr -d '\r')
echo "== base en GitHub (HEAD Lenovo tras pull): $BASE =="
if [ "$BASE" = "$HEAD_LOCAL" ]; then
  echo "Nada que pushear: GitHub ya está en HEAD local."
  exit 0
fi

echo "== 2. bundle $BASE..HEAD =="
if git cat-file -e "$BASE" 2>/dev/null; then
  git bundle create "$BRIDGE/update.bundle" "$BASE..HEAD"
else
  # La base de GitHub no existe en local (commit hecho en Lenovo):
  # bundle desde el ancestro local conocido; en Lenovo se hace merge.
  echo "base no local, bundle ${BASE_LOCAL:-HEAD~1}..HEAD"
  git bundle create "$BRIDGE/update.bundle" "${BASE_LOCAL:-HEAD~1}..HEAD"
fi
sha256sum "$BRIDGE/update.bundle"
ls -l "$BRIDGE/update.bundle"

echo "== 3. transferencia a Lenovo (stdin binario) =="
$MESH ssh lenovo "python -c \"import sys;open(r'C:\Users\Usuario\update.bundle','wb').write(sys.stdin.buffer.read())\"" < "$BRIDGE/update.bundle" 2>&1 | tail -n 1
$MESH ssh lenovo "python -c \"import hashlib;print(hashlib.sha256(open(r'C:\Users\Usuario\update.bundle','rb').read()).hexdigest())\"" 2>&1 | tail -n 1

echo "== 4. fetch + push desde Lenovo =="
$MESH ssh lenovo "cd /d C:\Users\Usuario\video-skills-monorepo && git fetch C:\Users\Usuario\update.bundle HEAD && git merge --no-edit FETCH_HEAD && git push origin main" 2>&1 | tail -n 6

echo "== RECIBO =="
RECIBO=$($MESH ssh lenovo "cd /d C:\Users\Usuario\video-skills-monorepo && git ls-remote origin HEAD" 2>&1 | tail -n 1)
echo "$RECIBO"
echo "== HEAD local: $HEAD_LOCAL =="
if echo "$RECIBO" | grep -q "$HEAD_LOCAL"; then
  echo "RECIBO OK: GitHub HEAD == HEAD local"
elif $MESH ssh lenovo "cd /d C:\Users\Usuario\video-skills-monorepo && git merge-base --is-ancestor $HEAD_LOCAL origin/main && echo CONTIENE" 2>&1 | grep -q CONTIENE; then
  echo "RECIBO OK: GitHub contiene HEAD local (merge en Lenovo)"
else
  echo "RECIBO NO COINCIDE"
  exit 1
fi
