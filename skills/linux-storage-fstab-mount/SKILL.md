---
name: linux-storage-fstab-mount
description: "Formatear, montar y auto-montar discos en Linux (fstab, permisos, segundo disco). Úsala para añadir almacenamiento a Jellyfin/Nextcloud sin que se desmonte al reiniciar."
---

# Linux: discos, formato, montaje y fstab

Fuente: curso Jellyfin (Human Technology), videos #13–#20, #24 y #42.

## Cuándo usarla
- Añadir un disco externo/USB al servidor para películas, series o Nextcloud.
- Que el disco se monte solo al arrancar (fstab) y Jellyfin lo vea siempre.

## Pasos
1. Lista discos: `lsblk` y `sudo blkid` (anota el UUID, no `/dev/sdX`).
2. Formatea (¡borra todo el disco!):
   ```bash
   sudo mkfs.ext4 /dev/sdX1     # o ntfs/exfat si el disco se mueve a Windows
   ```
3. Crea el punto de montaje y monta a mano primero:
   ```bash
   sudo mkdir -p /mnt/disco1
   sudo mount /dev/sdX1 /mnt/disco1
   df -h /mnt/disco1
   ```
4. Auto-montaje en `/etc/fstab` (usa UUID; respaldo antes):
   ```bash
   sudo cp /etc/fstab /etc/fstab.bak
   echo "UUID=<uuid-del-blkid> /mnt/disco1 ext4 defaults,nofail 0 2" | sudo tee -a /etc/fstab
   sudo mount -a && df -h /mnt/disco1
   ```
   `nofail` evita que el arranque se cuelgue si el disco no está.
5. Permisos para Jellyfin/Nextcloud:
   ```bash
   sudo chown -R jellyfin:jellyfin /mnt/disco1   # o www-data para Nextcloud
   sudo chmod -R 755 /mnt/disco1
   ```
6. Segundo disco: repite 1–5 con otro punto (`/mnt/disco2`) y otra línea fstab.
7. En Jellyfin: Panel → Bibliotecas → añade la ruta `/mnt/disco1` y escanea.

## Verificación
```bash
findmnt /mnt/disco1 && ls /mnt/disco1
sudo mount -a && echo "fstab OK"   # sin errores = fstab válido
```

## Errores comunes
- Disco no aparece tras reiniciar: fstab con `/dev/sdX` en vez de UUID
  (las letras cambian); usa siempre UUID.
- Jellyfin no ve archivos: permisos (paso 5) o montaje en una ruta que
  Jellyfin no tiene permitida.
- "Error de contraseña al montar almacenamiento externo" (Nextcloud):
  credenciales del recurso remoto, no del disco local (video #13).
- Arranque colgado por fstab: falta `nofail`; entra en modo rescate y quita la línea.

## Reversión
```bash
sudo umount /mnt/disco1
sudo cp /etc/fstab.bak /etc/fstab   # quita la línea añadida
```
