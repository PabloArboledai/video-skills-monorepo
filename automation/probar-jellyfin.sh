#!/usr/bin/env bash
# probar-jellyfin.sh — probes de SOLO LECTURA contra CiverPlay por fleet-1.
# Uso: ./probar-jellyfin.sh [etiqueta]
# Salida: log en automation/logs/<fecha-hora>-probe.log + resumen por stdout.
# Nunca escribe en Jellyfin vivo. Vía viva: mesh.py ssh fleet-1
# (egress directo da timeout; fleet-1: github 200/0,05 s, CiverPlay 200/0,17 s).
#
# LECCIÓN 2026-12-09 (primera corrida): UN mesh.py ssh por probe tarda
# ~45-60 s cada uno (transporte mux frío), así que 5 probes separados
# tardaron ~5 min y el 5º llegó a timeout (rc=124). Por eso aquí va UNA
# sola llamada mesh con todos los curl dentro (~1 min total). Si esa única
# llamada falla, se anota y el siguiente ciclo reintenta: no rendirse.
set -u
REPO_DIR="$(cd "$(dirname "$0")/.." && pwd)"
LOGDIR="$REPO_DIR/automation/logs"
mkdir -p "$LOGDIR"
TAG="${1:-ciclo}"
TS="$(TZ=America/Ciudad_Juarez date +%Y-%m-%d-%H%M)"
LOG="$LOGDIR/${TS}-probe-${TAG}.log"
MESH_REPO="${MESH_REPO:-$HOME/workspace/kaggle-models-monorepo}"
MESH="$MESH_REPO/ops/mesh/mesh.py"

{
  echo "[$(TZ=America/Ciudad_Juarez date +%H:%M:%S)] == probe CiverPlay (solo lectura, vía fleet-1, UNA llamada) tag=$TAG =="
  timeout 150 python3 "$MESH" ssh fleet-1 \
    "for p in /System/Info/Public /Branding/Configuration /Branding/Css.css '/Branding/Splashscreen?format=jpg' /System/Info; do printf '%s ' \"\$p\"; curl -s -o /dev/null -w '%{http_code} %{time_total}s\n' -m 10 \"https://civerplay.inea.mx\$p\" || echo 'FALLO'; done"
  echo "[$(TZ=America/Ciudad_Juarez date +%H:%M:%S)] == fin probe, log: $LOG =="
} | tee "$LOG"
echo "$LOG"
