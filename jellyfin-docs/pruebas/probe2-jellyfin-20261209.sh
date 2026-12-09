#!/bin/bash
# probe2-jellyfin-20261209.sh — fase 2: assets web/DLNA + variantes Library + fuente GH.
# SOLO LECTURA (GET). Se ejecuta EN fleet-1.
set -u
B="https://civerplay.inea.mx"
S="7752a01bf622422ca345a4e9c6fc4ceb"
D="$HOME/jfprobe2-20261209"
mkdir -p "$D"
p() {
  local name="$1"; local url="$2"
  local res
  res=$(curl -s -m 20 -o /dev/null -w "%{http_code} %{time_total} %{size_download} %{content_type}" "$url" 2>"$D/$name.err")
  echo "TIME $name | $url | $res"
}
p web-touchicon "$B/web/touchicon.f5bbb798cb2c65908633.png"
p web-favicon "$B/web/favicon.bc8d51405ec040305a87.ico"
p web-touchicon144 "$B/web/touchicon144.39209dd2362c0db7c673.png"
p web-serviceworker "$B/web/serviceworker.js"
p web-manifest "$B/web/manifest.json"
p web-favicons-72 "$B/web/favicons/touchicon72.png"
p web-favicons-114 "$B/web/favicons/touchicon114.png"
p web-favicons-144 "$B/web/favicons/touchicon144.png"
p web-favicons-512 "$B/web/favicons/touchicon512.png"
p dlna-logo240-png "$B/dlna/$S/icons/logo240.png"
p dlna-logo240-jpg "$B/dlna/$S/icons/logo240.jpg"
p dlna-logo120-png "$B/dlna/$S/icons/logo120.png"
p dlna-logo120-jpg "$B/dlna/$S/icons/logo120.jpg"
p dlna-logo48-png "$B/dlna/$S/icons/logo48.png"
p dlna-logo48-jpg "$B/dlna/$S/icons/logo48.jpg"
p dlna-scpd-contentdir "$B/dlna/$S/contentdirectory/contentdirectory.xml"
p dlna-scpd-connmgr "$B/dlna/$S/connectionmanager/connectionmanager.xml"
p dlna-scpd-mrr "$B/dlna/$S/mediareceiverregistrar/mediareceiverregistrar.xml"
p lib-virtualfolders-alt "$B/Library/VirtualFolders"
p lib-virtualfolders-slash "$B/Library/GetVirtualFolders/"
p lib-media-updated "$B/Library/Media/Updated"
echo "---GH---"
echo "VirtualFolder count in LibraryController.cs (master): $(grep -c VirtualFolder "$D/LibraryController.cs" 2>/dev/null || echo NA-falta-archivo)"
grep -n "HttpGet" "$D/LibraryController.cs" 2>/dev/null | head -25
curl -s -m 20 "https://api.github.com/repos/jellyfin/jellyfin/contents/Jellyfin.Api/Controllers?ref=master" -o "$D/controllers.json" -w "controllers %{http_code} %{time_total}s %{size_download}B\n"
python3 -c "import json;d=json.load(open('$D/controllers.json'));print([x['name'] for x in d if 'Libr' in x['name'] or 'Virtual' in x['name'] or 'Collection' in x['name']])"
for c in LibraryStructureController CollectionController; do
  curl -s -m 20 "https://raw.githubusercontent.com/jellyfin/jellyfin/master/Jellyfin.Api/Controllers/$c.cs" -o "$D/$c.cs" -w "$c %{http_code} %{time_total}s %{size_download}B\n"
  grep -n "VirtualFolder" "$D/$c.cs" 2>/dev/null | head -5
done
echo "---MANIFEST-ICONS---"
python3 -c "import json;d=json.load(open('$D/manifest.json'));print(d.get('name'), '|', d.get('short_name'), '| theme:', d.get('theme_color'), '| bg:', d.get('background_color'));print([i['src'] for i in d.get('icons',[])])"
echo "---SCPD-SIZES---"
ls -l "$D"/*.xml "$D"/*.json 2>/dev/null
tar czf "$HOME/jfprobe2-20261209.tgz" -C "$HOME" jfprobe2-20261209
ls -l "$HOME/jfprobe2-20261209.tgz"
echo "--- FIN FASE 2 ---"
