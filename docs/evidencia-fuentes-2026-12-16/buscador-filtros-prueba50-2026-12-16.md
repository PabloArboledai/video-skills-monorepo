# Buscador español latino — filtros tipo/fuente/audio + prueba 50 (2026-12-16 noche MST)

## Implementado (tools/fuentes-legitimas-caja.py)
- Filtro `tipo=pelicula|serie|sin-clasificar` (UI + API): solo de campo
  explícito tipo/type/mediatype; sin campo = sin-clasificar, no se inventa.
- Filtro `fuente=` también en UI (select con fuentes del catálogo).
- Audio dialecto `audio=latino|castellano|generico|sin-verificar` (UI + API),
  ranking latino > castellano > generico > sin-verificar. Sin
  `audio_pista_verificada` el dialecto efectivo es sin-verificar aunque la
  metadata declare otro; subtítulos nunca cuentan como audio; sin pista en
  español verificada sigue NO LISTO y Solicitar deshabilitado.
- `/api/disponibilidad`: búsqueda sin acentos por tokens + resumen honesto
  (listos/pendientes/fuentes_unicas/por_tipo/por_audio_dialecto).
- OpenAPI con parámetros formales de /api/descubrir y /api/disponibilidad.
- Sync al agregar fuentes: `registrar_sync()` en auto-sanar, agregar y
  acciones admin; estado en `/api/sync`.

## Pruebas
- `python3 tools/test-descubrir-espanol.py` → 33/33 VERDE (antes 13/13).
- `bash ci-local.sh` → VERDE exit 0.
- Prueba 50 películas título por título (script reproducible en
  `~/workspace/buscador-espanol-latino-2026-12-16/prueba50/`): 50/50
  encontrados por el buscador sin acentos, 0 LISTO / 50 NO LISTO (derechos
  sin verificar + pista de audio sin verificar), 1 fuente única
  (Internet Archive) / 50 rutas, 35 con año / 15 sin año, audio metadata
  language=spa 50/50, pista verificada 0/50, derechos verificados 0/50.
- Consultas: película=9, pelicula=9, frank=3, inexistente=0, década 1930=5.
- Catálogo real: por_tipo {pelicula:0, serie:0, sin-clasificar:50},
  por_audio_dialecto {latino:0, castellano:0, generico:0, sin-verificar:50}.
  Honesto: el JSON no trae tipo por ítem ni pista verificada; cuando la
  cosecha traiga esos campos, los filtros devuelven resultados sin tocar
  código.

## Vivo HP One (antes de desplegar esta versión, 22:24 MST)
- c0513a5 ya desplegado por otro frente: sha vivo = sha repo, proceso
  `servir --puerto 18798` pid 695319, watchdog cron 2 min, sin systemd.
- /descubrir local 200 con 50 tarjetas; /api/estado 675 únicas/819 rutas/
  666 activas únicas; /api/descubrir 50 mostrados, 1 fuente única, 0
  listos; /api/tests ok=true.
- Lentitud severa por load 14–17 (auto-sanar corriendo): peticiones de
  filtros tardaron hasta 41 s; verificar de a una con timeout ≥120 s.
- Egress de la VM a fuentes-hp.inea.mx da timeout 000: limitación de ruta,
  no caída del sitio.
