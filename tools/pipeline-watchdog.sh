#!/bin/bash
# Watchdog pipeline de fuentes + monitor salud (HP One, cron cada 15 min).
# Solo lectura sobre indexers manuales: no borra/desactiva/configura/repara
# indexers ni dispara busquedas/descargas de copyright. Repara solo el
# tramo de fuentes: descarga PD -> importacion -> puente -> escaneo.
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
  python3 "$BASE/pipeline-fuentes.py" > "$BASE/pipeline-ultimo.json" \
    && echo "pipeline de fuentes OK" || echo "pipeline de fuentes FALLO"
  python3 "$HOME/civerplay-puente/puente-hp-lenovo.py" \
    && echo "puente OK" || echo "puente FALLO"
} >> "$LOG" 2>&1
