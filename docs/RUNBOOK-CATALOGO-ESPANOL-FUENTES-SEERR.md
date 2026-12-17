# Runbook — Catálogo español Fuentes/Indexers + Seerr

Orden de Rubén 2026-12-17 02:24 MST: documentar el procedimiento para
que todos los agentes lo usen igual siempre y no hagan cochinadas.
Skill: `skills/catalogo-espanol-fuentes-seerr/SKILL.md` (sincronizada a
`~/workspace/custom-skills/catalogo-espanol-fuentes-seerr/`).
Tool de verificación: `tools/catalogo-espanol-verificar.py`.
MCP solo lectura: `mcp-servers/catalogo-espanol/server.py`.

## 1. Qué es y dónde vive

| Pieza | Dónde | Para qué |
|---|---|---|
| Fuentes / Indexers | https://fuentes-hp.inea.mx (HP One :18798, watchdog 2 min) | Caja de fuentes, inventario, descubrir, API |
| API/Swagger | https://fuentes-hp.inea.mx/api/docs | Agentes/Manus sin acceso a servidores |
| Pruebas | https://fuentes-hp.inea.mx/api/tests | Salud + conteos honestos |
| Catálogo backend (admin oculto) | `/descubrir` sin enlace en UI familiar | Alimenta Seerr/CiverPlay; familia nunca entra ni reproduce externo |
| Seerr | https://jellyseerr-hp.inea.mx (HP One :5055) | Ventanilla familiar de pedidos |
| Indexer agregador | Prowlarr «Fuentes / Indexers» → Radarr/Sonarr | Una entrada = todo el catálogo |
| Catálogo ES | `sources/catalogo-espanol-oficial.json` | 1.791 títulos oficiales (375 películas + 1.416 series, 2026-12-17) |
| Discos | Lenovo `F:\Peliculas`, `I:\Series` | Biblioteca local CiverPlay |

Circuito: fuente → verificación activa → clasificación → crawler →
inventario → buscador/descubrir + filtro Seerr → pedido Seerr →
Radarr/Sonarr → Prowlarr/indexer agregador → importación → puente
sha256 a disco → escaneo → play CiverPlay con audio español verificado.

## 2. Reglas duras (anti-cochinadas)

1. **Conteo honesto**: fuente única = dominio raíz registrable
   (archive.org/details/x + /y = 1 fuente, 2 rutas; ojo sufijos dobles
   gob.mx, gov.au, org.uk…). Rutas/subcolecciones aparte. Cada cifra
   con fecha, fuente y definición. Prohibido inflar.
2. **Audio en español obligatorio** para LISTO. Subtítulos no sustituyen.
   Evidencia documental de ficha ≠ pista verificada: sin reproducción/
   ffprobe de la pista, NO LISTO para disco.
3. **Descargable solo con licencia/derechos de descarga verificados**
   + enlace directo oficial. Streaming oficial = `descargable=false`,
   sin botón externo en UI. No indexers de copias no
   autorizadas, no elusión DRM, no Byparr/FlareSolverr para eso.
4. **Sin limitaciones inventadas** (caso lista blanca 2026-12-16 que
   rechazó 59 fuentes de Manus: eliminada). Limitación indispensable =
   avisar antes, una línea.
5. **Respetar el trabajo de Rubén**: no borrar/desactivar su
   configuración manual; respaldo + reversión en cada prueba; dejar
   como estaba o mejor. No tocar CiverCode en ningún servidor.
6. **Nada en `/tmp`** ni temporales: carpetas persistentes. Credenciales
   solo por ruta 600; nunca valores en repo, chat, reportes ni capturas.
7. **Nunca parar/reiniciar/pivotar lo que corre**; método nuevo solo a
   lo pendiente. Todo cambio reversible con respaldo anotado.
8. **GitHub antes de lanzar**: CI verde → commit (solo tus archivos,
   no pisar trabajo sin commitear de otros frentes) → push → recibo
   `git ls-remote origin main` == HEAD local → desplegar por pull.
   Nunca `--force`, nunca URL con userinfo, escaneo de secretos en CI.
9. **Evidencia real o no se afirma**: curl/log/captura en vivo, varias
   lecturas externas seguidas, como usuario real. Capturas de Rubén
   mandan. Si el sync/despliegue no corrió, se dice pendiente.
10. **Fuentes = backend solo**: familia/amigos solo Seerr (pedir) y CiverPlay (ver). Descubrir/externos quedan en sección admin oculta sin enlace familiar; nada de «Reproducir en fuente oficial».
11. **Nombre simple** «Fuentes / Indexers» en todo lo visible.

## 3. Procedimiento paso a paso

### Paso 0 — Leer antes de actuar
`~/MEMORY.md`, `~/SOUL.md`, `~/IDENTITY.md`, `~/AGENTS.md` completos +
notas del frente (este runbook, `docs/COSECHA-CATALOGOS-ESPANOL-2026-12-17.md`,
`docs/ESPANOL-PRIMERO-2026-12-16.md`, `docs/FILTRO-SEERR-SOLO-DISPONIBLES-2026-12-16.md`).

