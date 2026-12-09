#!/usr/bin/env bash
# jellyfin-status.sh — estado de CiverPlay (Lenovo) en una tabla.
# Uso: JELLYFIN_URL=http://192.168.1.86:8096 JELLYFIN_API_KEY=<key> ./jellyfin-status.sh
# La key se lee de la bóveda, nunca se escribe en el repo.
set -euo pipefail
BASE="${JELLYFIN_URL:-http://192.168.1.86:8096}"
KEY="${JELLYFIN_API_KEY:-}"
[ -n "$KEY" ] || { echo "FALTA JELLYFIN_API_KEY"; exit 2; }
echo "== Servidor =="
curl -fsS -H "Authorization: MediaBrowser Token=\"$KEY\"" -H "X-Emby-Token: $KEY" "$BASE/System/Info" | python3 -c "
import json,sys
d=json.load(sys.stdin)
print('Nombre:',d.get('ServerName'),'| Versión:',d.get('Version'),'| SO:',d.get('OperatingSystem'))
print('ID:',d.get('Id'))"
echo "== Bibliotecas =="
curl -fsS -H "Authorization: MediaBrowser Token=\"$KEY\"" -H "X-Emby-Token: $KEY" "$BASE/Library/VirtualFolders" | python3 -c "
import json,sys
for l in json.load(sys.stdin):
    print('-',l.get('Name'),'->',', '.join(l.get('Locations') or []))"
echo "== Tareas programadas (última ejecución) =="
curl -fsS -H "Authorization: MediaBrowser Token=\"$KEY\"" -H "X-Emby-Token: $KEY" "$BASE/ScheduledTasks" | python3 -c "
import json,sys
for t in json.load(sys.stdin):
    r=t.get('LastExecutionResult') or {}
    print('-',t.get('Name'),'|',t.get('State'),'| último:',r.get('EndTimeUtc'))" | head -20
