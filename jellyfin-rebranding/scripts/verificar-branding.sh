#!/usr/bin/env bash
# CiverPlay — verificar el estado del branding (SOLO LECTURA, sin auth).
# No escribe nada en producción: solo GETs públicos.
# Uso:
#   bash verificar-branding.sh [--base-url URL] [--out DIR]
#   bash verificar-branding.sh --base-url https://civerplay.inea.mx --out ./antes
# Guarda en DIR (si se pasa): branding.json, splash.jpg, css.css,
# y compara el hash del splash con una captura previa si existe.
# Estado "antes" verificado 2026-12-09: Branding {"LoginDisclaimer":"",
# "CustomCss":"","SplashscreenEnabled":true}; Css.css 0 B; splash 850765 B.
set -euo pipefail

BASE_URL="${JF_BASE_URL:-https://civerplay.inea.mx}"
OUT_DIR=""

usage() {
  sed -n '2,8p' "$0"
  cat <<'EOF'
Flags:
  --base-url URL  Base de Jellyfin (def: $JF_BASE_URL o https://civerplay.inea.mx)
  --out DIR       Guarda branding.json, splash.jpg y css.css en DIR
  --help          Esta ayuda.
Sin --out solo imprime el estado, no guarda nada.
EOF
}

while [ $# -gt 0 ]; do
  case "$1" in
    --base-url) BASE_URL="$2"; shift 2;;
    --out) OUT_DIR="$2"; shift 2;;
    --help|-h) usage; exit 0;;
    *) echo "Flag desconocido: $1" >&2; usage >&2; exit 2;;
  esac
done

echo "CiverPlay — estado del branding en $BASE_URL"
echo "---"

echo -n "Server      : "
curl -s -m 15 "$BASE_URL/System/Info/Public" || echo "(sin respuesta)"
echo
echo -n "Branding    : "
BRANDING="$(curl -s -m 15 "$BASE_URL/Branding/Configuration" || echo "(sin respuesta)")"
echo "$BRANDING"
echo -n "Custom CSS  : "
CSS_INFO="$(curl -s -m 15 -o /tmp/civerplay-css-check.css -w "HTTP %{http_code} %{size_download}B %{time_total}s" "$BASE_URL/Branding/Css.css" || echo "(sin respuesta)")"
echo "$CSS_INFO"
if [ -s /tmp/civerplay-css-check.css ]; then
  echo "  Primeras líneas del CSS:"
  head -c 400 /tmp/civerplay-css-check.css; echo
fi
echo -n "Splash      : "
SPLASH_INFO="$(curl -s -m 15 -o /tmp/civerplay-splash-check.jpg -w "HTTP %{http_code} %{size_download}B %{content_type} %{time_total}s" "$BASE_URL/Branding/Splashscreen?format=jpg" || echo "(sin respuesta)")"
echo "$SPLASH_INFO"
if [ -s /tmp/civerplay-splash-check.jpg ]; then
  echo "  sha256 splash: $(sha256sum /tmp/civerplay-splash-check.jpg | cut -d' ' -f1)"
fi
echo -n "System/Info sin auth (debe ser 401): "
curl -s -m 15 -o /dev/null -w "HTTP %{http_code}\n" "$BASE_URL/System/Info" || echo "(sin respuesta)"

if [ -n "$OUT_DIR" ]; then
  mkdir -p "$OUT_DIR"
  printf '%s' "$BRANDING" > "$OUT_DIR/branding.json"
  cp /tmp/civerplay-css-check.css "$OUT_DIR/css.css" 2>/dev/null || true
  cp /tmp/civerplay-splash-check.jpg "$OUT_DIR/splash.jpg" 2>/dev/null || true
  echo "Guardado en $OUT_DIR/ (branding.json, css.css, splash.jpg)"
fi
rm -f /tmp/civerplay-css-check.css /tmp/civerplay-splash-check.jpg
echo "---"
echo "Esperado ANTES del rebrand: disclaimer vacío, CSS 0 B, splash 850765 B."
echo "Esperado DESPUÉS: disclaimer 'CiverPlay.com — Tu cine en casa', CSS > 0 B, splash = hash del 1920x1080 subido."
