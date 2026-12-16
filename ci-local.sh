#!/bin/bash
# ci-local.sh — CI local equivalente a .github/workflows/ci.yml
# Uso: bash ci-local.sh   (exit 0 = verde, exit 1 = rojo con detalle)
set -uo pipefail
cd "$(dirname "$0")"
FALLOS=0
ok()   { echo "OK   $*"; }
mal()  { echo "FAIL $*"; FALLOS=$((FALLOS+1)); }

echo "== 1. py_compile (python) =="
N=0
while IFS= read -r f; do
  N=$((N+1))
  python3 -m py_compile "$f" 2>/dev/null || mal "py_compile $f"
done < <(find . -name '*.py' -not -path './.git/*' -not -path '*/__pycache__/*')
ok "py_compile revisados: $N"

echo "== 2. bash -n (shell) =="
N=0
while IFS= read -r f; do
  N=$((N+1))
  bash -n "$f" 2>/dev/null || mal "bash -n $f"
done < <(find . -name '*.sh' -not -path './.git/*')
ok "bash -n revisados: $N"

echo "== 3. SKILL.md (frontmatter name+description) =="
N=0
while IFS= read -r f; do
  N=$((N+1))
  head -n 10 "$f" | grep -q '^name:' || mal "SKILL.md sin name: $f"
  head -n 10 "$f" | grep -q '^description:' || mal "SKILL.md sin description: $f"
done < <(find . -name 'SKILL.md' -not -path './.git/*')
ok "SKILL.md revisados: $N"

echo "== 4. catalogo.json (JSON válido + entradas) =="
python3 - <<'PY' || mal "catalogo.json inválido"
import json, sys
d = json.load(open("jellyfin-personalizacion/catalogo.json", encoding="utf-8"))
entradas = d.get("entradas") or d.get("items") or []
print(f"catalogo.json OK, entradas: {len(entradas)}")
sys.exit(0 if len(entradas) > 0 else 1)
PY

echo "== 5. escaneo de secretos (patrones, sin valores) =="
# Solo nombres de patrón en el reporte; nunca se imprime el valor hallado.
PATRONES='(ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----|xox[baprs]-[A-Za-z0-9-]{10,}|sk-[A-Za-z0-9]{32,})'
HITS=$(grep -rIlE "$PATRONES" --exclude-dir=.git --exclude='ci-local.sh' \
        --exclude='ci.yml' . 2>/dev/null || true)
if [ -n "$HITS" ]; then
  echo "$HITS" | while read -r f; do echo "FAIL posible secreto en: $f"; done
  FALLOS=$((FALLOS+1))
else
  ok "sin patrones de secreto"
fi
# URL con userinfo (usuario:clave@host) prohibida en el repo
HITS2=$(grep -rIlE 'https?://[^/@[:space:]]+:[^/@[:space:]]+@' \
         --exclude-dir=.git --exclude='ci-local.sh' --exclude='ci.yml' \
         . 2>/dev/null || true)
if [ -n "$HITS2" ]; then
  echo "$HITS2" | while read -r f; do echo "FAIL URL con userinfo en: $f"; done
  FALLOS=$((FALLOS+1))
else
  ok "sin URLs con userinfo"
fi

echo "== 6. MCP E2E (initialize + tools/list + tools/call) =="
python3 tools/mcp-probar.py || mal "mcp-probar"

echo "== 7. Jellyseerr E2E dry =="
python3 tools/jellyseerr-e2e.py --dry || mal "jellyseerr-e2e dry"

echo "== resultado: $([ "$FALLOS" -eq 0 ] && echo VERDE || echo "ROJO ($FALLOS fallos)") =="
exit "$FALLOS"
