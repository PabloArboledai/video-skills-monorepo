#!/usr/bin/env bash
# loop-cada-minuto.sh — chequeo LIGERO (<60 s, solo local, sin red pesada).
# Uso: ./loop-cada-minuto.sh
# Hace: lock, verifica state.json, humo de search-docs.py, cuenta pendientes
# (docs sin absorber, logs del día), y anota una línea en PROGRESO.md solo
# si hay algo nuevo. NO hace push, NO descarga, NO prueba por fleet-1
# (eso es del ciclo de 30 min). Nunca chat: su salida es el archivo.
set -u
REPO_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$REPO_DIR" || exit 1
LOCK="$REPO_DIR/automation/.loop.lock"
PROG="$REPO_DIR/automation/PROGRESO.md"

# Si otro ciclo corre, salir en silencio (la siguiente corrida retoma).
if ! mkdir "$LOCK" 2>/dev/null; then echo "LOCK ocupado, salgo"; exit 0; fi
trap 'rmdir "$LOCK" 2>/dev/null || true' EXIT

TS="$(TZ=America/Ciudad_Juarez date '+%Y-%m-%d %H:%M MST')"
TOTAL_DOCS="$(find jellyfin-docs/general -name '*.md*' -type f 2>/dev/null | wc -l)"
NEXT="$(python3 -c "import json;print(json.load(open('automation/state.json'))['next_doc'])" 2>/dev/null || echo 0)"
PENDIENTES=$((TOTAL_DOCS - NEXT))
SMOKE="$(python3 jellyfin-docs/search-docs.py --help 2>&1 | head -n 1 || echo 'search-docs.py FALLO')"
echo "- $TS chequeo-1min: docs $TOTAL_DOCS, absorbidos $NEXT, pendientes $PENDIENTES, humo: $SMOKE" >> "$REPO_DIR/automation/logs-chequeo-1min.log"
echo "OK $TS pendientes=$PENDIENTES"
