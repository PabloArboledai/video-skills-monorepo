#!/usr/bin/env bash
# jellyfin-dlna-check.sh — verifica DLNA y que la Xbox 360 ve el servidor.
# Uso: ./jellyfin-dlna-check.sh
# 1) description.xml de DLNA (debe dar HTTP 200)
# 2) ARP/ping a la Xbox 360 (192.168.1.139; el ping no responde cuando está
#    apagada o en reposo: eso es normal, lo que manda es el ARP).
set -euo pipefail
BASE="${JELLYFIN_URL:-http://192.168.1.86:8096}"
echo "== DLNA description.xml =="
curl -fsS -o /dev/null -w "HTTP %{http_code}\n" "$BASE/dlna/0f4b3e3a-0000-0000-0000-000000000000/description.xml" \
  || curl -fsS "$BASE/dlna" -o /dev/null -w "HTTP %{http_code} (ruta dlna genérica)\n" \
  || echo "WARN no responde DLNA en $BASE"
echo "== Xbox 360 (192.168.1.139) =="
ping -c 2 -W 2 192.168.1.139 >/dev/null 2>&1 && echo "Xbox responde ping" || echo "Xbox no responde ping (normal si está apagada)"
arp -n 192.168.1.139 2>/dev/null | tail -1 || arp -a 2>/dev/null | grep 192.168.1.139 || echo "sin entrada ARP (Xbox fuera de red)"
