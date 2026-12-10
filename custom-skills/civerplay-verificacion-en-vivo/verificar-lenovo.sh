#!/bin/bash
# CiverPlay verificación en vivo — Lenovo
# Uso: bash verificar-lenovo.sh
# Salida: log en ~/workspace/civerplay-asus-eliminar/verificacion-en-vivo-YYYY-MM-DD.log
set -u
LOG=~/workspace/civerplay-asus-eliminar/verificacion-en-vivo-$(date +%F).log
mkdir -p ~/workspace/civerplay-asus-eliminar
{
echo "=== CiverPlay verificación en vivo — $(date '+%F %T %Z') ==="
echo "--- 1. Jellyfin localhost Lenovo ---"
timeout 60 python3 ~/workspace/lenovo-multiacceso/ssh-lenovo-via-fleet5.py "curl.exe -sk -m 10 http://127.0.0.1:8096/System/Info/Public" 2>&1 | head -5
echo "--- 2. Dominio civerplay.com ---"
timeout 60 python3 ~/workspace/lenovo-multiacceso/ssh-lenovo-via-fleet5.py "curl.exe -sk -m 10 https://civerplay.com/System/Info/Public" 2>&1 | head -5
echo "--- 3. DB conteos ---"
timeout 60 python3 ~/workspace/lenovo-multiacceso/ssh-lenovo-via-fleet5.py "sqlite3.exe D:\civer_media\data\data\jellyfin.db \"SELECT Type, COUNT(*) FROM BaseItems GROUP BY Type ORDER BY 2 DESC;\"" 2>&1 | head -20
echo "--- 4. Montajes C:\media ---"
timeout 60 python3 ~/workspace/lenovo-multiacceso/ssh-lenovo-via-fleet5.py "dir C:\media" 2>&1 | head -20
echo "--- 5. rclone procesos ---"
timeout 60 python3 ~/workspace/lenovo-multiacceso/ssh-lenovo-via-fleet5.py "tasklist /FI \"IMAGENAME eq rclone.exe\" /FO TABLE" 2>&1 | head -25
echo "--- 6. cloud_todas (timeout 120s, 0 entradas = FAIL) ---"
timeout 120 python3 ~/workspace/lenovo-multiacceso/ssh-lenovo-via-fleet5.py "dir C:\media\cloud_todas" 2>&1 | head -40
echo "--- 7. D: libre ---"
timeout 60 python3 ~/workspace/lenovo-multiacceso/ssh-lenovo-via-fleet5.py "dir D:" 2>&1 | head -10
echo "=== FIN ==="
} | tee "$LOG"
