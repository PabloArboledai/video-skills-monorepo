---
name: plataformas-hp-arr
description: "Verificar en vivo las plataformas *arr + qBittorrent de HP One (Prowlarr, Sonarr, Radarr, qBittorrent, Lidarr/Bazarr paradas y ausentes): HTTPS *-hp.inea.mx, LAN 192.168.1.134, Tailscale 100.104.166.73, API/health y credencial Admin con máximo 1 intento, sin imprimir secretos. Use cuando se pida probar plataformas/credenciales de HP One o antes de reportar que funcionan."
---

# Plataformas HP One — *arr + qBittorrent

## Alcance (7 filas del inventario)
Vivas: Prowlarr :9696, Sonarr :8989, Radarr :7878, qBittorrent :8080.
Paradas (no levantar sin orden + CPU libre): Lidarr :8686, Bazarr :6767.
Ausentes: Readarr, Whisparr, Deluge, Transmission, SABnzbd, NZBGet,
Jellyseerr, Jackett, FlareSolverr, Tautulli, Tdarr, FileFlows, Ombi.
Fuente: `~/workspace/your_files/TABLA-PLATAFORMAS-HP-LENOVO.md` y
`~/workspace/kaggle-models-monorepo-hotfix/ops/inventory/plataformas.json`.

## Accesos y credencial (solo rutas, nunca valores)
- Usuario único `Admin`. LAN 192.168.1.0/24 + Tailscale 100.64.0.0/10
  sin contraseña; público `*-hp.inea.mx` con login Admin.
- Credencial: bóveda sops `secrets/secrets.enc.yaml`
  `[plataformas_hp_admin]`, VM `~/.config/plataformas-hp/credenciales.txt`
  (600) y espejo HP `~/.config/plataformas-hp/credenciales.txt` (600).
- API keys *arr: HP `/home/miguel/civerplay-arr/config/<app>/config.xml`
  (solo ruta; API sin clave responde 401, qBittorrent 403: es el gate).
- Contenedores `civerplay-{prowlarr,sonarr,radarr,qbittorrent}`;
  config en `/home/miguel/civerplay-arr/config/<app>`.

## Tool solo-lectura
`check_hp_arr.py` (junto a esta skill). Nunca imprime clave ni cookies:
solo HTTP, tiempos, presencia de cookie y `login_ok`.
```bash
python3 check_hp_arr.py --json salida.json --md salida.md   # sin login
python3 check_hp_arr.py --login-via-hp --json salida.json --md salida.md
```
- `--login-via-hp` es la vía preferida: 1 intento por plataforma viva
  ejecutado EN HP One por el master mux compartido
  (`ssh -o ControlPath=~/.ssh/mux/hp-one miguel@100.104.166.73`),
  leyendo la clave del espejo 600 en HP; la clave nunca sale de HP.
- `--login` desde la VM (SOCKS 127.0.0.1:1080) solo si el egress vive:
  verificar antes con control `https://example.com/`; un 000 también
  en el control = egress muerto, NO caída de la plataforma.
- Éxito login: *arr 302 + cookie + `Location: /`; qBittorrent
  200 `Ok.`+SID o 204+SID (versión nueva). Máximo 1 intento por
  plataforma: qBittorrent banea por intentos fallidos.

## Interpretación
- HTTPS sin sesión: *arr 302 → `/login`, qBittorrent 200 (login).
- LAN/Tailscale/localhost: 200 sin contraseña (diseño ordenado).
- API/health sin clave: 401 (*arr) / 403 (qBittorrent) = gate vivo.
- Paradas/ausentes: confirmar por `docker ps -a` + `ss -tln` en HP y
  curl local 000; no levantar con load alto de HP One (E1-1500).
- Desde la VM, LAN/TS directo puede dar 000 por ruta/sandbox: no es
  veredicto; la evidencia válida es mux HP + HTTPS desde HP.

## Reglas
Cero tarjetas de aprobación, sin navegador a dominios nuevos, no
parar/reiniciar/levantar nada, no tocar CiverCode, nada en `/tmp`,
secretos solo por ruta, semáforo con medida en todo lo no-verde.
Verificación de referencia: 2026-12-15 15:18 MST, reporte
`~/workspace/.reports/verificacion-plataformas-2026-12-15/01-hp-arr.md`.
