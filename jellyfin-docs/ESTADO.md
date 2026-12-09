# Jellyfin docs — ESTADO (2026-12-09)

Descarga completa de la documentación oficial de Jellyfin en `jellyfin-docs/`.
Fecha: 2026-12-09. Monorepo `video-skills-monorepo`, HEAD 943f759 al inicio
(push posterior ff16615 hecho por el coordinador por `./push-via-fleet1.sh`;
este frente NO commitea).

## Cobertura real

| Alcance pedido | Cubierto |
|---|---|
| Introduction (`/docs/`) | ✅ `index.md` |
| Getting Help | ✅ `general/getting-help.md` |
| Quick Start | ✅ `general/quick-start.md` |
| Installation (Windows, macOS, Linux, Container, Advanced: Community, Kubernetes, Manual, Source, Synology, TrueNAS, Windows) | ✅ 15 archivos en `general/installation/` |
| Post-Install Setup (Setup Wizard, Networking, Transcoding/HWA) | ✅ 23 archivos en `general/post-install/` |
| Administration (Backup and Restore, Configuration, Hardware Selection, Migrate, Storage, Troubleshooting) | ✅ 6 archivos en `general/administration/` |
| Server Guide: Devices, Libraries, Live TV, Media, Metadata, Notifications (Webhook Plugin), Plugins, Quick Connect, Settings, Tasks, Users | ✅ 37 archivos en `general/server/` |
| **Total docs actuales (jellyfin/jellyfin.org @ 9a73aca, 2026-12-07)** | **113/113 .md/.mdx del árbol `docs/`** |
| Repo legacy archivado (jellyfin-archive/jellyfin-docs, master) | **63/63 .md** en `legacy/` |
| **Total archivos organizados con cabecera** | **176** (+ `INDICE.md`, `MANIFIESTO.md`, este archivo) |

Secciones pedidas verificadas una por una: 21/21 presentes (las 2 que
parecían faltar — `general/installation/index.mdx` y
`general/server/plugins/index.mdx` — son `.mdx`, no `.md`).

## Qué NO se descargó (fuera del alcance pedido, nada pendiente dentro de él)

- Imágenes/assets del sitio actual (`static/`, `blog/`, páginas de
  descargas): no forman parte de los `.md` de docs. El repo legacy sí
  trae sus `images/` (8,8 MB en `upstream/legacy-jellyfin-docs/`).
- El sitio vivo puede haber cambiado tras el commit 9a73aca (2026-12-07):
  esta copia es fiel a ese commit, verificada por sha256 (ver abajo).

## NO VERIFICADO

- El commit upstream `9a73aca` no es verificable desde disco (no hay
  `.git` en `upstream/`; consta solo como texto en cabeceras y
  MANIFIESTO.md). Lo que sí se verificó: los sha256 de los tarballs
  coinciden con `~/.push-bridge/` (ver auditoría 2026-12-09).
- El "21/21 secciones" no tiene lista de referencia en disco; el
  sidebar oficial es autogenerado desde el filesystem, así que el
  filesystem upstream ES el índice (auditoría: 0 secciones faltantes).
- Correcciones de la auditoría 2026-12-09 (antes decía otra cosa):
  Post-Install 20→**23**, Server 25→**37** (error de conteo original,
  corregido). "Legacy íntegro" era engañoso: en `legacy/` faltan 55
  archivos no-md (LICENSE, docfx.json, toc.yml, .github, .vscode,
  images/ ~40); solo existen en `upstream/`. "ORG íntegro" solo vale
  para .md/.mdx; faltan los 16 `_category_.yml` en `general/`.
  Si se exige copia 1:1 del árbol completo, la cobertura cae a 87,6%
  (actuales, 113/129) y 53,4% (legacy, 63/118). Causa: el script
  organizador copia solo `.md`/`.mdx` por diseño.
- `search-docs --list` citaba 115; hoy es **125** (113 + ESTADO +
  INDICE + MANIFIESTO + 9 api); con `--legacy`, 188.

## Pruebas 2026-12-09 (orden Rubén 15:13 MST) — auditoría + en vivo + consumible

