#!/bin/bash
# jellyseerr-watchdog.sh — mantiene Jellyseerr + ingress cloudflared levantados.
# Corre en HP One por cron cada 2 min con flock. Repara solo lo caído:
# contenedor parado -> docker start; público 404 con local OK -> reinicia
# cloudflared.service (conector viejo sin regla) con enfriamiento 10 min.
# Reversión: quitar la línea de cron y borrar ~/jellyseerr-watchdog/.
set -u
DIR="$HOME/jellyseerr-watchdog"
mkdir -p "$DIR"
LOG="$DIR/watchdog.log"
ts() { date '+%Y-%m-%d %H:%M:%S %Z'; }
codigo() { curl -s -o /dev/null -w '%{http_code}' -m 15 "$1" 2>/dev/null || echo 000; }

LOCAL=$(codigo http://127.0.0.1:5055/login)
if [ "$LOCAL" != "200" ]; then
  echo "$(ts) local=$LOCAL reparando contenedor" >>"$LOG"
  docker start civerplay-jellyseerr >>"$LOG" 2>&1
  sleep 10
  LOCAL=$(codigo http://127.0.0.1:5055/login)
fi

PUB=$(codigo https://jellyseerr-hp.inea.mx/login)
if [ "$PUB" != "200" ] && [ "$LOCAL" = "200" ]; then
  MARCA="$DIR/ultimo-reinicio-cloudflared"
  AHORA=$(date +%s)
  ULTIMO=$(cat "$MARCA" 2>/dev/null || echo 0)
  if [ $((AHORA - ULTIMO)) -gt 600 ]; then
    echo "$(ts) publico=$PUB local=$LOCAL reiniciando cloudflared.service" >>"$LOG"
    echo "$AHORA" >"$MARCA"
    sudo systemctl restart cloudflared.service >>"$LOG" 2>&1
    sleep 8
    PUB=$(codigo https://jellyseerr-hp.inea.mx/login)
  else
    echo "$(ts) publico=$PUB en enfriamiento, no reinicia" >>"$LOG"
  fi
fi
echo "$(ts) local=$LOCAL publico=$PUB" >>"$LOG"
tail -n 500 "$LOG" >"$LOG.tmp" && mv "$LOG.tmp" "$LOG"
[ "$LOCAL" = "200" ] && [ "$PUB" = "200" ]
