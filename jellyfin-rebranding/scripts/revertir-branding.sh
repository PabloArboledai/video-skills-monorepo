#!/usr/bin/env bash
# CiverPlay — revertir branding de Jellyfin por API (vuelve a stock).
# Por defecto --dry-run (solo muestra). Requiere --apply para escribir.
# Qué revierte cada flag (cada uno independiente):
#   --css        Borra el CustomCss (preserva disclaimer y SplashscreenEnabled).
#   --disclaimer Borra el LoginDisclaimer.
#   --splash     Borra el splash subido (DELETE /Branding/Splashscreen).
#   --all        Las tres cosas.
# Uso:
#   bash revertir-branding.sh --help
#   bash revertir-branding.sh --dry-run --all
#   JF_API_KEY="<key>" bash revertir-branding.sh --apply --css
# Env: JF_API_KEY o JF_TOKEN (ver aplicar-branding.sh).
set -euo pipefail

BASE_URL="${JF_BASE_URL:-https://civerplay.inea.mx}"
DO_CSS=0; DO_DISCLAIMER=0; DO_SPLASH=0
APPLY=0; DRY_RUN=1

usage() {
  sed -n '2,10p' "$0"
  cat <<'EOF'
Flags:
  --base-url URL  Base de Jellyfin (def: $JF_BASE_URL o https://civerplay.inea.mx)
  --css           Borrar CustomCss
  --disclaimer    Borrar LoginDisclaimer
  --splash        Borrar splash subido
  --all           Las tres cosas
  --apply         Revierte de verdad. Sin este flag: --dry-run (solo muestra).
  --dry-run       Solo muestra los comandos (defecto).
  --help          Esta ayuda.
Env: JF_API_KEY (API key admin) o JF_TOKEN (token de sesión de admin).
EOF
}

while [ $# -gt 0 ]; do
  case "$1" in
    --base-url) BASE_URL="$2"; shift 2;;
    --css) DO_CSS=1; shift;;
    --disclaimer) DO_DISCLAIMER=1; shift;;
    --splash) DO_SPLASH=1; shift;;
    --all) DO_CSS=1; DO_DISCLAIMER=1; DO_SPLASH=1; shift;;
    --apply) APPLY=1; DRY_RUN=0; shift;;
    --dry-run) DRY_RUN=1; APPLY=0; shift;;
    --help|-h) usage; exit 0;;
    *) echo "Flag desconocido: $1" >&2; usage >&2; exit 2;;
  esac
done

[ "$DO_CSS" = 1 ] || [ "$DO_DISCLAIMER" = 1 ] || [ "$DO_SPLASH" = 1 ] \
  || { echo "Nada que revertir: pasa --css, --disclaimer, --splash o --all." >&2; exit 2; }

AUTH_ARGS=()
if [ "$APPLY" = 1 ]; then
  if [ -n "${JF_API_KEY:-}" ]; then
    AUTH_ARGS=(-H "Authorization: MediaBrowser Token=\"$JF_API_KEY\"" -H "X-Emby-Token: $JF_API_KEY")
  elif [ -n "${JF_TOKEN:-}" ]; then
    AUTH_ARGS=(-H "Authorization: MediaBrowser Client=\"CiverPlay-Scripts\", Device=\"vm\", DeviceId=\"civerplay-docs\", Version=\"1.0\", Token=\"$JF_TOKEN\"")
  else
    echo "Falta auth: exporta JF_API_KEY o JF_TOKEN (sin imprimirlos)." >&2; exit 2
  fi
fi

run() {
  local desc="$1"; shift
  if [ "$DRY_RUN" = 1 ]; then
    echo "[dry-run] $desc:"
    echo "  curl -s $*"
  else
    echo "== $desc"
    curl -s "$@"
    echo
  fi
}

# CSS y/o disclaimer: leer la config actual y reenviarla con los campos
# a borrar en "" (el POST reemplaza la sección de branding; así no se
# pisa lo que no se quiere revertir ni se pierde SplashscreenLocation).
if [ "$DO_CSS" = 1 ] || [ "$DO_DISCLAIMER" = 1 ]; then
  echo "== Leyendo branding actual: $BASE_URL/Branding/Configuration"
  CURRENT="$(curl -s -m 15 "$BASE_URL/Branding/Configuration" 2>/dev/null || echo '{}')"
  [ -n "$CURRENT" ] || CURRENT='{}'
  echo "   Actual: $CURRENT"
  BODY="$(CURRENT="$CURRENT" DO_CSS="$DO_CSS" DO_DISCLAIMER="$DO_DISCLAIMER" python3 -c '
import json, os
try:
    cur = json.loads(os.environ["CURRENT"] or "{}")
except Exception:
    cur = {}
body = {
  "CustomCss": "" if os.environ["DO_CSS"] == "1" else cur.get("CustomCss", ""),
  "LoginDisclaimer": "" if os.environ["DO_DISCLAIMER"] == "1" else cur.get("LoginDisclaimer", ""),
  "SplashscreenEnabled": cur.get("SplashscreenEnabled", True),
}
print(json.dumps(body))')"
  run "POST /System/Configuration/Branding (revertir CSS/disclaimer)" \
    -X POST "$BASE_URL/System/Configuration/Branding" \
    "${AUTH_ARGS[@]}" -H "Content-Type: application/json" --data "$BODY"
fi

if [ "$DO_SPLASH" = 1 ]; then
  run "DELETE /Branding/Splashscreen" \
    -X DELETE "$BASE_URL/Branding/Splashscreen" "${AUTH_ARGS[@]}"
fi

echo "== Verificar después: bash verificar-branding.sh --base-url $BASE_URL"
[ "$DRY_RUN" = 1 ] && echo "(dry-run: no se escribió nada en producción.)"