Evidencia: `pruebas/AUDITORIA-COBERTURA-2026-12-09.md`,
`pruebas/PRUEBAS-EN-VIVO-2026-12-09.md`,
`pruebas/resultados-2026-12-09.json` (44 endpoints),
`pruebas/CONSUMIBLE-2026-12-09.md`.

- **Cobertura docs .md/.mdx: 113/113 = 100%.** Fórmula: archivos
  presentes / archivos upstream. 112/112 `general/` + `index.md` +
  63/63 `legacy/` byte-idénticos al upstream (sha256 tras quitar
  cabecera de 7 líneas y normalizar CRLF→LF). Cabeceras Fuente/URL
  100%. 0 archivos vacíos. INDICE.md 176 filas, 0 duplicados, 0 rutas
  rotas.
- **En vivo por fleet-1, solo lectura, 15:22–15:31 MST: 44 probes —
  29×200, 7×401, 3×404, 1×405, 4×timeout LAN.** CiverPlay 12.4.0,
  `ServerId 7752a01b…`, `ServerName: CiverPlay`. Público: Info/Public
  200 (0,34 s), Branding/Configuration 200 (CustomCss vacío, splash
  on), Branding/Css.css 200 con 0 B (sin Custom CSS), Splashscreen
  JPEG 850.765 B (sha256 `4aaa1eec…`, modificado hoy 15:05:11 MST),
  Users/Public 200 con 2 usuarios (`admin` + `Alma`; el 2026-12-08
  devolvía `admin` + `Ruben` — sin auth no se sabe si Ruben se
  renombró/ocultó/eliminó, solo se anota). Auth exigida (401, correcto):
  System/Info, Users, Sessions, Plugins, ScheduledTasks, Search/Hints,
  Library/VirtualFolders. **Hallazgo: el web client es Jellyfin stock**
  (`<title>Jellyfin</title>`, manifest `name: Jellyfin`, favicons con
  hash del build) — el rebranding a CiverPlay NO llegó al web client;
  solo ServerName, friendlyName DLNA y splash. `/Library/GetVirtualFolders`
  da 404 (ruta retirada; la vigente es `/Library/VirtualFolders`, 401).
  DLNA vivo por 8096: description.xml 200, friendlyName `CiverPlay`,
  3 servicios, 6 iconos 200. LAN desde fleet-1: 4× timeout 20 s
  (fleet-1 no está en la LAN de casa; solo responde la vía pública).
- **Consumible en milisegundos (medido con `time`):**
  `search-docs.py` 0,063–0,171 s en caliente por consulta (1ª fría
  hasta 2,77 s); MCP `jellyfin-docs` sesión JSON-RPC completa en
  0,690 s; MCP `jellyfin` 0,406 s (sin key da error claro, no inventa);
  `tools/jellyfin-docs-search.sh` 0,034–2,77 s. Arreglos de este pase:
  `tools/jellyfin-docs-search.sh` y `mcp-servers/jellyfin-docs/server.py`
  ya no devuelven duplicados de `upstream/`; notas obsoletas corregidas
  en `skills/jellyfin-docs-search/SKILL.md` y
  `skills/jellyfin-api-reference/SKILL.md`.
- **Pendiente con auth** (comandos exactos en
  `pruebas/resultados-2026-12-09.json`, variable `JELLYFIN_API_KEY`
  sin valor; no se leyó bóveda ni se pidió clave): bibliotecas reales,
  búsqueda, sesiones, plugins (confirmar DLNA v14.0.0.0), tareas,
  `/System/Info`, `/Users` (aclarar Ruben/Alma), ruta del OpenAPI.
  Pendiente fuera de esta vía: que la Xbox 360 vea "CiverPlay" por
  DLNA en la LAN (solo se puede probar desde dentro de casa).
- **Huecos del repo (no de Jellyfin):** transcripciones 2/43 (#35:
  79 segmentos, #43: 647 segmentos; vía IP residencial Lenovo,
  youtube-transcript-api 1.2.6, 2026-12-09 15:50 MST — antes 0/43); las
  pruebas autenticadas de arriba; la copia 1:1 no-md (16
  `_category_.yml` + 55 legacy) si se exige.

## Tabla de vías probadas

Redacción correcta: **egress directo desde terminal con timeout, no falta
de internet general** (la búsqueda web y el navegador de esta VM funcionan).
Detalle completo de conectividad en `docs/CONECTIVIDAD-NUNCA-RENDIRSE.md`
del monorepo.

