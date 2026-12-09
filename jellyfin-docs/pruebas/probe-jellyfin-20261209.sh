#!/bin/bash
# probe-jellyfin-20261209.sh — Pruebas COMPLETAS en vivo Jellyfin CiverPlay.
# SOLO LECTURA: únicamente GET. Sin auth, sin API key, sin escribir nada
# en el servidor Jellyfin. Se ejecuta EN fleet-1 (egress total).
# Salida: $HOME/jfprobe-20261209/ (un .body + .hdr + .err por endpoint).
set -u
BASE_PUB="https://civerplay.inea.mx"
BASE_LAN="http://192.168.1.86:8096"
SID="7752a01bf622422ca345a4e9c6fc4ceb"
OUT="$HOME/jfprobe-20261209"
mkdir -p "$OUT"
echo "fleet-1 UTC: $(date -u +%FT%TZ) | MST: $(TZ=America/Ciudad_Juarez date +%FT%T)"
echo "---"

probe() {
  local name="$1"; local url="$2"; shift 2
  local res rc
  res=$(curl -s -m 20 -D "$OUT/$name.hdr" -o "$OUT/$name.body" -w "%{http_code} %{time_total} %{size_download}" "$@" "$url" 2>"$OUT/$name.err")
  rc=$?
  echo "RESULT $name | $url | curl_rc=$rc | http_code time_s size_B: $res"
}

probe sysinfo-public      "$BASE_PUB/System/Info/Public"
probe branding-config     "$BASE_PUB/Branding/Configuration"
probe branding-css        "$BASE_PUB/Branding/Css.css"
probe branding-splash     "$BASE_PUB/Branding/Splashscreen?format=jpg"
probe lib-virtualfolders  "$BASE_PUB/Library/GetVirtualFolders"
probe search-hints        "$BASE_PUB/Search/Hints?SearchTerm=Civer&IncludeItemTypes=Movie&Limit=5"
probe dlna-desc-pub       "$BASE_PUB/dlna/$SID/description.xml"
probe sessions            "$BASE_PUB/Sessions"
probe plugins             "$BASE_PUB/Plugins"
probe tasks               "$BASE_PUB/ScheduledTasks"
probe web-index           "$BASE_PUB/web/index.html"
probe sysinfo             "$BASE_PUB/System/Info"
probe users               "$BASE_PUB/Users"
probe users-public        "$BASE_PUB/Users/Public"
probe openapi             "$BASE_PUB/api-docs/swagger.json"
probe lan-sysinfo-public  "$BASE_LAN/System/Info/Public"
probe lan-dlna-desc       "$BASE_LAN/dlna/$SID/description.xml"
probe lan-web-index       "$BASE_LAN/web/index.html"
probe lan-branding-config "$BASE_LAN/Branding/Configuration"

echo "---"
echo "ARCHIVOS:"
ls -l "$OUT" | awk '{print $5, $9}'
echo "--- MUESTRAS (primeras 20 lineas, texto; splash solo cabeceras) ---"
for f in sysinfo-public branding-config branding-css lib-virtualfolders search-hints dlna-desc-pub sessions plugins tasks sysinfo users users-public openapi lan-sysinfo-public lan-dlna-desc lan-branding-config; do
  echo "=== $f ==="
  if [ -s "$OUT/$f.body" ]; then file "$OUT/$f.body"; head -c 2000 "$OUT/$f.body"; echo; else echo "(cuerpo vacio; err: $(cat "$OUT/$f.err" 2>/dev/null))"; fi
done
echo "=== branding-splash (cabeceras) ==="
cat "$OUT/branding-splash.hdr"
echo "=== web-index (primeras 40 lineas) ==="
head -40 "$OUT/web-index.body"
echo "=== lan-web-index (primeras 5 lineas) ==="
head -5 "$OUT/lan-web-index.body"
echo "--- FIN ---"
