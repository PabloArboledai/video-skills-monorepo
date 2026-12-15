#!/bin/bash
# puente-hp-lenovo.sh — sync reversible HP One (Radarr/Sonarr) -> Lenovo
# biblioteca local CiverPlay. Sin borrado (--delete NO): lo importado en
# HP One llega a F:\Peliculas / I:\Series; quitar el cron revierte.
# Tras cambios, dispara escaneo Jellyfin en Lenovo (token leído de su DB
# por SSH dentro de Lenovo, nunca impreso ni guardado aquí).
set -u
LOG="$HOME/civerplay-puente/puente.log"
mkdir -p "$HOME/civerplay-puente"
exec 9>"$HOME/civerplay-puente/puente.lock"
flock -n 9 || exit 0
ts() { date '+%Y-%m-%d %H:%M:%S %Z'; }
cambios=0
for par in "movies:/F:/Peliculas/" "series:/I:/Series/"; do
  src="/home/miguel/civerplay-arr/${par%%:*}/"
  dst="Usuario@192.168.1.86:${par#*:}"
  salida=$(rsync -a --partial --itemize-changes \
    -e "ssh -o BatchMode=yes -o ConnectTimeout=10" \
    "$src" "$dst" 2>&1)
  rc=$?
  echo "$(ts) rsync ${par%%:*} rc=$rc" >>"$LOG"
  if [ -n "$salida" ]; then
    echo "$salida" >>"$LOG"
    cambios=1
  fi
done
if [ "$cambios" = 1 ]; then
  ssh -o BatchMode=yes -o ConnectTimeout=10 Usuario@192.168.1.86 \
    "python -X utf8 -c \"import sqlite3,urllib.request; db=sqlite3.connect(r'D:\civer_media\data\data\jellyfin.db'); t=db.execute('select AccessToken from ApiKeys limit 1').fetchone()[0]; req=urllib.request.Request('http://127.0.0.1:8096/Library/Refresh',data=b'',headers={'Authorization':'MediaBrowser Token=\\\"'+t+'\\\"'},method='POST'); print(urllib.request.urlopen(req,timeout=30).status)\"" \
    >>"$LOG" 2>&1
  echo "$(ts) escaneo Jellyfin disparado" >>"$LOG"
fi
