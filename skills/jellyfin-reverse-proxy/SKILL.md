---
name: jellyfin-reverse-proxy
description: "Jellyfin detrás de reverse proxy (Caddy, Apache, HAProxy, nginx): HTTPS, headers, websockets. Úsala para publicar CiverPlay con dominio sin exponer 8096 directo."
---
# Jellyfin + reverse proxy
Fuente: docs oficiales absorbidos 044-046 (apache/caddy/haproxy, 2026-12-15) en `jellyfin-docs/general/post-install/networking/8_reverse-proxy/`.
## Reglas
- Proxy a `http://127.0.0.1:8096`, preservar Host, X-Forwarded-For/Proto.
- Websockets obligatorios (sesiones/actividad en vivo): upgrade headers.
- En CiverPlay el borde actual es Cloudflare Tunnel; proxy local solo si Rubén lo ordena. Nunca HLS por CDN Cloudflare (términos).
## Caddy mínimo
```
civerplay.example {
  reverse_proxy 127.0.0.1:8096
}
```
## Verificación
`curl -sI https://dominio/System/Info/Public` → 200; login web + websocket sin errores en consola. Reversión: quitar bloque del proxy y recargar.
