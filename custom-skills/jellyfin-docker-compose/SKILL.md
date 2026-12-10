---
name: jellyfin-docker-compose
description: "Jellyfin automatizado con Docker y Docker Compose (CasaOS opcional). Úsala para levantar Jellyfin en contenedor en vez de instalarlo en el sistema."
---

# Jellyfin con Docker + CasaOS (video suelto)

Fuente: video suelto "Crea tu propio SERVIDOR de películas en casa con
DOCKER y JELLYFIN | Odisea Homelab #3" — descripción verificada 2026-12-09:
servidor Jellyfin automatizado con Docker; enlaces: Discord discord.gg/ZsUpJJc,
video de CasaOS, gist de Docker Compose de HectorPulido y trash-guides.info
(servicios opcionales).

> En CiverPlay (Lenovo) Jellyfin corre NATIVO (Windows, 12.4.0). Esta skill
> es la alternativa en Docker: NO migrar sin orden expresa de Rubén.

## Cuándo usarla
- Levantar Jellyfin en cualquier PC/servidor con Docker, sin instalar nada
  en el sistema.
- Acompañarlo de descarga/organización automática (guías de trash-guides.info).

## Requisitos
- Docker + Docker Compose instalados; carpetas de medios listas.

## Pasos
1. Instala Docker (docs.docker.com) y verifica: `docker --version`.
2. (Opcional) Instala CasaOS para gestionar contenedores con interfaz web
   (ver el video de CasaOS enlazado en la descripción del video).
3. Crea `docker-compose.yml` (base del gist de HectorPulido enlazado en el video):
   ```yaml
   services:
     jellyfin:
       image: jellyfin/jellyfin:latest
       container_name: jellyfin
       user: 1000:1000
       network_mode: host
       volumes:
         - ./config:/config
         - ./cache:/cache
         - /ruta/a/tus/peliculas:/media/peliculas
         - /ruta/a/tus/series:/media/series
       restart: unless-stopped
   ```
4. Levanta: `docker compose up -d` y abre `http://<IP>:8096`.
5. Servicios opcionales (*arr): sigue trash-guides.info para descarga y
   organización automática (radarr/sonarr/prowlarr + qBittorrent).

## Verificación
```bash
docker ps | grep jellyfin
curl -s -o /dev/null -w "%{http_code}\n" http://localhost:8096
docker logs jellyfin --tail 20
```

## Errores comunes
- Permisos de `/media`: el `user: 1000:1000` debe poder leer tus carpetas;
  ajusta UID/GID a tu usuario (`id -u`, `id -g`).
- Puerto 8096 ocupado: otro Jellyfin corriendo; para uno de los dos.
- `network_mode: host` no existe en Windows/Mac Docker Desktop: usa
  `ports: ["8096:8096"]` en su lugar.

## Reversión
```bash
docker compose down        # para y borra el contenedor (config en ./config queda)
docker compose down -v     # también borra volúmenes nombrados
```
