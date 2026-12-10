---
name: nextcloud-install
description: "Instala Nextcloud con base de datos (MariaDB) sobre Ubuntu Server: nube privada junto a Jellyfin. Úsala para archivos, fotos y copias junto al servidor multimedia."
---

# Nextcloud: instalación con MariaDB

Fuente: curso Jellyfin (Human Technology), videos #3, #10, #11, #12.

## Cuándo usarla
- Nube privada en el mismo servidor que Jellyfin (archivos, fotos, respaldo).
- El video #3 explica qué es Nextcloud y por qué va junto a Jellyfin.

## Requisitos
- Ubuntu Server con IP fija y SSH (skill ubuntu-server-ssh-static-ip).
- Dominio o IP local; 2+ GB RAM libres.

## Pasos
1. Instala la pila LAMP mínima:
   ```bash
   sudo apt update && sudo apt install -y apache2 mariadb-server \
     php php-mysql php-gd php-curl php-zip php-xml php-mbstring php-intl php-bcmath php-gmp
   ```
2. Crea la base de datos:
   ```bash
   sudo mysql -e "CREATE DATABASE nextcloud CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;"
   sudo mysql -e "CREATE USER 'ncuser'@'localhost' IDENTIFIED BY 'UNA-CLAVE-SEGURA';"
   sudo mysql -e "GRANT ALL PRIVILEGES ON nextcloud.* TO 'ncuser'@'localhost'; FLUSH PRIVILEGES;"
   ```
3. Descarga Nextcloud y descomprime en el webroot:
   ```bash
   cd /tmp && wget https://download.nextcloud.com/server/releases/latest.zip
   sudo unzip latest.zip -d /var/www/ && sudo chown -R www-data:www-data /var/www/nextcloud
   ```
4. VirtualHost Apache (`/etc/apache2/sites-available/nextcloud.conf`) con
   DocumentRoot `/var/www/nextcloud`, habilita y reinicia:
   ```bash
   sudo a2ensite nextcloud && sudo a2enmod rewrite headers env dir mime
   sudo systemctl restart apache2
   ```
5. Abre `http://<IP>/` y completa el asistente con la BD creada en el paso 2.

## Verificación
```bash
curl -s -o /dev/null -w "%{http_code}\n" http://<IP>/status.php
sudo -u www-data php /var/www/nextcloud/occ status
```

## Errores comunes
- "Error de contraseña al montar almacenamiento externo": es el video #13
  del curso — revisa credenciales del almacenamiento externo en
  Configuración → Almacenamiento externo y el usuario/contraseña del SMB/NFS.
- Permisos: todo bajo `/var/www/nextcloud` debe ser `www-data:www-data`.
- PHP con módulos que faltan: el asistente dice cuáles; `sudo apt install php-<modulo>`.

## Reversión
```bash
sudo a2dissite nextcloud && sudo rm -rf /var/www/nextcloud
sudo mysql -e "DROP DATABASE nextcloud; DROP USER 'ncuser'@'localhost';"
```
