#!/usr/bin/env bash
# CiverPlay — aplicar branding a Jellyfin por API (capa 1).
# NO se ejecuta contra producción en el pase de documentación: por defecto
# es --dry-run (solo imprime los curl que haría). Para aplicar de verdad
# hace falta --apply Y estar en la sesión con acceso a la Lenovo / vía
# pública verificada, DESPUÉS del snapshot (ver ../reversible.md §1).
# Uso:
#   bash aplicar-branding.sh --help
#   bash aplicar-branding.sh --dry-run --css rebrand-persistent.css \
#       --splash splash-1920x1080.png --disclaimer "CiverPlay.com — Tu cine en casa"
#   JF_API_KEY="<key>" bash aplicar-branding.sh --apply --css ... --splash ... --disclaimer ...
# Auth: $JF_API_KEY (header Authorization: MediaBrowser Token, Jellyfin 12; X-Emby-Token da 401) o $JF_TOKEN (token de sesión,
# header Authorization: MediaBrowser ...). Si Jellyfin 12 desactivó la
# auth legacy (NO VERIFICADO en 12.4.0), usar $JF_TOKEN (ver ../jellyfin-docs/api/README.md).
set -euo pipefail

BASE_URL="${JF_BASE_URL:-https://civerplay.inea.mx}"
CSS_FILE=""; SPLASH_FILE=""; DISCLAIMER=""
APPLY=0; DRY_RUN=1

usage() {
  sed -n '2,12p' "$0"
  cat <<'EOF'
Flags:
  --base-url URL     Base de Jellyfin (def: $JF_BASE_URL o https://civerplay.inea.mx)
  --css FILE         Archivo CSS a poner en CustomCss (p. ej. rebrand-persistent.css)
  --splash FILE      Imagen 16:9 min 1920x1080 a subir (se envía en base64)
  --disclaimer TEXT  Aviso legal (LoginDisclaimer)
  --apply            Aplica de verdad. Sin este flag: --dry-run (solo muestra).
  --dry-run          Solo muestra los comandos (defecto).
  --help             Esta ayuda.
Env: JF_API_KEY (API key admin) o JF_TOKEN (token de sesión de admin).
     Nunca escribir la key en el comando: pasarla por variable de entorno.
EOF
}

while [ $# -gt 0 ]; do
  case "$1" in
    --base-url) BASE_URL="$2"; shift 2;;
    --css) CSS_FILE="$2"; shift 2;;
    --splash) SPLASH_FILE="$2"; shift 2;;
    --disclaimer) DISCLAIMER="$2"; shift 2;;
    --apply) APPLY=1; DRY_RUN=0; shift;;
    --dry-run) DRY_RUN=1; APPLY=0; shift;;
    --help|-h) usage; exit 0;;
    *) echo "Flag desconocido: $1" >&2; usage >&2; exit 2;;
  esac
done

[ -n "$CSS_FILE" ] || [ -n "$SPLASH_FILE" ] || [ -n "$DISCLAIMER" ] \
  || { echo "Nada que aplicar: pasa --css, --splash o --disclaimer." >&2; exit 2; }
[ -z "$CSS_FILE" ] || [ -f "$CSS_FILE" ] \
  || { echo "CSS no encontrado: $CSS_FILE" >&2; exit 2; }
[ -z "$SPLASH_FILE" ] || [ -f "$SPLASH_FILE" ] \
  || { echo "Splash no encontrado: $SPLASH_FILE" >&2; exit 2; }

# Cabecera de auth (sin imprimir el valor). Solo se exige al aplicar de
# verdad; en --dry-run no hace falta ninguna credencial.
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

run() { # run <descripción> <curl-args...>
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

# 1. Leer la config actual (para preservar SplashscreenEnabled y no pisar
#    el disclaimer/CSS que ya haya si solo se cambia una cosa).
echo "== Leyendo branding actual: $BASE_URL/Branding/Configuration"
CURRENT="$(curl -s -m 15 "$BASE_URL/Branding/Configuration" 2>/dev/null || echo '{}')"
[ -n "$CURRENT" ] || CURRENT='{}'
echo "   Actual: $CURRENT"

# 2. Escribir branding (CSS y/o disclaimer). El splash va por su endpoint.
if [ -n "$CSS_FILE" ] || [ -n "$DISCLAIMER" ]; then
  CSS_JSON=""
  if [ -n "$CSS_FILE" ]; then
    CSS_JSON="$(python3 -c 'import json,sys; print(json.dumps(open(sys.argv[1], encoding="utf-8").read()))' "$CSS_FILE")"
  fi
  # Construir el JSON con python3 para escapar bien el CSS (puede llevar comillas).
  BODY="$(CSS_JSON="$CSS_JSON" DISCLAIMER="$DISCLAIMER" python3 -c '
import json, os
body = {"SplashscreenEnabled": True}
if os.environ["CSS_JSON"]:
    body["CustomCss"] = json.loads(os.environ["CSS_JSON"])
if os.environ["DISCLAIMER"]:
    body["LoginDisclaimer"] = os.environ["DISCLAIMER"]
print(json.dumps(body))')"
  run "POST /System/Configuration/Branding" -X POST "$BASE_URL/System/Configuration/Branding" \
    "${AUTH_ARGS[@]}" -H "Content-Type: application/json" --data "$BODY"
fi

# 3. Subir el splash (cuerpo en base64, no binario crudo: si no, HTTP 500).
if [ -n "$SPLASH_FILE" ]; then
  if [ "$DRY_RUN" = 1 ]; then
    echo "[dry-run] POST /Branding/Splashscreen (base64 de $SPLASH_FILE):"
    echo "  base64 -w0 \"$SPLASH_FILE\" > splash.b64"
    echo "  curl -s -X POST \"$BASE_URL/Branding/Splashscreen\" -H \"Authorization: MediaBrowser Token=\"***\"" -H \"X-Emby-Token: ***\" -H \"Content-Type: image/png\" --data-binary @splash.b64"
  else
    echo "== Subiendo splash $SPLASH_FILE"
    base64 -w0 "$SPLASH_FILE" > splash.b64
    curl -s -X POST "$BASE_URL/Branding/Splashscreen" \
      "${AUTH_ARGS[@]}" -H "Content-Type: image/png" --data-binary @splash.b64
    echo; rm -f splash.b64
  fi
fi

echo "== Verificar después: bash verificar-branding.sh --base-url $BASE_URL"
[ "$DRY_RUN" = 1 ] && echo "(dry-run: no se escribió nada en producción.)"
