#!/usr/bin/env bash
# jellyfin-scan.sh — fuerza re-escaneo de bibliotecas en CiverPlay.
# Uso: JELLYFIN_API_KEY=<key> ./jellyfin-scan.sh [library_id]
# Sin library_id refresca todo. No reinicia nada.
set -euo pipefail
BASE="${JELLYFIN_URL:-http://192.168.1.86:8096}"
KEY="${JELLYFIN_API_KEY:-}"
[ -n "$KEY" ] || { echo "FALTA JELLYFIN_API_KEY"; exit 2; }
if [ -n "${1:-}" ]; then
  curl -fsS -X POST -H "Authorization: MediaBrowser Token=\"$KEY\"" -H "X-Emby-Token: $KEY" "$BASE/Library/Media/Updated?libraryId=$1" -o /dev/null -w "refresh biblioteca $1: HTTP %{http_code}\n"
else
  curl -fsS -X POST -H "Authorization: MediaBrowser Token=\"$KEY\"" -H "X-Emby-Token: $KEY" "$BASE/Library/Refresh" -o /dev/null -w "refresh total: HTTP %{http_code}\n"
fi
