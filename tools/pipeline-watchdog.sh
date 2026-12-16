#!/bin/bash
# Watchdog pipeline legitimo + monitor salud (HP One, cron cada 15 min).
# Solo lectura sobre indexers manuales: no borra/desactiva/configura/repara
# indexers ni dispara busquedas/descargas de copyright. Repara solo el
# tramo legitimo: descarga PD -> importacion -> puente -> escaneo.
set -u
BASE="$HOME/civerplay-pipeline"
mkdir -p "$BASE"
LOG="$BASE/watchdog.log"
exec 9>"$BASE/watchdog.lock"
flock -n 9 || exit 0
{
  echo "== $(date -Is) watchdog pipeline"
  python3 "$BASE/monitor-salud-indexers.py" > "$BASE/salud-ultima.json" \
    && echo "monitor salud OK" || echo "monitor salud FALLO"
  python3 "$BASE/pipeline-legitimo.py" > "$BASE/pipeline-ultimo.json" \
    && echo "pipeline legitimo OK" || echo "pipeline legitimo FALLO"
  python3 "$HOME/civerplay-puente/puente-hp-lenovo.py" \
    && echo "puente OK" || echo "puente FALLO"
} >> "$LOG" 2>&1