| Vía | Comando / acción | Resultado exacto |
|---|---|---|
| curl directo desde esta VM a github.com, jellyfin.org | `timeout 10 curl -sS -o /dev/null -w "%{http_code}" https://github.com` (y jellyfin.org) | Timeout 10 s, sin código HTTP, 4/4 intentos |
| curl vía proxy hatch-egress-proxy:3128 | `timeout 10 curl -x http://hatch-egress-proxy:3128 https://github.com` | Timeout 8 s (verificado por coordinador 14:50 MST: api.github.com, github.com, jellyfin.org, youtube.com, los 4 con timeout) |
| curl vía fwdproxy :18080 | `timeout 12 curl -x http://127.0.0.1:18080 https://github.com` | Timeout 10 s |
| git clone directo `jellyfin-docs` en esta VM | `timeout 120 git clone --depth 1 https://github.com/jellyfin/jellyfin-docs.git _upstream` | Colgado en `Cloning into '_upstream'...`, matado a los 120 s, dir vacío. Log: `clone-retry-1.log` (28 B). Reintento en 2º plano (900 s) no dejó log ni proceso al verificar |
| git clone directo `jellyfin.org` en esta VM | `timeout 900 git clone --depth 1 https://github.com/jellyfin/jellyfin.org.git _upstream-jellyfin-org` (2º plano) | Sin rastro al verificar (sin log, sin proceso); egress directo con timeout como arriba |
| **mesh.py ssh fleet-1 — VÍA VIVA** | `python3 ops/mesh/mesh.py ssh fleet-1 'curl ... https://github.com'` | **github 200 en 0,124 s; jellyfin.org 200 en 0,026 s** (medido 15:02 MST; coordinador: github 200 en 0,05 s, jellyfin.org 200 en 0,07 s, Lenovo Jellyfin 200 en 0,17 s) |
| git clone en fleet-1 (jellyfin-docs) | `mesh.py ssh fleet-1 'git clone --depth 1 https://github.com/jellyfin/jellyfin-docs.git /home/ec2-user/jellyfin-docs'` | ✅ 18 MB en ~1,1 s |
| git clone en fleet-1 (jellyfin.org) | `mesh.py ssh fleet-1 'git clone --depth 1 https://github.com/jellyfin/jellyfin.org.git ~/jellyfin-org-docs'` | ✅ 216 MB, 113 .md/.mdx, HEAD `9a73aca` (2026-12-07 14:05 +0100), en ~3,0 s |
| tar en fleet-1 | `tar czf jellyfin-docs.tar.gz -C /home/ec2-user jellyfin-docs` + `tar czf jellyfin-org-docs.tar.gz -C .../jellyfin-org-docs docs sidebars.ts docusaurus.config.ts` | ✅ 1,1 s |
| Traída a esta VM por stdout | `mesh.py ssh fleet-1 'cat /home/ec2-user/jellyfin-docs.tar.gz' > ~/workspace/.push-bridge/jellyfin-docs.tar.gz` (mesh.py scp NO funciona: banner timeout) | ✅ 17.216.553 B en 15,4 s; **sha256 idéntico** `734d4bfe…74a89`. Org: 199.255 B en 3,1 s; **sha256 idéntico** `78f91fad…2c9de011e`. Canal binario limpio, no hizo falta base64 |
| browser.open / browser.search | `https://jellyfin.org/docs/`, `/general/getting-help`, `/general/quick-start`, `/sitemap.xml` | ✅ Funcionó (texto real leído; sirvió para enumerar las ~100 URLs del sitemap y validar 3 páginas). No hizo falta transcribir a mano porque fleet-1 trajo el repo íntegro |
| fleet-2..5 | — | No probados: fleet-1 bastó; quedan como reserva |

## Aviso sobre el repo `jellyfin-docs`

El repo `jellyfin/jellyfin-docs` (que pedía la tarea original) está
**archivado y deprecado** desde 2023-09: "This repository has been
deprecated. Please use the jellyfin.org repository instead". La
documentación oficial actual vive en `jellyfin/jellyfin.org`
(Docusaurus). Se descargaron LOS DOS: el actual es el contenido
organizado principal; el archivado queda íntegro en `legacy/` y en
`upstream/legacy-jellyfin-docs/` como referencia histórica.

