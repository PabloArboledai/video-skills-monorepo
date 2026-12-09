---
name: jellyfin-remote-tailscale
description: "Acceso a Jellyfin desde fuera de casa con Tailscale, sin abrir puertos. Úsala para ver tus películas desde el teléfono en cualquier lugar."
---

# Jellyfin: acceso remoto con Tailscale

Fuente: curso Jellyfin (Human Technology), videos #40, #41.

## Cuándo usarla
- Ver Jellyfin desde el teléfono fuera de casa sin abrir puertos ni usar
  contraseñas de router.
- Dar acceso remoto a la familia sin exponer el servidor a internet.

## Pasos
1. Crea una red Tailscale (tailscale.com) con tu cuenta.
2. En el servidor: instala Tailscale y conéctalo:
   ```bash
   curl -fsSL https://tailscale.com/install.sh | sh
   sudo tailscale up
   ```
   (abre el enlace que muestra para autorizar el nodo).
3. En el teléfono: instala la app Tailscale, entra con la misma cuenta.
4. Apunta el cliente Jellyfin a la IP Tailscale del servidor
   (p. ej. `http://100.x.x.x:8096`) o al nombre MagicDNS
   (`http://nombre-del-nodo:8096`).
5. Verifica: con el Wi-Fi apagado (datos móviles), abre Jellyfin: debe cargar.

## Verificación
```bash
tailscale status            # el servidor y el teléfono aparecen
curl -s -o /dev/null -w "%{http_code}\n" http://100.x.x.x:8096
```

## Errores comunes
- La app no conecta fuera de casa: Tailscale no está "up" en el teléfono.
- Usas la IP LAN (192.168.x.x): fuera de casa no existe; usa la 100.x de Tailscale.
- No abrir puertos: con Tailscale NO hace falta port-forwarding; si lo
  abriste, ciérralo (menos superficie de ataque).

## Reversión
`sudo tailscale down` en el servidor; el acceso local (192.168.x.x) sigue igual.
