#!/bin/bash
# CiverPlay ASUS antes del formateo — inventario en vivo, solo lectura
# Uso: bash inventario-asus.sh
# NUNCA copia en paralelo al runner, NUNCA borra, NUNCA restaura Jellyfin.
set -u
LOG=~/workspace/civerplay-asus-eliminar/inventario-asus-$(date +%F).log
mkdir -p ~/workspace/civerplay-asus-eliminar
{
echo "=== ASUS inventario antes del formateo — $(date '+%F %T %Z') ==="
echo "--- 1. Progreso runner dn-progress3.txt (tail) ---"
timeout 60 python3 ~/workspace/ssh-asus-via-fleet5.py "type C:\Temp\dn-progress3.txt" 2>&1 | tail -20
echo "--- 2. C: raiz ---"
timeout 60 python3 ~/workspace/ssh-asus-via-fleet5.py "dir C:" 2>&1 | head -60
echo "--- 3. CiverPlay / CiverCode / CiverColmena ---"
timeout 60 python3 ~/workspace/ssh-asus-via-fleet5.py "dir C:\CiverPlay & dir C:\CiverCode & dir C:\CiverColmena" 2>&1 | head -80
echo "--- 4. Desktop asus ---"
timeout 60 python3 ~/workspace/ssh-asus-via-fleet5.py "dir C:\Users\asus\Desktop" 2>&1 | head -60
echo "--- 5. E: libre + Respaldo top-level ---"
timeout 60 python3 ~/workspace/ssh-asus-via-fleet5.py "dir E: & dir E:\Respaldo-C-2026-12-09" 2>&1 | head -60
echo "=== FIN — solo inventario, nada copiado, nada borrado ==="
} | tee "$LOG"