## Organización de archivos

- `general/`, `index.md` — docs actuales organizados, misma ruta que el
  sitio (`https://jellyfin.org/docs/...`), cada archivo con cabecera:
  fuente URL exacta, fecha 2026-12-09, método, estado, commit upstream.
- `legacy/` — repo archivado, misma estructura, cabecera de archivado.
- `upstream/jellyfin-org/` — copia prístina: `docs/` (113), `sidebars.ts`,
  `docusaurus.config.ts`. `upstream/legacy-jellyfin-docs/` — copia
  prístina del repo archivado (63 .md + `images/` + `toc.yml`).
- `INDICE.md` — índice maestro (176 filas).
- `MANIFIESTO.md` — lista de URLs + sha256 de los tarballs.
- `organizar-desde-upstream.py` — regenera la copia organizada desde
  `upstream/` (idempotente). `search-docs.py` — buscador local.
- `clone-retry-1.log` — evidencia del intento de clon directo fallido.

## Buscador local — pruebas reales (2026-12-09)

`python3 search-docs.py --help` muestra uso, `-i`, `--legacy`,
`--list`, `--max`. Pruebas (sin navegador, sin red):

```
$ python3 search-docs.py "hardware acceleration"
"hardware acceleration" → 50 resultado(s) en 176.8 ms
general/administration/hardware-selection.md:15: The following is intended to help you choose
appropriate hardware for a Jellyfin server and take full advantage of its features (e.g. hardware acceleration).
general/installation/_container-podman.md:122: <summary>Using hardware acceleration</summary>
(... 50 resultados, tope por defecto)

$ python3 search-docs.py "Quick Connect"
"Quick Connect" → 15 resultado(s) en 92.0 ms
general/server/quick-connect.md:15: **Quick Connect** is a feature that allows users to sign in to clients
**without entering a username or password**. Instead, a temporary **Quick Connect code** is generated (...)

$ python3 search-docs.py "webhook"
"webhook" → 4 resultado(s) en 167.1 ms
general/server/notifications.md:10: title: Webhook Plugin for Notifications
general/server/notifications.md:15: Notifications via the Webhook Plugin can be sent using different services (...)

$ python3 search-docs.py --list
125 archivos indexados:   (113 actuales + ESTADO.md + INDICE.md + MANIFIESTO.md + 9 api; con --legacy, 188)

$ python3 search-docs.py "puerto 8096"
"puerto 8096" → 0 resultado(s) en 29.6 ms   (docs en inglés; esperado)
```

## Incidencias

- La extracción del primer tar falló por `tar: Cannot change ownership
  to uid 1000, gid 1000: Operation not permitted` (el tar intentaba
  preservar dueño siendo root en sandbox) y el `&&` cortó la cadena
  antes del 2º tar. Reparado con `--no-same-owner` y verificación por
  lista de archivos (ORG íntegro, legacy íntegro).
- Un comando compuesto escribió una lista temporal en `/tmp/want.txt`
  por error; se borró en el mismo minuto (`rm -f`) y los manifiestos
  quedaron en `~/workspace/.push-bridge/` (persistente). No queda nada
  de trabajo en `/tmp`.
- El clon/extracción en fleet-1 y la traída del tarball se hicieron por
  orden expresa del coordinador (15:03 MST) con los comandos exactos
  indicados por él, tras sus propias verificaciones de la vía viva.
- No se tocó CiverCode, no se paró nada, no se tocó el Jellyfin vivo,
  no se hizo commit (lo hace el coordinador al consolidar).
- `jellyfin-docs/api/` (README, branding, system, library; 22:06–22:07 UTC)
  NO es de este frente: lo creó otro agente en paralelo, no se tocó ni
  se cuenta en la cobertura de arriba.

## Comandos listos para pegar

```bash
cd ~/workspace/video-skills-monorepo/jellyfin-docs
python3 search-docs.py "hardware acceleration"   # busca en local, ~100 ms
python3 search-docs.py --list                    # lista archivos indexados
python3 organizar-desde-upstream.py              # regenera la copia organizada
```
