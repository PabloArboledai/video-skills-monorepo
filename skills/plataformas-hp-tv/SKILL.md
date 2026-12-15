---
name: plataformas-hp-tv
description: "Verificar en vivo las plataformas TV de HP One (Threadfin, ErsatzTV, Tvheadend y las paradas Dispatcharr/Jellyfin viejo/Sonarr-Radarr viejos): HTTPS *-hp.inea.mx con gate Admin, LAN/Tailscale sin contraseña, API/health y credencial basic-auth (máx 1 intento, valor nunca impreso). Use cuando haya que probar acceso/credenciales TV de HP One o antes de reportar que están vivas."
---

# Plataformas HP One TV — verificación y credenciales

## Alcance (6 filas del inventario)

Fuente: `~/workspace/your_files/TABLA-PLATAFORMAS-HP-LENOVO.md` +
`ops/inventory/plataformas.json` (worktree hotfix). Nodo HP One:
LAN `192.168.1.134`, Tailscale `100.104.166.73`, usuario `miguel`.

| Plataforma | Puerto | Público HTTPS | Contenedor | Estado esperado |
|---|---|---|---|---|
| Threadfin | 34400 | https://threadfin-hp.inea.mx/ | civerplay-tv-threadfin | viva (health puede dar unhealthy 🟡 aun respondiendo 200) |
| ErsatzTV | 8409 | https://ersatztv-hp.inea.mx/ | civerplay-tv-ersatztv | viva healthy |
| Tvheadend | 9981 | https://tvheadend-hp.inea.mx/ | civerplay-tv-tvheadend | viva healthy |
| Dispatcharr | 9191 | — | civerplay-tv-dispatcharr | 🟠 parada Exited(137); NO levantar (load CPU E1-1500) |
| Jellyfin viejo HP | 8096 | — | jellyfin | 🟠 parado; producción es Lenovo, NO levantar |
| Sonarr/Radarr viejos HP | 8989/7878 | — | sonarr / radarr | 🟠 parados; esos puertos hoy son del stack civerplay-* vivo |

Paths: config en `/home/miguel/civerplay-tv-software/…`; authproxy nginx
escucha LAN en el puerto nativo y loopback `127.0.0.1:18091` (Threadfin),
`:18092` (ErsatzTV), `:18093` (Tvheadend).

## Credenciales (solo rutas, nunca valores)

- Usuario único público: `Admin` (basic-auth del authproxy).
- LAN `192.168.1.0/24` y Tailscale `100.64.0.0/10`: **sin contraseña**
  (authproxy `satisfy any`); público `*-hp.inea.mx`: login Admin, sin
  sesión = `401`.
- Valor solo en: bóveda sops `secrets/secrets.enc.yaml`
  `[plataformas_hp_admin]`, VM `~/.config/plataformas-hp/credenciales.txt`
  (600), HP One `~/.config/plataformas-hp/credenciales.txt` (600) y
  `~/.config/plataformas-hp/basic-auth.txt` (600). Nunca en repo/MD/chat/log.
- Dispatcharr: aplicar Admin al levantar (solo con orden de Rubén).

## Tool

`check_hp_tv.py` (en esta carpeta), solo lectura, salida JSON sin secretos:

```bash
# Ruta canónica: sondar DESDE HP One vía malla (recomendado)
python3 ~/workspace/custom-skills/plataformas-hp-tv/check_hp_tv.py --via-mesh --json
# + credencial: 1 intento basic-auth público por plataforma viva.
# La credencial se lee en HP One y nunca viaja ni se imprime.
python3 ~/workspace/custom-skills/plataformas-hp-tv/check_hp_tv.py --via-mesh --login --json
# Sonda directa desde la VM (solo referencia: suele dar 000, ver abajo)
python3 ~/workspace/custom-skills/plataformas-hp-tv/check_hp_tv.py --json
```

Qué prueba `--via-mesh`: LAN sin auth, Tailscale sin auth, authproxy
loopback sin auth (esperado 401), API/health LAN (Threadfin `/web/`,
ErsatzTV `/iptv/channels.m3u`, Tvheadend `/api/serverinfo`), público sin
auth ×2 lecturas (esperado 401/401), login Admin opcional (esperado 200),
puertos de paradas (esperado conexión rechazada) y `docker inspect`
(estado/health/restarts, sin env).

## Reglas duras / lecciones medidas

- **000 desde la VM ≠ caída.** Medido 2026-12-15 15:10–15:17 MST: desde la
  VM todo da timeout (DNS fake-ip `198.18.x.x`, proxy `:18080` sin escucha,
  LAN/TS directos bloqueados por sandbox) mientras HP One respondía en
  0,01–0,43 s por malla. Verificar siempre con `--via-mesh` antes de
  declarar caída; el 000 es del egress/sandbox.
- Login: **máx 1 intento por plataforma** por verificación; si el público
  no responde (timeout), ese intento no probó la credencial: no contar
  como fallo de credencial ni reintentar en bucle.
- No parar/reiniciar/levantar nada: Dispatcharr/Jellyfin viejo/Sonarr-
  Radarr viejos quedan parados. No tocar configuraciones de CiverCode.
- Cero tarjetas de aprobación: nada de navegador a dominios nuevos ni
  conectores Gmail/Cloudflare; curl/mesh.py y archivos locales.
- `mesh.py`: salida a archivo + `timeout -k`, nunca `$(mesh.py …)`.
- Threadfin `health=unhealthy` con HTTP 200 en LAN/TS/público-login es
  🟡 (healthcheck), no 🔴: reportar ambas evidencias con hora MST.
- Semáforo: 🟢 medido vivo · 🟡 parcial/aviso · 🟠 pendiente/parada con
  medida · 🔴 falla real con log/evidencia. Toda cifra con hora MST.

## Verificación de referencia (2026-12-15 15:17–15:18 MST)

Threadfin/ErsatzTV/Tvheadend: LAN 200, Tailscale 200, API/health 200,
público sin auth 401 ×2, login Admin 200 (1 intento c/u, credencial leída
en HP One). ErsatzTV/Tvheadend healthy; Threadfin unhealthy 🟡 pese a 200.
Dispatcharr/Jellyfin viejo: puerto rechazado, contenedor exited 🟠.
Detalle: `~/workspace/.reports/verificacion-plataformas-2026-12-15/02-hp-tv.md`.
