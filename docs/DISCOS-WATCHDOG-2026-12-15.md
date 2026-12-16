# Discos Lenovo — detección automática siempre

Orden Rubén 2026-12-15 23:53 MST: todos los discos bien conectados, detectarse automáticamente siempre incluso si reinicia el servidor.

## Medido 23:54 MST en Lenovo

| Letra | Etiqueta | Tamaño | Libre | Salud | Ruta |
|---|---|---|---|---|---|
| F: | MEDIA-1TB | 931,5 GB | 531,5 GB | Healthy | `F:\Peliculas` existe |
| I: | SERIES-4TB | 3.726 GB | 3.476,3 GB | Healthy | `I:\Series` existe |
| C: | SISTEMA | 118,4 GB | 30,8 GB | Healthy | sistema |
| D: | DATOS | 465,7 GB | 179 GB | Healthy | datos |
| E: | XBOX360 | 7,2 GB | 6,1 GB | Healthy | — |

Ambos discos de biblioteca son USB y estaban Online. La ausencia de I: en la medición anterior fue transitoria (letra/volumen no montado en ese instante bajo carga); al reverificar estaba presente y sano.

## Watchdog instalado

- Script: `tools/discos-watchdog.ps1` → Lenovo `C:\Users\Usuario\civerplay-discos\discos-watchdog.ps1`
- Tarea programada `CiverPlayDiscosWatchdog`: al iniciar sesión + cada 5 minutos.
- Detecta por etiqueta (MEDIA-1TB/SERIES-4TB), reasigna letra F:/I: si cambió y está libre, verifica rutas y CiverPlay HTTP, log en `discos-watchdog.log`.
- Reversión: borrar la tarea `CiverPlayDiscosWatchdog`.
- Prueba en vivo 23:55 MST: F: e I: existe=True Healthy, CiverPlay HTTP 200.
