#!/usr/bin/env bash
# jellyfin-backup.sh — chequeo de respaldos Jellyfin, solo lectura por defecto.
# Uso: ./tools/jellyfin-backup.sh check [--dir RUTA] | --help
# Nunca borra ni restaura nada. La restauración real es manual (ver skill).
set -euo pipefail
DIR="${JELLYFIN_BACKUP_DIR:-}"
if [ "${1:-}" = "--help" ] || [ "${1:-}" = "-h" ]; then
  echo "Uso: $0 check [--dir RUTA]"
  echo "  check: lista backups y espacio libre, sin escribir nada."
  echo "  Env JELLYFIN_BACKUP_DIR o --dir para la carpeta (por defecto intenta las rutas conocidas)."
  exit 0
fi
[ "${1:-}" = "check" ] || { echo "Uso: $0 check [--dir RUTA]"; exit 2; }
shift || true
while [ $# -gt 0 ]; do case "$1" in --dir) DIR="$2"; shift 2;; *) echo "arg desconocido: $1"; exit 2;; esac; done
if [ -z "$DIR" ]; then
  for c in "/var/lib/jellyfin/data/backups" "$HOME/.local/share/jellyfin/data/backups" "D:/civer_media/data/data/backups"; do
    [ -d "$c" ] && DIR="$c" && break
  done
fi
if [ -z "$DIR" ] || [ ! -d "$DIR" ]; then echo "NO VERIFICADO: carpeta de backups no encontrada (pasa --dir RUTA)"; exit 1; fi
echo "Carpeta: $DIR"
df -h "$DIR" | tail -n 1
echo "Backups:"
ls -lht "$DIR" | head -n 20
COUNT=$(find "$DIR" -maxdepth 1 -name "*.zip" | wc -l)
echo "Zips: $COUNT"
[ "$COUNT" -gt 0 ] || { echo "ADVERTENCIA: 0 backups .zip en la carpeta"; exit 1; }
