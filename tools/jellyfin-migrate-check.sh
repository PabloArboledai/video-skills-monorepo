#!/usr/bin/env bash
# jellyfin-migrate-check.sh — valida un docker-compose de migración Jellyfin, solo lectura.
# Uso: ./tools/jellyfin-migrate-check.sh <compose.yml>
# Verifica: 4 variables JELLYFIN_*_DIR, binds de config/data/cache/log y rutas de media idénticas (origen==destino).
set -euo pipefail
[ "${1:-}" = "--help" ] && { echo "Uso: $0 <compose.yml>"; exit 0; }
[ $# -eq 1 ] || { echo "Uso: $0 <compose.yml>"; exit 2; }
F="$1"; [ -f "$F" ] || { echo "NO VERIFICADO: no existe $F"; exit 1; }
FALLOS=0
for v in JELLYFIN_CACHE_DIR JELLYFIN_CONFIG_DIR JELLYFIN_DATA_DIR JELLYFIN_LOG_DIR; do
  grep -q "$v" "$F" && echo "OK $v" || { echo "FALTA $v"; FALLOS=1; }
done
for p in /etc/jellyfin /var/cache/jellyfin /var/lib/jellyfin /var/log/jellyfin; do
  grep -q "$p:$p" "$F" && echo "OK bind $p" || { echo "FALTA bind $p:$p"; FALLOS=1; }
done
# Rutas de media: cada volumen no-Jellyfin debe ser origen==destino.
while IFS= read -r linea; do
  v=$(echo "$linea" | sed 's/^[[:space:]]*-[[:space:]]*//;s/[[:space:]]*$//')
  case "$v" in *:*)
    o="${v%%:*}"; d="${v##*:}"
    case "$o" in /etc/jellyfin|/var/cache/jellyfin|/var/lib/jellyfin|/var/log/jellyfin) continue;; esac
    [ "$o" = "$d" ] && echo "OK media $o" || { echo "RUTA MEDIA DISTINTA: $o -> $d (deben coincidir)"; FALLOS=1; }
    ;;
  esac
done < <(grep -E '^\s+-\s+[^ ]+:[^ ]+' "$F" || true)
[ "$FALLOS" -eq 0 ] && echo "MIGRATE-CHECK OK" || { echo "MIGRATE-CHECK CON FALLOS"; exit 1; }
