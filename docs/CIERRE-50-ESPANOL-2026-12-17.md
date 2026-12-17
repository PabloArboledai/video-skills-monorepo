# Cierre / estado real 50 películas español — 2026-12-17 ~13:05 MST

Verificación solo lectura (agente vivo trabajando: puente HP One→Lenovo y
`pipeline-pd.log` activo 12:43–12:48 MST; no se paró nada, no se descargó
nada nuevo, no se tocaron archivos sin commitear ajenos:
`sources/fuentes.json`, `tools/crawler-archive.py`,
`tools/pipeline-50-espanol.py`).

## Conteo honesto

| Meta | Estado verificado |
|---|---|
| 50 películas español PD/CC en disco + play | 🔴 **9/50** con derechos PD/CC + audio español verificados título a título; faltan 41 |
| De esas 9, en `F:\Peliculas` Lenovo con sha256 verificado por puente | 🟡 **7/9** sync OK; 2 con carpeta presente pero error de hash en puente (reintento cron) |
| De esas 9, play 206 + audio es/spa en CiverPlay | 🟠 **0/9 confirmados aún** (`listos: 0` en evidencia 10:46 MST; escaneo Jellyfin `YA-EN-CURSO`, verificación play con timeout SSH) |
| Biblioteca CiverPlay total en disco | 167 carpetas en `F:\Peliculas` (Lenovo, verificado 12:56 MST) |
| Biblioteca con audio `spa` + play 206 (preexistente, no PD) | 🟢 ≥59 títulos verificados en vivo en una pasada (stream `Range` 206, 1024 B, pista `spa` en DB); la pasada se truncó en la salida, total exacto no afirmado |

La biblioteca familiar ya supera 50 con audio español y play, pero eso
**no** cierra la meta PD/CC descargable: son copias preexistentes sin
licencia de descarga verificada en este frente.

## Las 9 verificadas (Commons PD/CC, audio es verificado)

Fuente: HP One `~/civerplay-pipeline/titulos-verificados-pd.json` +
`evidencia-pd-20261217/TABLA-TIEMPOS.md` (generado 2026-12-17 10:46 MST,
`descargables 9/9`, `listos 0`, total medido 7.287,85 s).

| # | Título | Licencia | Bytes | Sync puente → F: | Play CiverPlay |
|---|---|---|---:|---|---|
| 1 | El adiós del unitario (1929) | PD-AR-Movie + PD-US-expired | 15.951.770 | ✅ 10:46 sha256 | pendiente escaneo |
| 2 | El Carro Nuevo (1976) | PD-CAGov + PD-US-no notice + PD-USGov | 58.373.347 | ✅ 10:54 sha256 | pendiente |
| 3 | Mosaico criollo (1929) | PD-AR-Movie + PD-US-expired | 332.097.768 | ✅ 11:02 sha256 | pendiente |
| 4 | 15M Excelente Revulsivo Importante (2012) | CC BY-SA 3.0 | 336.905.596 | ✅ 11:10 sha256 | pendiente |
| 5 | Estrellados (1930) | PD-US-expired | 460.507.621 | ✅ 11:20 sha256 | pendiente |
| 6 | Pasión Oriental (2017) | CC BY 3.0 | 582.050.613 | ⚠️ error hash 11:34; carpeta en F: | pendiente |
| 7 | Verbena Trágica (1938) | PD-US-not renewed (LoC) | 1.145.051.721 | ✅ 11:51 sha256 | pendiente |
| 8 | Misión H2O (2018) | PD-VenezuelaGov | 1.551.548.629 | ✅ 12:43 sha256 (tras error 12:10) | pendiente |
| 9 | El presidio (1930) | PD-US-expired | — | ⚠️ error hash 12:38; carpeta en F: | pendiente |

En HP One `~/civerplay-arr/movies` hay 13 carpetas: las 9 de arriba +
Night of the Living Dead (1968, inglés, NO LISTO español), Primer (2004)
y 2 de prueba de puente. No existe aún
`~/civerplay-pipeline/evidencia-50-espanol/` en HP One.

## Tiempos medidos (pipeline-50, corrida 10:46 MST)

- Total 9 títulos: **7.287,85 s** (~810 s/título en serie).
- Descarga: 0,0 s (ya descargadas de antes; velocidad de descarga **no**
  medida en esta corrida).
- Remux etiquetado spa: 0,13–27,88 s. Importar a `movies/`: 5,61–207,96 s.
- Puente HP One→Lenovo: **397–695 s por título** (cuello de botella,
  HP One load 22–32 en 2 núcleos durante la verificación).
- Espera play/escaneo: la fase play agotó reintentos sin confirmar
  (escaneo `YA-EN-CURSO`); El presidio: timeout SSH 300 s.
- Extrapolación honesta a 50 en serie al ritmo medido: ~11 h solo de
  pipeline, sin contar conseguir/verificar los 41 títulos que faltan.

## Candidatas descargables con derechos claros: 0 nuevas hoy

| Bolsa | N | Descargable PD/CC + audio es verificado |
|---|---:|---|
| Catálogo oficial ES (`catalogo-espanol-oficial.json`) | 1.791 (375 pelis) | **0**: `descargable=false` y licencia vacía en 1.791/1.791; streaming oficial, no descarga |
| Descubrir Archive (`descubrir-espanol.json`) | 50 | **0**: solo metadata `language=spa`, «pista no verificada»; licencias CC/PD declaradas por subidores en títulos comerciales (p. ej. Ant-Man, Pulp Fiction, Planet of the Apes 2024) = no creíbles, no se bajan |
| Inventario Archive (`catalogo-inventario.json`) | 149 | **0 verificadas en español**: 82 PD + 58 «verificar por título» + 9 marcas PD; mayoría Prelinger/feature_films en inglés, audio español sin verificar |

Siguiente paso real para llegar a 50: cosechar más títulos Commons
PD/CC con voz en español como las 9 (verificación título a título de
licencia + muestra de audio), 41 más; luego `pipeline-50-espanol.py
ejecutar` con puente y verificación play tras escaneo. Sin esa lista,
descargar sería bajar copias sin derechos claros o sin audio español
verificado (NO LISTO por regla de Rubén).

## Evidencia de esta verificación

- HP One 12:53–13:04 MST: hostname/load, 13 carpetas `movies/`,
  `TABLA-TIEMPOS.md`, `pipeline-pd.log` (sync OK ×7, errores hash ×2,
  escaneo `YA-EN-CURSO`), puente corriendo (flock + cron 5 min).
- Lenovo: `F:\Peliculas` = 167 carpetas; carpetas de las 9 presentes
  (muestra dir: unitario, presidio, Estrellados, Mosaico, Pasión
  Oriental, Verbena); pasada DB+stream: ≥59 películas con pista `spa`
  y play HTTP 206/1024 B. Reintentos de consulta DB a las 9 PD
  agotaron 110 s (mux/escaneo en curso): play de las 9 queda
  **sin confirmar**, no se afirma.
- Repo: docs `CATALOGO-ESPANOL-SELECCIONABLE-2026-12-17.md`,
  `COSECHA-CATALOGOS-ESPANOL-2026-12-17.md`,
  `INVENTARIO-HECHO-NO-HECHO-2026-12-17.md` coinciden: 50 en disco
  pendiente, descargables oficiales 0.
