# Seerr lento — medición y optimización 2026-12-15 23:05 MST

Rubén: home con spinner, muy lento. HP One: 2 núcleos, load 24,5–49,8
(capturas chrome-headless de otros agentes + gemelo). Seerr competía
sin prioridad contra todo.

## Antes (23:06–23:08 MST, desde HP One)

| Ruta | Tiempos |
|---|---|
| local `/login` | 19,18 s, timeout 30 s, 20,24 s |
| local `/api/v1/status` | 5,21 / 9,42 / 2,43 s |
| público `/login` | 25,88 s |

## Optimización inmediata aplicada

`docker update --cpu-shares 8192 civerplay-seerr` (reversible:
`--cpu-shares 1024`). Persistido en `tools/jellyseerr-watchdog.sh`:
cada corrida verifica y repone 8192. Watchdog desplegado en HP One
con respaldo `.bak-20261215-2312`, corrida verde local=200 público=200.

## Después (23:11–23:18 MST, load 25,9–49,8)

| Ruta | Tiempos |
|---|---|
| local `/login` | 1,06 / 1,77 / 1,24 s |
| local `/api/v1/status` | 0,09 / 0,06 / 0,09 s |
| público `/login` | 2,78 / 1,85 / 1,36 s; luego 2,74/2,85/8,17/2,30/3,14 s |
| API discover trending/movies/tv | 1,28 / 0,19 / 0,27 s |
| API solicitudes | 0,36 s |

Honesto: bajo picos de load ~50 hubo un 502 público y home desktop
tardó 20,14 s en cargar completo (captura `home-desktop.png`, aún
spinner al capturar). HP One sigue siendo el cuello.

## Solución durable en curso: Seerr nativo en Lenovo

Lenovo Ryzen 3 PRO 5350G 4 núcleos, Node 24, F: 572 GB libres.
Docker Desktop no corre (WSL2 sin virtualización habilitada), así que
build nativo desde fuente oficial v3.5.2 con
`tools/seerr-lenovo-build.ps1`, tarea `CiverPlaySeerrBuild`,
log `F:\civerplay-seerr\build.log`. Config copiada de HP One
(sha256 verificado, fuera del repo). Al terminar: correr en Lenovo
:5055, medir p50, conmutar ingress cloudflared
`jellyseerr-hp.inea.mx` → `192.168.1.86:5055` (reversible, HP One
queda de respaldo sin parar).
