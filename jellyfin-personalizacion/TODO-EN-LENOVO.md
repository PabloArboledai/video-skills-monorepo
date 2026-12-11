# Todo en la Lenovo — rutas del frente personalización/capturas

Orden de Rubén 2026-12-11 10:49 MST: clonar todo de todo, todo en la
Lenovo, subido al monorepo. Estado medido en vivo.

## Discos Lenovo (medido 2026-12-11 ~11:13 MST)

| Disco | Libre | Total | Nota |
|---|---|---|---|
| C: | 8.3 GB | 127.1 GB | sistema |
| D: | 0.2 GB | 500 GB | Jellyfin/media — lleno, no tocar |
| E: | 6.6 GB | 7.8 GB | |
| F: (MEDIA-1TB) | 837.8 GB | 1000.2 GB | destino de clones |
| H: | — | — | no disponible en la medición |

## Rutas

- **Monorepo:** `C:\Users\Usuario\video-skills-monorepo` (clon de
  GitHub PabloArboledai/video-skills-monorepo; se despliega con pull).
  Contiene base de personalización (251 entradas), sistema de
  capturas, enciclopedia, skills, tutoriales y docs.
- **Clones completos del catálogo:** `F:\civerplay-catalogo\clones\<id>`
  — **240/240 repos clonados con historial completo** el 2026-12-11
  (~11:14–12:00 MST), **11.88 GB** en total, 216 con licencia leída
  del clon. F: pasó de 837.8 a 819.9 GB libres. Los más grandes:
  plekt 1,538 MB, CoverMaker 686 MB, Apps2Samsung 571 MB,
  TitleCardMaker 495 MB, JellyfinEasyMetadataManager 458 MB.
  Inventario: `F:\civerplay-catalogo\clones\inventario-clones.json`
  (origen, commit, licencia, tamaño, fecha por repo). Copia del
  inventario en el monorepo: `jellyfin-personalizacion/inventario-clones.json`.
- **Evidencia de capturas:** `C:\Users\Usuario\video-skills-monorepo\jellyfin-capturas\evidencia\`
  (PNG completos en Lenovo; manifiestos y muestras en el monorepo).
- **Jellyfin/CiverPlay:** `http://127.0.0.1:8096` en la propia Lenovo
  (12.4.0). Playwright 1.62 + Chromium en
  `D:\Users\Usuario\BrowserLab\Hablame\ms-playwright`.

## Consumo inmediato y actualización (orden 11:31 MST)

- **Servidor local del catálogo:** `http://127.0.0.1:18797` en Lenovo
  (tarea programada `CiverPlayCatalogo`, arranca al iniciar sesión,
  solo lectura). Página índice + API: `/api/estado`, `/api/resumen`,
  `/api/buscar?q=`, `/api/entrada/<id>`, `/api/css/<id>`, `/tabla`,
  `/enciclopedia`. Verificado en vivo 2026-12-11 12:03 MST.
- **Actualizar todo con un comando** (en Lenovo):
  `python jellyfin-personalizacion\actualizar-todo.py --push`
  Hace pull del monorepo, pull de los 240 clones, re-descarga fuentes
  awesome-jellyfin, regenera base/tabla/enciclopedia, escribe
  `estado.json` (fecha, commit, conteos, qué cambió) y con `--push`
  commitea y pushea con recibo. `--capturas` re-captura pantallas
  públicas. Si hay divergencia, reporta en vez de sobrescribir.
- **Doble copia siempre:** GitHub canónico con recibo + clon completo
  en Lenovo listo para consumir sin internet. Si Lenovo muere, se
  relanza desde GitHub; si GitHub no responde, Lenovo sigue sirviendo.

## Reglas

- GitHub antes de lanzar: commit + push con recibo; en Lenovo pull.
- Clones: reanudable (`clonar-todo.py` salta los ya clonados, reintenta
  fallos). Guarda de disco: para si F: baja de 20 GB libres.
- Lo versionable sube al monorepo; los clones completos viven en F:
  (licencias variadas, tamaño) con puntero exacto en el inventario.
- Nada en D: (lleno) ni en temporales.