### Paso 1 — Medir ANTES
Con hora (Ciudad Juárez): `/api/tests`, `/api/estado`, conteo Seerr
descubrir películas/series, `python3 tools/catalogo-espanol-verificar.py`.
Anotar tabla antes. Sin antes no hay «avance».

### Paso 2 — Cosechar (no solo archive.org)
Fuentes oficiales: TV pública hispana (RTVE, RTVCPlay, Canal Once,
autonómicas…), cinematecas/archivos (Retina Latina, Ondamedia, Cine.ar,
Filmoteca UNAM…), streaming gratis legal. Guardar cosecha cruda en
`sources/cosecha-*.json` con origen y fecha. Nada de catálogos de
copias no autorizadas.

### Paso 3 — Normalizar
`tools/cosecha-espanol-normalizar.py` → `sources/catalogo-espanol-oficial.json`.
Cada ítem: `titulo, ano, tipo (pelicula|serie), fuente, url oficial,
coleccion, audio_espanol, audio_evidencia, licencia, descargable`.
`descargable=true` solo con licencia verificada; en duda, `false`.

### Paso 4 — Verificar reglas
```bash
python3 tools/catalogo-espanol-verificar.py          # humano
python3 tools/catalogo-espanol-verificar.py --json   # agentes
```
Fallo si: descargable sin licencia, audio sin evidencia, URLs
duplicadas o sin URL. Reportar listos/no listos tal cual salgan.

### Paso 5 — CI + commit + push con recibo
```bash
bash ci-local.sh   # py_compile, bash -n, SKILL.md, secretos, MCP, dry E2E
git add <solo tus archivos>
git commit -m "..."
git push origin main
git ls-remote origin main   # debe == HEAD local; si no, no hay recibo
```
Si el push directo falla por egress de la VM, usar la vía documentada
del repo (Lenovo) y verificar recibo igual. Nunca afirmar push sin recibo.

### Paso 6 — Desplegar y sincronizar
En HP One: respaldo previo anotado → pull desde GitHub → sync
Fuentes/Seerr (`tools/seerr-filtro.py` fusiona `coleccion=oficial_es`) →
watchdogs intactos. Al agregar una fuente nueva: verificación +
crawler de esa fuente + inventario + buscador + filtro Seerr se
actualizan solos; comprobarlo, no suponerlo.

### Paso 7 — Verificar DESPUÉS como usuario real
Público 200 varias veces seguidas, conteo Seerr películas/series,
búsqueda de un título en español, capturas desktop+móvil en
`docs/evidencia-*/`. Tabla antes/después con la misma definición.

### Paso 8 — Descarga y reproducción (solo cuando aplica)
Solo títulos con licencia + audio español verificado: importación →
puente sha256 a `F:\Peliculas`/`I:\Series` → escaneo 204 → play 206 →
pista de audio español confirmada. Si falta algo, NO LISTO y se dice
qué falta. Streaming oficial sin derechos de descarga no se baja ni se ofrece como reproducción externa a la familia; queda NO LISTO hasta tener archivo en disco con audio español.

### Paso 9 — Reportar
Semáforo 🟢🔵🟠🟡🔴, tabla antes/después, recibo GitHub, capturas.
Lo no verde lleva medida y solución. Errores de frente, sin maquillar
(ejemplo correcto: «0/50 listas»).

## 4. MCP para agentes

`mcp-servers/catalogo-espanol/server.py` (stdlib, solo lectura, sin red):
- `resumen`: títulos por tipo, fuentes únicas por dominio raíz, rutas,
  listos/no listos.
- `buscar {q}`: títulos sin acentos, con audio/descargable/listo.
- `verificar`: reglas duras, ok/fallos.
Probado en CI vía `tools/mcp-probar.py` (initialize+tools/list+tools/call).

## 5. Errores ya cometidos — no repetir

- Dar enlace antes de que resuelva DNS / decir «ya quedó» con lectura
  interna y Rubén viendo NXDOMAIN, 404 o login colgado.
- Contar rutas de archive.org como fuentes (26 rutas ≠ 26 fuentes).
- Inventario solo archive.org: Seerr con 40 películas viejas y
  0 series (capturas Rubén 2026-12-17). Cosechar todas las fuentes.
- Marcar listo un título en inglés con subtítulos (Night of the
  Living Dead): audio español obligatorio.
- Lista blanca sin avisar que rechazó fuentes de Manus.
- URL interna del indexer (`172.25.0.1:18797`) abriendo en negro:
  URL alcanzable verificada con clic.
- Nombre «Fuentes Legitimas»: renombrado a «Fuentes / Indexers».

## 6. Checklist de cierre (todo o no se cierra)

- [ ] Antes medido con hora y definición
- [ ] Cosecha de todas las fuentes, no solo archive.org
- [ ] `catalogo-espanol-verificar.py` verde
- [ ] CI local verde
- [ ] Push con recibo `ls-remote` == HEAD
- [ ] Despliegue por pull + respaldo + sync corrido
- [ ] Después medido en vivo como usuario + capturas
- [ ] Tabla antes/después, semáforo, pendientes con medida
- [ ] Skill sincronizada a `~/workspace/custom-skills/` si cambió
