# Monitor pipeline — cierre/verificación 2026-12-17 (12:54–12:55 MST)

Verificación en vivo, solo lectura, sin parar nada y sin tocar
CiverCode ni archivos sin commitear ajenos. Código revisado:
`tools/pipeline-monitor.py` (616 líneas) + `docs/PIPELINE-MONITOR.md`,
commits bea8732 → bce4846 → 4002a79 → df1c123 → 4b1cefe (v5). En HP One
corre ese mismo 4b1cefe desde clon GitHub
`~/civerplay-pipeline-monitor/repo`, árbol limpio.

## 🟢 Dashboard/API/cron en HP One (doble lectura 12:54 y 12:55 MST)

| Chequeo | Lectura 1 (12:54) | Lectura 2 (12:55) |
|---|---|---|
| Proceso | PID 1519521 desde 12:12, `servir --puerto 18794 --intervalo 20` | mismo PID |
| Puertos | 127.0.0.1:18794 + 192.168.1.134:18794 LISTEN | igual |
| Cron watchdog | `*/2` + `@reboot` (`pipeline-monitor-watchdog`) | igual |
| GET `/salud`, `/`, `/api/docs`, `/api/pipeline/historico`, LAN `/salud` | 200 (4–12 ms) | 200 (4–11 ms) |
| GET `/api/pipeline` | 200, 18.289 B, 6 ms | 200, 18.290 B, 9 ms |
| Sondeo interno | 1,50 s, generado 12:54:07 MST | 1,38 s, generado 12:55:13 MST |
| Títulos / cola / en CiverPlay | 35 / 0 / 1 | 35 / 0 / 1 |
| Estado persistente | `estado.json`+`ultimo.json` 12:54:09, `eventos.jsonl` 58 líneas | mtime 12:55:14 |
| Load HP One | 24,2/25,4/31,6 | 27,0/26,1/31,4 (saturada, monitor ligero igual) |
| `--selftest` en HP One | OK | OK |

Avance real vs evidencia 12:12 MST (34 títulos): entró 1 solicitado
nuevo (tv:344626, Seerr createdAt 12:39 MST) → 35. Pasos ahora:
31 en Radarr/Sonarr, 2 en puente, 1 en CiverPlay, 1 solicitado.

## 🟢 Fuentes Seerr / Fuentes / CiverPlay (ambas lecturas HTTP 200)

Seerr 283–330 ms · Radarr 267–318 ms (9) + cola 0 + historial ·
Sonarr 504–512 ms (25) + cola 0 + historial · qBittorrent 18–52 ms
(2 torrents fuera de cola arr) · Fuentes (:18798/robots.txt) 8–11 ms ·
CiverPlay Lenovo 6–9 ms (versión 12.4.0) · puente: manifiesto 16
archivos, última línea 12:43:13 MST `escaneo Jellyfin rc=0
['YA-EN-CURSO']` (antes 12:10 `errores=1`; ya no es la última).

## Tiempos por paso (medianas reales del API, con n)

| Tramo | Mediana | n | min–max |
|---|---:|---:|---|
| solicitado→en_arr | 9 s | 13 | 2–1.073 s |
| en_arr→descargando | 40 s | 1 | — |
| descargando→descargado | 1.053 s (17,6 min) | 1 (Primer) | — |
| descargado→importado | 0 s | 1 | — |
| importado→puente | sin histórico limpio | 0 | marcas preexistentes excluidas a propósito |
| puente→en_civerplay | sin histórico limpio | 0 | idem |

Total real ejemplo: La noche de los muertos vivientes
solicitado→en_civerplay 149.528 s (41,5 h, incluye espera). Sin cola
activa no hay ETA en vivo; ETA total sigue `null` honesto hasta que un
título nuevo atraviese importado→puente→en_civerplay con el monitor
vivo. No inventar: correcto como está.

## 🟡/🔴 Atorón: el monitor lo muestra, pero no alertaba

- 31 títulos en Radarr/Sonarr sin cola: edades en el paso 3,4–160 h
  (19 series ~158 h desde 11 dic; Chernobyl 160 h). Es atorón del
  pipeline de descargas (otro frente), no del monitor.
- 1 solicitado nuevo con ~16 min sin pasar a en_arr a las 12:55
  (mediana 9 s, máx histórico 1.073 s): vigilar, aún bajo el máx.
- 2 en puente con edad 1,2 h desde 1ª observación (cota superior,
  no duración real).
- Hueco: `pipeline-monitor.py` no tenía ninguna alerta de atorón
  (solo watchdog de proceso por cron).

### Arreglo seguro aplicado (archivo nuevo, sin commitear, sin desplegar)

`tools/pipeline-alertas-atoron.py` (nuevo, solo lectura): consume
`/api/pipeline` o un JSON, agrupa por paso, umbrales solicitado
>30 min 🟡, en_arr >6 h 🟡/>24 h 🔴, descargando >6 h 🟡,
importado >2 h 🟡, puente >6 h 🟡, fuente http≠200 🔴, sondeo
>5 min 🔴; salida 0/1/2 para cron. Probado: `--selftest` OK y contra
la evidencia 12:12 dio `🔴 en_arr: 29 título(s)… Chernobyl (160 h)…`
(+ sondeo viejo, esperado en JSON guardado). NO se tocó el servicio
vivo ni se desplegó a HP One: integrarlo (cron en HP One o dentro del
monitor) lo hace el dueño del frente tras commit, porque HP One corre
desde clon GitHub. Reversión: borrar el archivo nuevo.

## No tocado

Sin commitear ajenos en este checkout (main): `sources/fuentes.json`,
`tools/crawler-archive.py`, `tools/pipeline-50-espanol.py` — intactos.
Nada parado/reiniciado; sonda remota solo GET + lectura de
proceso/cron/estado. Evidencia de esta verificación:
`~/workspace/monitor-cierre-2026-12-17/evidencia/sonda-hp-1.txt` y
`sonda-hp-2.txt` (VM), informe previo en
`~/workspace/pipeline-monitor-2026-12-17/INFORME.md`.

## 🟠 Pendientes con medida (sin alarma)

1. Histórico limpio importado→puente y puente→en_civerplay: se llena
   solo con el primer título nuevo que complete el recorrido.
2. Desatorar los 31 en_arr sin cola: frente de descargas/Fuentes,
   el monitor ya da la lista y edades por título en el dashboard LAN
   `http://192.168.1.134:18794/`.
3. Integrar alertas de atorón tras commit (checker listo arriba) y,
   si Rubén quiere, dominio público con login para el dashboard
   (hoy solo LAN/localhost, no se expuso a escondidas).
