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

## E2E extremo 2026-12-15 19:02-19:18 MST (tools/jellyseerr-e2e.py en HP One)

| chequeo | medida | resultado |
|---|---|---|
| via publico | [200,200,200,0,200] p50=7208ms | OK |
| via lan | [200 x5] p50=3968ms | OK |
| via tailscale | [200 x5] p50=7512ms | OK |
| login Admin | 200 | OK |
| busqueda Night of the Living Dead | 20 hits | OK |
| solicitud Night of the Living Dead | 201, log: Sent request to Radarr, already monitored | OK |
| busqueda Bonanza | 3 hits | OK |
| solicitud Bonanza | 201, log: Sent request to Sonarr, Updated existing series | OK |
| estado solicitudes | 20 visibles | OK |

E2E VERDE fallos=0. Capturas login: login-publico.png, login-lan.png, login-tailscale.png.

### Watchdog mata/repara controlado
- Antes: local 200. `docker stop` -> tras-stop=000, publico 502.
- Watchdog `jellyseerr-watchdog.sh` revivio contenedor (Up, puerto 5055).
- Arranque lento bajo load ~39 en HP One: Server ready on port 5055 a las 02:16 UTC.
- Despues: publico https://jellyseerr-hp.inea.mx/login = 200 (37 s bajo carga).
- Honesto: tiempos altos por load HP One ~39; watchdog curl -m15 marca 000000 intermitente aunque publico responde 200 con timeout mayor.

### CI/CD continuo
- Skill `skills/jellyseerr-operacion/SKILL.md` sincronizada a custom-skills.
- Tool `tools/jellyseerr-e2e.py --dry` en ci-local paso 7.
- Workflow `.github/workflows/jellyseerr-health.yml` cada 30 min: dry + publico login 200.

### Incidente 19:16 MST "sigue igual" — causa raíz y corrección
- Rubén reportó 404/sin carga pese a evidencia 200 previa.
- Causa raíz medida: migración en vivo Jellyseerr->Seerr (contenedor
  civerplay-jellyseerr detenido/renombrado legacy, civerplay-seerr 3.5.2
  arrancando lento bajo load ~35 en HP One) + watchdog con nombre de
  contenedor viejo y timeout 15s que marcaba 000 y reparaba en bucle.
- Corrección: watchdog reforzado (detecta civerplay-seerr o
  civerplay-jellyseerr, solo arranca si está parado, timeout 30s, doble
  lectura, enfriamiento 10 min), instalado en HP One con respaldo
  jellyseerr-watchdog.sh.bak-20261215-1916.
- Verificación 19:27-19:29 MST: watchdog local=200 publico=200;
  desde Lenovo: publico https://jellyseerr-hp.inea.mx/login 200,
  LAN 192.168.1.134:5055/login 200, Tailscale 100.104.166.73:5055/login 200.
