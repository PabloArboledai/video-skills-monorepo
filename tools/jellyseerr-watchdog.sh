#!/bin/bash
# jellyseerr-watchdog.sh — mantiene Seerr/Seerr (ex-Jellyseerr) + ingress cloudflared.
# Cron HP One cada 2 min con flock. Reforzado 2026-12-15 19:16 MST:
# causa raíz caída = migración Jellyseerr->Seerr en vivo + watchdog con
# nombre de contenedor viejo y timeout 15s bajo carga 35 (bucle reinicios).
# Ahora: detecta contenedor civerplay-seerr o civerplay-seerr, solo
# docker start si está parado (nunca reinicia uno que está arrancando),
# timeout 30s, 2 lecturas antes de reparar, enfriamiento entre reparaciones.
# Reversión: quitar línea de cron y borrar ~/jellyseerr-watchdog/.
set -u
DIR="$HOME/jellyseerr-watchdog"
mkdir -p "$DIR"
LOG="$DIR/watchdog.log"
ts() { date '+%Y-%m-%d %H:%M:%S %Z'; }
codigo() { curl -s -o /dev/null -w '%{http_code}' -m 30 "$1" 2>/dev/null || echo 000; }
contenedor() {
  for n in civerplay-seerr civerplay-seerr; do
    if docker inspect "$n" >/dev/null 2>&1; then echo "$n"; return; fi
  done
}
enfriamiento() { # $1=marca $2=segundos; 0 si puede actuar
  local marca="$DIR/$1" ahora ultimo
  ahora=$(date +%s); ultimo=$(cat "$marca" 2>/dev/null || echo 0)
  if [ $((ahora - ultimo)) -gt "$2" ]; then echo "$ahora" >"$marca"; return 0; fi
  return 1
}

# Prioridad CPU: HP One 2 núcleos load 24-43; sin shares Seerr tardaba
# login 19-20 s, con 8192 bajó a 1,1-1,8 s (medido 2026-12-15 23:11 MST).
NOMBRE_CPU=$(contenedor)
if [ -n "$NOMBRE_CPU" ]; then
  SHARES=$(docker inspect -f '{{.HostConfig.CpuShares}}' "$NOMBRE_CPU" 2>/dev/null || echo 0)
  if [ "$SHARES" != "8192" ]; then
    docker update --cpu-shares 8192 "$NOMBRE_CPU" >/dev/null 2>&1 \
      && echo "$(ts) cpu-shares $SHARES->8192 en $NOMBRE_CPU" >>"$LOG"
  fi
fi

LOCAL=$(codigo http://127.0.0.1:5055/login)
if [ "$LOCAL" != "200" ]; then
  sleep 20
  LOCAL=$(codigo http://127.0.0.1:5055/login)
fi
if [ "$LOCAL" != "200" ]; then
  NOMBRE=$(contenedor)
  ESTADO=$(docker inspect -f '{{.State.Status}}' "$NOMBRE" 2>/dev/null || echo ausente)
  if [ "$ESTADO" != "running" ] && enfriamiento ultimo-arranque-contenedor 600; then
    echo "$(ts) local=$LOCAL contenedor=$NOMBRE estado=$ESTADO arrancando" >>"$LOG"
    docker start "$NOMBRE" >>"$LOG" 2>&1
    sleep 20
    LOCAL=$(codigo http://127.0.0.1:5055/login)
  else
    echo "$(ts) local=$LOCAL contenedor=$NOMBRE estado=$ESTADO no se toca (arrancando o enfriamiento)" >>"$LOG"
  fi
fi

PUB=$(codigo https://jellyseerr-hp.inea.mx/login)
if [ "$PUB" != "200" ] && [ "$LOCAL" = "200" ]; then
  if enfriamiento ultimo-reinicio-cloudflared 600; then
    echo "$(ts) publico=$PUB local=$LOCAL reiniciando cloudflared.service" >>"$LOG"
    sudo systemctl restart cloudflared.service >>"$LOG" 2>&1
    sleep 10
    PUB=$(codigo https://jellyseerr-hp.inea.mx/login)
  else
    echo "$(ts) publico=$PUB en enfriamiento, no reinicia" >>"$LOG"
  fi
fi
echo "$(ts) local=$LOCAL publico=$PUB" >>"$LOG"
tail -n 500 "$LOG" >"$LOG.tmp" && mv "$LOG.tmp" "$LOG"
[ "$LOCAL" = "200" ] && [ "$PUB" = "200" ]
