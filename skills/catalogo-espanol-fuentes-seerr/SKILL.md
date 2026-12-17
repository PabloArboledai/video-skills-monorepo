---
name: catalogo-espanol-fuentes-seerr
description: Cosechar, normalizar, sincronizar y verificar el catálogo en español de Fuentes/Indexers y Seerr sin cochinadas - conteo honesto por dominio raíz, audio en español obligatorio, descargable solo con licencia verificada, sync y evidencia E2E. Use cuando haya que ampliar catálogo, cosechar fuentes, sincronizar Seerr/Fuentes o verificar títulos en español.
---

# Catálogo español Fuentes/Seerr — procedimiento obligatorio

Runbook completo: `docs/RUNBOOK-CATALOGO-ESPANOL-FUENTES-SEERR.md`.
Todo agente que toque este frente sigue este orden. Saltarse un paso =
cochinada: no se reporta como hecho.

## Reglas duras (no negociables)

1. **Conteo honesto**: fuente única = dominio raíz registrable. Rutas y
   subcolecciones del mismo dominio se cuentan aparte, nunca como fuentes.
   Cada cifra lleva fecha, fuente y definición en la misma fila.
2. **Audio en español obligatorio** para marcar un título LISTO.
   Subtítulos en español NO sustituyen audio. Sin pista de audio español
   verificada (reproducida/ffprobe, no solo ficha) = NO LISTO.
3. **Descargable solo con licencia/derechos de descarga verificados** y
   enlace directo oficial. Streaming oficial sin licencia de descarga =
   `descargable=false`, no se baja a disco ni se ofrece reproducción externa a la familia. Nunca indexers de copias no autorizadas ni elusión DRM;
   Byparr/FlareSolverr no se instalan para ese fin.
4. **Sin limitaciones inventadas**: nada de listas blancas ni bloqueos que
   Rubén no pidió. Si una limitación es indispensable, se avisa antes,
   claro y en una línea.
5. **Respetar el trabajo de Rubén**: no borrar/desactivar configuraciones,
   indexers ni plataformas que él puso manualmente. Pruebas con respaldo
   y reversión; dejar todo como estaba o mejor. No tocar CiverCode.
6. **Nada en `/tmp`**: todo a carpetas persistentes de `~/workspace/`.
   Credenciales solo por ruta (600), nunca valores en repo/chat/reportes.
7. **Nunca parar lo que corre**; el método nuevo solo a lo pendiente.
   Todo cambio reversible, con respaldo previo anotado.
8. **GitHub antes de lanzar**: commit + push con recibo verificado
   (`git ls-remote origin main` == HEAD local) antes de desplegar;
   en el destino se clona/pull desde GitHub, nunca archivos sueltos.
9. **Evidencia real**: nada se afirma sin curl/log/captura/conversación
   en vivo. Una lectura interna buena no prueba acceso real: verificar
   como usuario desde fuera, varias lecturas seguidas. Las capturas de
   Rubén mandan sobre cualquier lectura interna.
10. **Fuentes = backend solo**: familia solo Seerr/CiverPlay; Descubrir/externos en admin oculto, sin botón externo.
11. **Nombre simple**: «Fuentes / Indexers». Nada de «fuentes legítimas»
    en UI ni en nombres visibles.

## Procedimiento (resumen; detalle en el runbook)

1. Leer `~/MEMORY.md`, `~/SOUL.md`, `~/IDENTITY.md`, `~/AGENTS.md` y
   las notas del frente antes de actuar.
2. Medir estado ANTES (conteos vivos `/api/tests`, `/api/estado`, Seerr
   descubrir películas/series) y anotarlo con hora.
3. Cosechar catálogos oficiales (TV pública hispana, cinematecas,
   archivos, streaming gratis legal), no solo archive.org.
4. Normalizar a `sources/catalogo-espanol-oficial.json` con
   `tools/cosecha-espanol-normalizar.py`: título, año, tipo, fuente,
   URL oficial, `audio_espanol`, `audio_evidencia`, `licencia`,
   `descargable`.
5. Verificar con `tools/catalogo-espanol-verificar.py` (conteo honesto,
   duplicados, descargable sin licencia = fallo).
6. CI local verde (`bash ci-local.sh`), commit solo de tus archivos,
   push con recibo. No pisar cambios sin commitear de otros frentes.
7. Desplegar en HP One por pull desde GitHub, respaldo previo, correr
   sync de Seerr/Fuentes, verificar conteo DESPUÉS en vivo + capturas
   desktop/móvil. Si el sync no corre, decirlo: no afirmar conteo vivo.
8. Reportar con semáforo y tabla antes/después; lo no verde lleva
   medida y solución. Sin maquillar: 0 listos se dice 0 listos.

## Piezas

- Sitio: https://fuentes-hp.inea.mx (HP One :18798), API/Swagger
  `/api/docs`, pruebas `/api/tests`, descubrir `/descubrir`.
- Seerr: https://jellyseerr-hp.inea.mx (login local `capturas`, misma
  contraseña plataformas solo por ruta). Filtro: solo disponibles.
- Indexer agregador «Fuentes / Indexers» en Prowlarr → Radarr/Sonarr.
- Tools: `tools/cosecha-espanol-normalizar.py`,
  `tools/catalogo-espanol-verificar.py`, `tools/seerr-filtro.py`,
  `tools/descubrir-espanol.py`, `tools/espanol-primero.py`.
- MCP: `mcp-servers/catalogo-espanol/server.py` (resumen, buscar,
  verificar; solo lectura, sin red).
