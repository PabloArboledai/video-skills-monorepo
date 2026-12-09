#!/usr/bin/env bash
# cycle.sh — UN ciclo completo: 1 absorción + 1 probe + PROGRESO.md + commit local.
# Uso: ./cycle.sh [etiqueta]
# Lo corre el cron de 30 min y el de 6 h. Termina siempre; el siguiente ciclo
# retoma desde automation/state.json. Push NO aquí (lo hace el cron de 6 h
# por ./push-via-fleet1.sh con recibo). Nunca chat: salida = PROGRESO.md.
set -u
REPO_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$REPO_DIR" || exit 1
TAG="${1:-ciclo-30min}"
LOCK="$REPO_DIR/automation/.cycle.lock"
if ! mkdir "$LOCK" 2>/dev/null; then echo "LOCK ciclo ocupado, salgo"; exit 0; fi
trap 'rmdir "$LOCK" 2>/dev/null || true' EXIT

TS="$(TZ=America/Ciudad_Juarez date '+%Y-%m-%d %H:%M MST')"
echo "== ciclo $TAG $TS =="

ABSORB="$(python3 automation/absorber-docs.py 2>&1 | head -n 3)"
echo "$ABSORB"
PROBE_LOG="$(bash automation/probar-jellyfin.sh "$TAG" 2>&1 | tail -n 1)"
echo "probe-log: $PROBE_LOG"

{
  echo ""
  echo "## $TS — $TAG"
  echo ""
  echo "- Absorción: $ABSORB"
  echo "- Probe: log \`automation/logs/$(basename "$PROBE_LOG")\` (solo lectura, vía fleet-1)"
  if grep -q "FALLO" "$PROBE_LOG" 2>/dev/null; then
    echo "- Fallos en probe: ver log; vía alternativa: reintentar por fleet-1 en el siguiente ciclo, no rendirse."
  else
    echo "- Probe: sin fallos registrados en este ciclo."
  fi
} >> automation/PROGRESO.md

git add automation/ 2>/dev/null
git commit -qm "automation: ciclo $TAG $TS" 2>/dev/null || echo "nada nuevo que commitear"
echo "== fin ciclo $TAG =="
