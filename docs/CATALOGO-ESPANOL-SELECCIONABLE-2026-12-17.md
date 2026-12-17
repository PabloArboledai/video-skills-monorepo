# Catálogo español seleccionable — 2026-12-17

- Fusionados en Descubrir (`/descubrir`, `/api/descubrir`): 1.791 títulos
  oficiales ES (375 películas + 1.416 series) + 50 previos = **1.841
  seleccionables**, cada uno con botón «▶ Reproducir en fuente oficial».
- Descargables a disco local: **0**. Ningún título del catálogo oficial
  trae licencia de descarga verificada (`descargable=false`, `licencia`
  vacía en 1.791/1.791): son streaming oficial. Bajarlos a F:/I: sin
  derechos de descarga no se hace; se reproducen en el enlace oficial.
- Solicitar en Seerr sigue solo con derechos + pista de audio español
  verificados; Seerr muestra el subconjunto resuelto en TMDB.
- Audio: evidencia documental de ficha oficial en español; pista no
  reproducida título por título, por eso NO LISTO para disco.

## Despliegue verificado 2026-12-17 ~02:35 MST
- HP One: respaldo `.bak-20261217-catalogoes`, archivos con sha256 igual
  al repo, servicios Fuentes :18798 y filtro Seerr :5056 reiniciados 200.
- Público desde Lenovo: `/api/descubrir` total 1.841
  (375 películas + 1.416 series + 50 sin clasificar),
  seleccionables 1.841, descargables a disco 0.
- Captura: `docs/evidencia-fuentes-2026-12-16/descubrir-series-1841.png`
  (300 tarjetas por página, filtro series).
- Sync Seerr lanzado en HP One (`seerr-sync-20261217.log`): resuelve
  título a título contra TMDB; Seerr mostrará el subconjunto resuelto.
