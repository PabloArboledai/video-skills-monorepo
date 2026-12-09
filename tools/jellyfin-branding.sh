#!/usr/bin/env bash
# tools/jellyfin-branding.sh — plan y bundle del rebrand CiverPlay.
# SOLO planifica en local: verifica el kit, imprime el orden de capas
# y (con --out) genera el CSS combinado en un archivo local para
# revisar/pegar a mano. NO aplica nada al servidor vivo, NO toca la
# Lenovo, NO hace red. La aplicación se hace a mano en la Lenovo con
# acceso verificado (ver el README del kit).
#
# Kit por defecto: ~/workspace/your_files/civerplay-jellyfin-kit/
# Uso:
#   jellyfin-branding.sh check                  verifica el kit
#   jellyfin-branding.sh plan                   orden de capas + pasos
#   jellyfin-branding.sh bundle --out FILE.css  genera el CSS combinado
#   jellyfin-branding.sh revert-plan            pasos de reversión
#   jellyfin-branding.sh --kit DIR <comando>    otro kit
#   jellyfin-branding.sh --help
set -euo pipefail

KIT="${KIT:-$HOME/workspace/your_files/civerplay-jellyfin-kit}"
OUT=""

usage() {
  cat <<'EOF'
Uso: jellyfin-branding.sh [--kit DIR] <comando> [--out FILE.css]

Comandos (todos locales, sin red, sin tocar el servidor vivo):
  check        verifica que el kit existe (CSS + assets clave)
  plan         imprime el orden de capas y los pasos de aplicación
  bundle       genera el CSS combinado (requiere --out FILE.css)
  revert-plan  imprime los pasos de reversión

Opciones:
  --kit DIR    ruta del kit (defecto ~/workspace/your_files/civerplay-jellyfin-kit)
  --out FILE   destino del bundle (solo con bundle)
  --help       esta ayuda

El bundle NO se aplica solo: se revisa y se pega a mano en la Lenovo
(Dashboard → General → Custom CSS) tras el snapshot verificado.
EOF
}

need() { # $1=ruta $2=descripción
  if [ -f "$1" ]; then echo "OK   $2 ($1)"; else echo "FALTA $2 ($1)"; return 1; fi
}

cmd_check() {
  local rc=0
  [ -d "$KIT" ] || { echo "FALTA kit: $KIT"; return 1; }
  need "$KIT/custom.css" "skin CiverPlay" || rc=1
  need "$KIT/rebrand-persistent.css" "capa persistente" || rc=1
  need "$KIT/README.md" "README del kit" || rc=1
  need "$KIT/CHECKLIST.md" "checklist" || rc=1
  need "$KIT/assets/logo.png" "logo principal" || rc=1
  need "$KIT/assets/logo-horizontal-slim.png" "logo horizontal slim" || rc=1
  need "$KIT/assets/splash.png" "splash" || rc=1
  need "$KIT/assets/favicon.ico" "favicon" || rc=1
  if [ "$rc" = 0 ]; then
    echo "Kit OK: $(wc -l < "$KIT/custom.css") líneas custom.css, $(wc -l < "$KIT/rebrand-persistent.css") líneas rebrand-persistent.css"
  else
    echo "Kit INCOMPLETO: revisa lo que falta arriba."
  fi
  return "$rc"
}

cmd_plan() {
  cat <<'EOF'
Plan de rebrand CiverPlay (Jellyfin 12.4.0, Lenovo) — orden de capas:

  0. SNAPSHOT verificado antes de tocar nada (scripts/snapshot-civerplay.ps1).
     Sin snapshot verificado, NO se aplica nada en vivo.
  1. Tema base OPCIONAL (skins.md): p. ej. ElegantFin o Ultrachromic.
     JellyFlix roto en 10.11+; su integración la lleva otro agente (ASUS).
  2. Plugin Custom Logo (plugins.md #12): subir logo.png, splash.png,
     favicon.ico desde el panel. Alternativa: Custom Branding de
     Jellyfin Enhanced (plugins.md #10).
  3. Branding del panel: nombre del servidor = CiverPlay; logo de login.
  4. CSS CiverPlay, EN ESTE ORDEN en Dashboard → General → Custom CSS:
       a) custom.css del kit (skin completo)
       b) rebrand-persistent.css (entre === CIVERPLAY-REBRAND-START/END ===)
     La capa CiverPlay va DESPUÉS del tema base. Nunca se borra el tema
     de otro agente; se reordena.
  5. Verificar con CHECKLIST.md del kit + Ctrl+F5.

Archivos: ~/workspace/your_files/civerplay-jellyfin-kit/
Detalle: README.md del kit (§2–§5) y skills/jellyfin-rebranding-total.
EOF
}

cmd_bundle() {
  [ -n "$OUT" ] || { echo "bundle requiere --out FILE.css" >&2; exit 2; }
  cmd_check >/dev/null || { echo "Kit incompleto; no genero el bundle." >&2; exit 1; }
  {
    echo "/* CiverPlay — bundle generado por tools/jellyfin-branding.sh"
    echo "   Fecha: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
    echo "   Orden: custom.css y DESPUÉS rebrand-persistent.css."
    echo "   NO se aplica solo: pegar a mano en Dashboard → General → Custom CSS"
    echo "   tras snapshot verificado. Reversión: borrar el CSS y guardar. */"
    echo
    cat "$KIT/custom.css"
    echo
    cat "$KIT/rebrand-persistent.css"
  } > "$OUT"
  echo "Bundle escrito en $OUT ($(wc -l < "$OUT") líneas). NO aplicado al servidor."
}

cmd_revert() {
  cat <<'EOF'
Reversión del rebrand CiverPlay (todo reversible):

  1. Borrar el CSS personalizado (Dashboard → General → Custom CSS) y
     guardar → vuelve el tema base al instante.
  2. Quitar las imágenes en Custom Logo / Jellyfin Enhanced (o
     desinstalar el plugin) → vuelve el logo Jellyfin.
  3. Si hace falta volver al estado previo completo:
     scripts/restore-civerplay.ps1 del kit (usa el snapshot).
  4. Nada de esto toca bibliotecas, usuarios ni CiverCode.
EOF
}

if [ "${1:-}" = "--help" ] || [ "${1:-}" = "-h" ] || [ $# -eq 0 ]; then usage; exit 0; fi
if [ "$1" = "--kit" ]; then KIT="${2:-}"; [ -n "$KIT" ] || { echo "Falta DIR tras --kit" >&2; exit 2; }; shift 2; fi

CMD="${1:-}"; shift || true
while [ $# -gt 0 ]; do
  case "$1" in
    --out) OUT="${2:-}"; shift 2 ;;
    --help|-h) usage; exit 0 ;;
    *) echo "Opción desconocida: $1" >&2; usage >&2; exit 2 ;;
  esac
done

case "$CMD" in
  check) cmd_check ;;
  plan) cmd_plan ;;
  bundle) cmd_bundle ;;
  revert-plan) cmd_revert ;;
  *) echo "Comando desconocido: $CMD" >&2; usage >&2; exit 2 ;;
esac
