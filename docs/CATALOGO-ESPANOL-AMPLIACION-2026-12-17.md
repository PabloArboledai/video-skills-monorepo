# Ampliación catálogo español Seerr — 2026-12-17

Capturas de Rubén 01:32 MST: Seerr con pocas películas viejas y
Series «Sin resultados». Causa medida: inventario 149, candidatos
50 `feature_films`, disponibles 40, series 0, audio español 0/40.

## Antes → después (medido en HP One, `seerr-disponibles.json`)

| | Antes 01:34 MST | Después 12:49 MST |
|---|---:|---:|
| Inventario | 149 | 2.086 |
| Candidatos | 50 | 1.889 |
| Disponibles en Seerr | 40 | **789** |
| Películas | 40 | **387** |
| Series | 0 | **402** |
| Con audio en español | 0 | **709** |
| Sin resolver en TMDB | 8 | 1.095 (honesto, no se muestran) |

Fuentes principales en disponibles: RTVCPlay/Señal Colombia 250,
RTVE Play 230, Internet Archive 80, Telemadrid 42, Aragón TV 36,
Canal Sur 34, TVN Chile 27, Canal Once México 22. Catálogo oficial
en repo: `sources/catalogo-espanol-oficial.json` 1.791 títulos
(375 películas / 1.416 series), audio español con evidencia por
título; streaming oficial no equivale a descargable.

## Investigación de este frente

- España oficial: 1.064 ítems verificados (RTVE Play 433 series +
  600 películas, PLATFO Filmo 31) vía APIs públicas sin login.
  Caveat: RTVE reproducir pide registro gratuito y parte del cine
  tiene geolocalización España/expiración; PLATFO Filmo acceso
  público mundial con registro gratuito al reproducir.
- Archive.org español: solo 17 ítems con licencia+audio español
  verificables (documentales/entrevistas, 1 serie); 0 largometrajes
  de ficción verificables. El cine comercial en español ahí trae
  Public Domain Mark falso de terceros: excluido.
- LatAm: investigador cayó por reinicio del daemon; quedó
  `latam.json` parcial con 8 ítems. El catálogo integrado por el
  ecosistema ya incluye RTVCPlay, Canal Once, TVN, TV Perú, etc.

## Cambios de código de este frente

- `tools/seerr-filtro.py`: fusiona `catalogo-espanol-oficial.json`,
  series `tipo=serie`, audio español desde el ítem con evidencia,
  sync al cambiar el catálogo (integrado y desplegado en HP One).
- `tools/crawler-archive.py`: agrega colección `classic_tv`
  (tipo serie) y 300 filas por defecto; antes series nunca entraban
  al inventario. Pendiente desplegar en HP One y correr cosecha.
- `tools/catalogo-espanol-fusionar.py`: fusión deduplicada con
  rechazo de ítems sin audio español/evidencia.

## Estado vivo al cierre

- Proxy filtro estaba caído (sin listener :5056); revivido con el
  comando del watchdog: `/filtro-salud` ok disponibles=789,
  login público https://jellyseerr-hp.inea.mx/login 200.
- HP One load ~35 al medir: respuestas lentas posibles.
- Descarga/importación/play: solo con derechos claros por título;
  el streaming oficial se muestra como disponible en su fuente,
  no se descarga. Sin audio español verificado = NO LISTO.
