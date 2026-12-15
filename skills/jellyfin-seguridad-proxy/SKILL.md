---
name: jellyfin-seguridad-proxy
description: Seguridad de Jellyfin expuesto: fail2ban/ipban, Let's Encrypt, monitoreo, proxies nginx/traefik/caddy/haproxy. Use al publicar CiverPlay o cualquier Jellyfin.
---

# Jellyfin Seguridad + Proxy avanzado

Fuente absorbida 2026-12-15: `networking/8_reverse-proxy/{nginx,traefik}` y `9_advanced/{fail2ban,ipban,letsencrypt,monitoring}`.

## Reglas
- Nunca exponer 8096 directo a internet: proxy inverso con TLS (Let's Encrypt) y headers de proxy conocidos en Jellyfin.
- fail2ban (Linux) / ipban (Windows): jail + filtro sobre log de autenticación, probar con intentos fallidos controlados antes de confiar.
- Setup avanzado fail2ban tras proxy: ban en upstream con SSH key y cadenas dinámicas; añadir IPs del proxy a Jellyfin.
- Monitoreo: health endpoint + logs; alerta solo con doble fallo consecutivo.
- WebSockets deben pasar por el proxy o el cliente pierde tiempo real.

## Prueba real 2026-12-15
Absorbidos 047-052 con encabezados verificados; skill jellyfin-reverse-proxy ya existía, esta cubre la capa de seguridad.

## Reversión
Desactivar jail/servicio y quitar bloque proxy; Jellyfin sigue en LAN.
