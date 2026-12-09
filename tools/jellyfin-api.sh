#!/usr/bin/env bash
# tools/jellyfin-api.sh — consulta la API de Jellyfin (CiverPlay 12.4.0).
# Solo lectura salvo `refresh` (re-escaneo). No aplica branding, no
# instala nada, no toca la Lenovo: solo habla HTTP con el servidor.
#
# Autenticación Jellyfin 12: Authorization: MediaBrowser Token="<key>".
# El header legacy X-Emby-Token da 401 en 12.0 — no se usa.
#
# Config por entorno (la key NUNCA va en el repo ni se imprime):
#   JELLYFIN_URL      por defecto http://192.168.1.86:8096
#   JELLYFIN_API_KEY  obligatoria (salvo --dry-run)
#
# Uso:
#   jellyfin-api.sh status              GET /System/Info
#   jellyfin-api.sh users               GET /Users
#   jellyfin-api.sh libraries           GET /Library/VirtualFolders
#   jellyfin-api.sh plugins             GET /Plugins
#   jellyfin-api.sh tasks               GET /ScheduledTasks
#   jellyfin-api.sh search "Dune"       GET /Search/Hints
#   jellyfin-api.sh get /health         GET arbitrario (solo lectura)
#   jellyfin-api.sh refresh [libraryId] POST re-escaneo (todas o una)
#   jellyfin-api.sh --dry-run status    muestra el curl sin ejecutarlo
#   jellyfin-api.sh --help
set -euo pipefail

BASE="${JELLYFIN_URL:-http://192.168.1.86:8096}"
BASE="${BASE%/}"
KEY="${JELLYFIN_API_KEY:-}"
DRY_RUN=0

usage() {
  cat <<'EOF'
Uso: jellyfin-api.sh [--dry-run] <comando> [args]

Comandos (solo lectura, salvo refresh):
  status              GET /System/Info (versión, nombre, estado)
  users               GET /Users
  libraries           GET /Library/VirtualFolders
  plugins             GET /Plugins
  tasks               GET /ScheduledTasks
  search <texto>      GET /Search/Hints?searchTerm=<texto>&limit=20
  get <ruta>          GET arbitrario, p. ej. get /health
  refresh [id]        POST re-escaneo (todas las bibliotecas, o una por id)

Opciones:
  --dry-run           muestra el curl sin ejecutarlo (no necesita key)
  --help              esta ayuda

Entorno:
  JELLYFIN_URL      por defecto http://192.168.1.86:8096
  JELLYFIN_API_KEY  obligatoria (salvo --dry-run); nunca se imprime

Auth Jellyfin 12: Authorization: MediaBrowser Token="<key>".
El header legacy X-Emby-Token da 401 en 12.0.
EOF
}

# curl con la key solo en el header; nunca se imprime la key.
api() { # $1=método $2=ruta [$3=body]
  local method="$1" path="$2" body="${3:-}"
  local url="$BASE$path"
  if [ "$DRY_RUN" = 1 ]; then
    echo "curl -s -X $method -H 'Authorization: MediaBrowser Token=\"\$JELLYFIN_API_KEY\"' '$url'${body:+ -d '$body'}"
    return 0
  fi
  [ -n "$KEY" ] || { echo "FALTA JELLYFIN_API_KEY (variable de entorno). Usa --dry-run para ver el comando sin key." >&2; exit 1; }
  command -v curl >/dev/null || { echo "FALTA curl." >&2; exit 1; }
  if [ -n "$body" ]; then
    curl -sS -X "$method" -H "Authorization: MediaBrowser Token=\"$KEY\"" \
      -H 'Content-Type: application/json' -d "$body" "$url"
  else
    curl -sS -X "$method" -H "Authorization: MediaBrowser Token=\"$KEY\"" "$url"
  fi
  echo
}

urlencode() { python3 -c "import urllib.parse,sys; print(urllib.parse.quote(sys.argv[1]))" "$1"; }

if [ "${1:-}" = "--help" ] || [ "${1:-}" = "-h" ] || [ $# -eq 0 ]; then usage; exit 0; fi
if [ "$1" = "--dry-run" ]; then DRY_RUN=1; shift; [ $# -ge 1 ] || { usage; exit 0; }; fi

case "${1:-}" in
  status)    api GET "/System/Info" ;;
  users)     api GET "/Users" ;;
  libraries) api GET "/Library/VirtualFolders" ;;
  plugins)   api GET "/Plugins" ;;
  tasks)     api GET "/ScheduledTasks" ;;
  search)
    [ -n "${2:-}" ] || { echo "Falta el texto: $0 search <texto>" >&2; exit 2; }
    api GET "/Search/Hints?searchTerm=$(urlencode "$2")&limit=20" ;;
  get)
    [ -n "${2:-}" ] || { echo "Falta la ruta: $0 get <ruta>" >&2; exit 2; }
    case "$2" in /*) ;; *) echo "La ruta debe empezar por /: $2" >&2; exit 2;; esac
    api GET "$2" ;;
  refresh)
    if [ -n "${2:-}" ]; then
      api POST "/Library/Media/Updated?libraryId=$(urlencode "$2")"
    else
      api POST "/Library/Refresh"
    fi ;;
  *) echo "Comando desconocido: $1" >&2; usage >&2; exit 2 ;;
esac
