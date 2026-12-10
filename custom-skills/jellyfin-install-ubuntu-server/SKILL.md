---
name: jellyfin-install-ubuntu-server
description: "Instala Ubuntu Server en un PC viejo y Jellyfin encima: USB booteable, instalación, primer arranque. Úsala cuando alguien quiera montar su propio servidor multimedia desde cero."
---

# Jellyfin: Ubuntu Server + instalación

Fuente: curso "Crea Tu Propio Servidor Multimedia con Jellyfin desde Cero"
(Human Technology), videos #1, #5, #6, #21, #22.

## Cuándo usarla
- Montar Jellyfin en hardware propio (PC viejo, mini PC) desde cero.
- Reinstalar el servidor tras un formateo.

## Requisitos
- PC con 2+ GB RAM (recomendado 4+), USB de 8+ GB, ISO de Ubuntu Server LTS.
- Otro PC con Rufus (Windows) o `dd` (Linux) para crear el USB.

## Pasos
1. Descarga la ISO de Ubuntu Server LTS (ubuntu.com/download/server).
2. Crea el USB booteable:
   - Windows: Rufus → selecciona ISO → GPT/UEFI → Start.
   - Linux: `sudo dd if=ubuntu.iso of=/dev/sdX bs=4M status=progress` (¡verifica `sdX`!).
3. Arranca el PC desde el USB (BIOS/UEFI → Boot menu), instala Ubuntu Server
   en todo el disco. **Activa OpenSSH durante la instalación.**
4. Primer arranque: `sudo apt update && sudo apt upgrade -y`.
5. Instala Jellyfin (repositorio oficial, Debian/Ubuntu):
   ```bash
   curl -fsSL https://repo.jellyfin.org/install-debuntu.sh | sudo bash
   sudo apt install -y jellyfin
   sudo systemctl enable --now jellyfin
   sudo systemctl status jellyfin
   ```
6. Abre `http://<IP-del-servidor>:8096` y completa el asistente (nombre, usuario
   admin, bibliotecas). Verifica: la web responde 200 y el wizard termina.

## Verificación
```bash
curl -s -o /dev/null -w "%{http_code}\n" http://<IP>:8096
sudo systemctl is-active jellyfin   # debe decir active
```

## Errores comunes
- El PC no arranca del USB: desactiva Secure Boot o cambia a Legacy/CSM.
- Puerto 8096 cerrado: `sudo ufw allow 8096/tcp` (si usas ufw).
- Jellyfin no inicia: `journalctl -u jellyfin -n 50` y revisa permisos de
  `/var/lib/jellyfin`.

## Reversión
```bash
sudo systemctl stop jellyfin && sudo apt remove --purge jellyfin
```
