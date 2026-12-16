# Automatización de plataformas — Radarr/Sonarr → biblioteca local → CiverPlay

Orden Rubén 2026-12-15 15:19 MST. Medido en vivo 2026-12-15 ~15:25 MST.
Límite permanente: solo fuentes legítimas/propias/dominio público, cero
compras, no indexers de copias no autorizadas. Credenciales solo por ruta
(config.xml en HP One, DB Jellyfin en Lenovo), nunca valores en repo.

## Estado medido

| Plataforma | Nodo | Estado | Evidencia |
|---|---|---|---|
| Radarr 7.0.3.10918 | HP One :7878 | 🟢 200 | rootfolder `/movies` accesible, 213 GB libres |
| Sonarr 4.0.19.2979 | HP One :8989 | 🟢 200 | rootfolder `/series` accesible, 213 GB libres |
| Prowlarr | HP One :9696 | 🟢 200 | solo viveza; indexers no configurados por este frente |
| qBittorrent | HP One :8080 | 🟢 cliente en Radarr/Sonarr enabled | WebUI 403 sin sesión (correcto) |
| Notificación Jellyfin | Radarr+Sonarr | 🟢 MediaBrowser onDownload/onUpgrade, updateLibrary=true, host Lenovo 192.168.1.86:8096 | API /notification |
| CiverPlay 12.4.0 | Lenovo :8096 | 🟢 200 | Películas Locales = `F:\Peliculas` (154 entradas), Series = `I:\Series` |
| Puente HP One→Lenovo | LAN | 🟡 SMB/SSH/Jellyfin abiertos en Lenovo; HP One sin share SMB (smbd inactive) | socket 445/139/22/8096 = 0 |

## Circuito

1. Buscar en Radarr/Sonarr (fuentes legítimas/propias) → qBittorrent descarga
   a `/downloads` (HP One, volumen compartido entre los tres contenedores).
2. Radarr importa a `/movies`, Sonarr a `/series`
   (`/home/miguel/civerplay-arr/{movies,series}` en HP One).
3. Al importar, notificación MediaBrowser dispara actualización de
   biblioteca en CiverPlay Lenovo (ya configurada, verificada arriba).
4. Hueco medido: el destino de importación vive en HP One y la biblioteca
   local de CiverPlay es `F:\Peliculas` en Lenovo. Para que lo descargado
   caiga directo en el disco local falta el puente de archivos:
   opciones reversibles, en orden: (a) share SMB en HP One de
   `civerplay-arr/movies` montado en Lenovo como ruta extra de la
   biblioteca Películas Locales; (b) sincronización programada
   HP One→Lenovo a `F:\Peliculas` con verificación hash/tamaño;
   (c) rootfolder Radarr apuntando a share de Lenovo. APLICADA 2026-12-15 opción (b): `tools/puente-hp-lenovo.py` en HP One
   (`~/civerplay-puente/`, cron */2 min con flock, crontab previo respaldado
   en `crontab-antes-20261215.txt`): sync incremental scp solo
   nuevos/cambiados (Windows sin rsync), sha256 verificado en destino,
   sin borrado, escaneo Jellyfin al haber cambios. Reversión: quitar
   línea cron. E2E puente: archivo propio 216.109 B HP One→
   `F:\Peliculas\Prueba Puente Automatizacion (2026)\` sha256
   ec0a0509… idéntico en Lenovo; escaneo dirigido `POST /Library/Media/Updated` 204, apareció en
   biblioteca intento 7 y **play 206** verificado 2026-12-15 ~16:42 MST
   con `tools/e2e-puente-lenovo.py` en Lenovo. 🟢 E2E puente cerrado.

## Prueba E2E (archivo propio)

`tools/plataformas-e2e.py` en Lenovo: genera video propio
(testsrc+sine 10 s, 216.109 B), lo importa a
`F:\Peliculas\Prueba Automatizacion CiverPlay (2026)\`, dispara
`POST /Library/Media/Updated` (escaneo inmediato) y verifica aparición
+ stream 206. Resultado 2026-12-15: importación 🟢 y disparo de escaneo
🟢; indexación 🟡 no apareció en 180 s con el servidor bajo carga de
escaneo (timeout posterior en API). Reversión: `--limpiar` borra la
carpeta de prueba y reescanea. No se afirma play hasta ver 206.

## Chequeo

`tools/plataformas-chequeo.py` en HP One: versiones, rootfolders,
download clients, notificaciones y mapeos, sin imprimir claves.
Skill: `skills/plataformas-automatizacion/SKILL.md`.

## Jellyseerr (ventanilla de pedidos)

Orden Rubén 2026-12-15 16:16 MST: enlace propio
`jellyseerr-hp.inea.mx` (patrón plataformas HP One, HTTPS público con
login, LAN/Tailscale libre), usuario Admin misma contraseña que las
demás plataformas (valor solo bóveda/ruta), conectado CiverPlay +
Radarr + Sonarr + Prowlarr + qBittorrent + puente Lenovo.
Contenedor `civerplay-jellyseerr` :5055 en HP One,
config `~/jellyseerr/config`, conexión por
`tools/jellyseerr-configurar.py` (API keys leídas de config.xml en
HP One, nunca impresas), ingress por `tools/jellyseerr-ingress.py`
con respaldo de `/etc/cloudflared/config.yml`. Reversión: quitar
contenedor, restaurar respaldo cloudflared y reiniciar
`plataformas-hp-cloudflared`.

Estado 2026-12-15 ~17:05 MST: ingress `jellyseerr-hp.inea.mx` agregado
a cloudflared con respaldo; DNS CNAME pendiente (token Cloudflare
403 en HP One, fwdproxy VM caído, `tools/jellyseerr-dns.py` listo).
Imagen `ghcr.io/fallenbagel/jellyseerr` descargada, extracción lenta
con HP One load ~40; contenedor aún no responde :5055. Al levantar:
correr `tools/jellyseerr-configurar.py`, reiniciar contenedor,
verificar login Admin y prueba 5 películas + 5 series con contenido
propio/dominio público o simulado. No se afirma Jellyseerr vivo
hasta ver HTTP 200 y login.
