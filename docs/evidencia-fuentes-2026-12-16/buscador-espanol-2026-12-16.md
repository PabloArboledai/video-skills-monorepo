# Frente 1 — Buscador español Fuentes/Indexers (2026-12-16 noche MST)

## En vivo (antes del despliegue de este cambio)
- `https://fuentes-hp.inea.mx/` 200 (crawl 2026-12-17 05:10 UTC): tabla
  agrupada por dominio raíz, conteo honesto visible.
- `https://fuentes-hp.inea.mx/descubrir` 200 (05:11 UTC): «Descubrir en
  español (50 disponibles)», tabla (sin tarjetas ni filtros; búsqueda
  en textarea). Todos: «audio metadata es, pista sin verificar · NO LISTO».
- `GET /api/estado` (05:12 UTC): fuentes_unicas=614, rutas_total=739,
  activas_unicas=608.
- `GET /api/tests` (05:14 UTC): ok=true, 10/10; fuentes_unicas=619,
  rutas_total=744, activas=736, inventario=149. Los conteos suben entre
  lecturas porque otros frentes agregan fuentes en paralelo; no es un
  número fijo.
- Capturas previas en esta carpeta (desktop/móvil, API, Swagger,
  agrupadas); no hay captura de /descubrir ni herramienta de captura en
  esta VM: capturar tras desplegar (desktop+móvil).

## Hallazgo honesto (derechos/audio)
El catálogo de 50 títulos es 1 sola fuente única (Internet Archive),
35 con año y 15 sin año. La licencia CC/PD declarada por quien subió
cada ítem NO prueba derechos: hay películas comerciales recientes de
terceros con licencia declarada dudosa. `language=spa` tampoco prueba
la pista de audio. Por eso ningún título está LISTO y «Solicitar» no
debe habilitarse hasta verificar derechos + pista en español título a
título. Sin audio en español verificado, nada se marca listo.

## Implementado en repo (pendiente despliegue HP One)
- Buscador `type=search`, sin acentos y por tokens («pelicula» → 9).
- Filtros: década (años con dato), estado (todos/listos/pendientes);
  API además `fuente=`.
- Tarjetas responsive (grid) con año, fuente, audio, licencia, badge
  LISTO/NO LISTO y motivo.
- Botón «Solicitar en Seerr» solo si `derechos_verificados` y
  `audio_pista_verificada`; si no, deshabilitado «Solicitar (pendiente
  verificar)». Hoy: 0 habilitados / 50 pendientes.
- `/api/descubrir` devuelve `resumen` honesto (total, mostrados,
  fuentes_unicas, listos, pendientes, solicitar_habilitado, con/sin año).
- Cosecha futura (`tools/descubrir-espanol.py`) nace con ambos
  verificados en False.

## Evidencia local E2E (servidor repo, puerto 18798)
```
200 /descubrir                     tarjetas=50
200 /descubrir?q=pelicula          tarjetas=9
200 /descubrir?decada=1930         tarjetas=5
200 /descubrir?estado=listos       tarjetas=0
200 /api/descubrir?q=frankenstein  mostrados=3 fuentes_unicas=1 listos=0
200 /api/descubrir                 total=50 mostrados=50 fuentes_unicas=1
                                   listos=0 pendientes=50 con_ano=35 sin_ano=15
python3 tools/test-descubrir-espanol.py  -> 13/13 VERDE
bash ci-local.sh                         -> VERDE (91 py, 27 sh, 42 skills,
                                            MCP 4/4, secretos OK)
```

## Siguiente paso (dueño despliegue HP One, sin pisar otros frentes)
Desplegar `tools/fuentes-legitimas-caja.py` a HP One
`~/civerplay-fuentes/` con respaldo, verificar público
`/descubrir`, `/api/descubrir`, `/api/tests` ×5 y capturar
desktop+móvil. Reversible: restaurar respaldo.
