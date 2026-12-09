#!/usr/bin/env bash
# tools/jellyfin-docs-search.sh — busca en la documentación local de
# Jellyfin del repo (skills, docs, kit CiverPlay) sin navegador ni red.
# Solo lectura: grep sobre archivos .md/.txt/.css del repo.
#
# Uso:
#   jellyfin-docs-search.sh "intro skipper"     busca la frase
#   jellyfin-docs-search.sh --files "custom.css" busca por nombre de archivo
#   jellyfin-docs-search.sh --list-roots         muestra las raíces buscadas
#   jellyfin-docs-search.sh --help
set -euo pipefail

# Raíz del repo = padre del directorio de esta tool.
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ROOTS=(
  "$REPO/skills"
  "$REPO/docs"
  "$REPO/tutorials"
  "$REPO/jellyfin"
  "$REPO/jellyfin-docs"
  "$REPO/jellyfin-plugins-skins"
)
# Kit CiverPlay (fuera del repo): si existe, también se busca en él
# (aquí vive custom.css, que el SKILL.md pone como ejemplo de --files).
KIT="$HOME/workspace/your_files/civerplay-jellyfin-kit"
[ -d "$KIT" ] && ROOTS+=("$KIT")
# .git se excluye siempre: nunca se indexa ni se ejecuta nada de ahí.
# upstream/ también se excluye: son las copias prístinas de los docs
# oficiales; indexarlas duplicaría cada resultado (search-docs.py hace
# lo mismo con EXCLUIR={"upstream"}).
GREP_OPTS=(--exclude-dir=.git --exclude-dir=__pycache__ --exclude-dir=upstream -I)

usage() {
  cat <<'EOF'
Uso: jellyfin-docs-search.sh [--files] <consulta> | --list-roots | --help

Busca en los docs locales de Jellyfin del repo (skills, docs, tutorials,
jellyfin/, jellyfin-docs/, jellyfin-plugins-skins/). Solo lectura, sin red.

Opciones:
  --files <patrón>   busca archivos por nombre (find -iname) en vez de por contenido
  --list-roots       muestra las raíces buscadas y sale
  --help             esta ayuda

Ejemplos:
  jellyfin-docs-search.sh "intro skipper"
  jellyfin-docs-search.sh "CiverPlay"
  jellyfin-docs-search.sh --files "custom.css"
EOF
}

list_roots() {
  for r in "${ROOTS[@]}"; do
    if [ -d "$r" ]; then echo "OK   $r"; else echo "FALTA $r"; fi
  done
}

[ "${1:-}" = "--help" ] || [ "${1:-}" = "-h" ] || [ $# -eq 0 ] && { usage; exit 0; }

if [ "$1" = "--list-roots" ]; then list_roots; exit 0; fi

if [ "$1" = "--files" ]; then
  [ -n "${2:-}" ] || { echo "Falta el patrón: $0 --files <patrón>" >&2; exit 2; }
  found=0
  for r in "${ROOTS[@]}"; do
    [ -d "$r" ] || continue
    while IFS= read -r f; do echo "$f"; found=1; done \
      < <(find "$r" -path '*/.git' -prune -o -path '*/upstream' -prune -o -type f -iname "*$2*" -print 2>/dev/null)
  done
  [ "$found" = 1 ] || { echo "Sin resultados para archivos '*$2*'."; exit 1; }
  exit 0
fi

QUERY="$*"
hits=0
for r in "${ROOTS[@]}"; do
  [ -d "$r" ] || continue
  while IFS= read -r line; do echo "$line"; hits=$((hits + 1)); done \
    < <(grep -rni "${GREP_OPTS[@]}" --include='*.md' --include='*.txt' \
        --include='*.css' --include='*.sh' --include='*.py' \
        -e "$QUERY" "$r" 2>/dev/null | head -50 || true)
done
if [ "$hits" -eq 0 ]; then
  echo "Sin resultados locales para: $QUERY"
  echo "Prueba menos palabras, un sinónimo, o busca en web (browser.search)."
  exit 1
fi
