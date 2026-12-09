#!/usr/bin/env bash
# probar-jellyfin.sh — probes de SOLO LECTURA contra CiverPlay por fleet-1.
# Uso: ./probar-jellyfin.sh [etiqueta]
# Salida: log en automation/logs/<fecha-hora>-probe.log + resumen por stdout.
# Nunca escribe en Jellyfin vivo. Vía viva: mesh.py ssh fleet-1
# (egress directo da timeout; fleet-1: github 200/0,05 s, CiverPlay 200/0,17 s).
set -u
REPO_DIR="$(cd "$(dirname "$0")/.." && pwd)"
LOGDIR="$REPO_DIR/automation/logs"
mkdir -p "$LOGDIR"
TAG="${1:-ciclo}"
TS="$(TZ=America/Ciudad_Juarez date +%Y-%m-%d-%H%M)"
LOG="$LOGDIR/${TS}-probe-${TAG}.log"
MESH_REPO="${MESH_REPO:-$HOME/workspace/kaggle-models-monorepo}"
MESH="$MESH_REPO/ops/mesh/mesh.py"

log() { echo "[$(TZ=America/Ciudad_Juarez date +%H:%M:%S)] $*" | tee -a "$LOG"; }

probe() { # nombre, url (relativa a https://civerplay.inea.mx)
  local name="$1" path="$2"
  local out rc code ms
  out="$(timeout 60 python3 "$MESH" ssh fleet-1 \
    "curl -s -o /dev/null -w '%{http_code} %{time_total}' -m 10 'https://civerplay.inea.mx${path}'" 2>&1)"
  rc=$?
  code="$(echo "$out" | awk '{print $1}')"
  ms="$(echo "$out" | awk '{print $2}')"
  if [ "$rc" -eq 0 ] && [ -n "$code" ]; then
    log "PROBE $name $path -> HTTP $code ${ms}s"
  else
    log "PROBE $name $path -> FALLO rc=$rc out=$out (vía alternativa: reintentar por fleet-1; si persiste, anotar en PROGRESO.md, no rendirse)"
  fi
}

log "== probe CiverPlay (solo lectura, vía fleet-1) tag=$TAG =="
probe "system-public"      "/System/Info/Public"
probe "branding-config"    "/Branding/Configuration"
probe "branding-css"       "/Branding/Css.css"
probe "splashscreen"       "/Branding/Splashscreen?format=jpg"
probe "system-info-noauth" "/System/Info"
log "== fin probe, log: $LOG =="
echo "$LOG"
