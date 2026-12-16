# Evidencia E2E Jellyseerr — 2026-12-15 18:42–18:52 MST

## Incidente y causa raíz
Rubén reportó HTTP 404 en https://jellyseerr-hp.inea.mx (captura 18:40 MST)
pese a reporte previo 307. Confirmado desde VM 18:42 MST: DNS público OK
(DoH Status 0) pero HTTPS 404. Causa: dos conectores del mismo túnel
Cloudflare en HP One — `cloudflared.service` systemd desde 02:40 MST con la
configuración anterior a la regla jellyseerr (respondía 404) y contenedor
`plataformas-hp-cloudflared` desde ~18:15 MST con la regla (respondía 307).
Cloudflare repartía peticiones entre ambos: 404 intermitente.

## Corrección reversible
- Respaldo `/etc/cloudflared/config.yml.bak-jellyseerr404-20261215-1845`.
- `systemctl restart cloudflared.service` 18:44 MST (nuevo PID, config actual).
- `systemctl enable cloudflared.service` (estaba disabled: no arrancaba al boot).
- Contenedores `civerplay-jellyseerr` y `plataformas-hp-cloudflared` ya con
  restart=unless-stopped.
- Watchdog `tools/jellyseerr-watchdog.sh` instalado en HP One
  `~/jellyseerr-watchdog/`, cron cada 2 min con flock: repara contenedor
  caído y reinicia cloudflared si público != 200 con local = 200
  (enfriamiento 10 min). Primera corrida 18:49:47 MST local=200 publico=200.
  Reversión: quitar línea cron (respaldo crontab-antes-20261215.txt).

## Verificación tras corrección (códigos/tiempos)
| Vía | Desde | Resultado |
|---|---|---|
| Público https://jellyseerr-hp.inea.mx/ | HP One egress | 307 ×10 (1,10–3,06 s) |
| Público /login | Lenovo egress | 200 en 3,49 s |
| LAN http://192.168.1.134:5055/login | Lenovo | 200 en 1,95 s |
| Tailscale http://100.104.166.73:5055/login | Lenovo | 200 en 1,87 s |
| Local 127.0.0.1:5055 | HP One | 307 en 0,69 s |
Nota: egress VM por proxy dio timeout 000 ×10 en la misma ventana (falla
conocida del proxy VM, no del destino; verificado por HP One y Lenovo).

## Capturas (Playwright Lenovo, título "Iniciar Sesión - CiverPlay Pedidos")
- login-publico.png (334.238 B, sha256 089befd1…)
- login-lan.png (334.238 B, mismo sha256: misma página)
- login-tailscale.png (77.393 B, sha256 7ec0d5b3…)
La página muestra aviso "Jellyseerr is deprecated" (migración a Seerr
pendiente a futuro); login local Admin funciona tras cerrar el aviso.

## Test 5 películas + 5 series (agentes previos, 18:15 MST)
10/10 solicitudes 201 y títulos verificados en Radarr/Sonarr por API:
Night of the Living Dead, Charade, His Girl Friday, The General, Nosferatu;
Ozzie and Harriet, Bonanza, Beverly Hillbillies, Dragnet, One Step Beyond.
Script: tools/jellyseerr-prueba-5x5.py. Sin descargas de copias no
autorizadas (preventSearch durante la prueba).
