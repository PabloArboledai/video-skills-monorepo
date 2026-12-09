---
name: ubuntu-server-ssh-static-ip
description: "Conexión SSH a Ubuntu Server y IP fija (netplan). Úsala para administrar un servidor sin monitor y para que su IP no cambie nunca."
---

# Ubuntu Server: SSH + IP estática

Fuente: curso Jellyfin (Human Technology), videos #7, #8.

## Cuándo usarla
- Entrar por SSH al servidor tras instalar Ubuntu Server.
- Fijar la IP para que Jellyfin/Nextcloud no cambien de dirección.

## Pasos
1. En el servidor, averigua la IP: `ip a` (busca `inet 192.168.1.x/...`).
2. Desde tu PC: `ssh usuario@192.168.1.x` (el usuario creado en la instalación).
3. Actualiza: `sudo apt update && sudo apt upgrade -y`.
4. IP fija con netplan. Edita `/etc/netplan/00-installer-config.yaml` (o el
   archivo que exista en `/etc/netplan/`):
   ```yaml
   network:
     version: 2
     ethernets:
       eth0:            # o enp0s3 / el nombre que muestre `ip a`
         dhcp4: false
         addresses: [192.168.1.100/24]
         routes:
           - to: default
             via: 192.168.1.254
         nameservers:
           addresses: [192.168.1.254, 8.8.8.8]
   ```
5. Aplica con seguridad: `sudo netplan try` (revierte solo si no confirmas
   en 120 s) y luego `sudo netplan apply`.
6. Reconecta por SSH a la IP nueva: `ssh usuario@192.168.1.100`.

## Verificación
```bash
ip a | grep "inet 192.168.1.100"
ssh usuario@192.168.1.100 'echo OK'
```

## Errores comunes
- Nombre de interfaz distinto (`enp0s3`, `ens33`): usa el de `ip a`.
- Te quedas sin red tras `netplan apply`: `sudo netplan try` o edita desde
  consola física; el archivo YAML es sensible a espacios (2 espacios, sin tabs).
- SSH "connection refused": `sudo systemctl status ssh` y `sudo ufw allow 22/tcp`.

## Reversión
Vuelve a poner `dhcp4: true` (y borra addresses/routes) y `sudo netplan apply`.
