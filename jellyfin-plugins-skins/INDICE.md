# Jellyfin — Plugins y skins para CiverPlay

Índice del módulo `jellyfin-plugins-skins/`. Servidor: **CiverPlay**,
Jellyfin **12.4.0** en Lenovo (`http://192.168.1.86:8096`, público
`https://civerplay.inea.mx`). Fecha de este pase: **2026-12-09
~14:52–15:05 MST**.

## Decisión de integración: POR REFERENCIA + licencias verificadas

- **Código por referencia:** cada plugin/skin se integra con enlace
  verificado + instrucciones de instalación + comandos de clon
  documentados. **Nada de código vendored** en este módulo.
- **Licencias verificadas leyendo el `LICENSE` real:** los 21 repos se
  clonaron (`--depth 1`) en **fleet-1** (`~/jellyfin-audit-20261209/`,
  ver vías abajo) y se leyó su `LICENSE`/`LICENCE`/`COPYING` en el
  HEAD clonado. Cada entrada de `plugins.md` y `skins.md` lleva su
  licencia verificada + SHA del HEAD. Tres repos **no tienen archivo
  de licencia en la raíz** (JellyFlix, Jellyfin-Icons, Monochromic) —
  queda documentado, no inventado.
- **Por qué no vendored:** el código de terceros queda en su repo de
  origen (sin problemas de licencia por redistribución ni copias que
  se quedan viejas); Jellyfin instala plugins desde su catálogo /
  manifests y los temas CSS con una línea `@import` o Skin Manager.

```bash
# Clon local (cuando haya egress directo, o vía fleet-1 — ver abajo):
git clone https://github.com/intro-skipper/intro-skipper.git
git clone https://github.com/n00bcodr/Jellyfin-Enhanced.git
git clone https://github.com/danieladov/jellyfin-plugin-skin-manager.git
git clone https://github.com/CTalvio/Ultrachromic.git
git clone https://github.com/lscambo13/ElegantFin.git
# Regla: clonar solo para leer/auditar. Nunca copiar DLL/CSS al servidor
# vivo desde aquí; la instalación se hace por Panel → Plugins o por CSS.
```

## Vías probadas (todas, con resultado exacto)

Redacción fijada por Rubén 14:50 MST: **egress directo desde terminal
con timeout, no falta de internet general**. La máquina SÍ tiene
internet (búsqueda web, navegador y chat funcionan).

| # | Vía | Comando / prueba | Resultado exacto |
|---|---|---|---|
| 1 | Directo desde terminal (esta VM) | `curl https://api.github.com/` | `000` tras `8.002936s` (timeout `--max-time 8`), 14:52 MST |
| 2 | Directo vía `hatch-egress-proxy:3128` | `curl https://github.com/` | `000` tras `8.003335s` (timeout 8 s), 14:52 MST |
| 3 | Directo vía fwdproxy `127.0.0.1:18080` | `curl https://jellyfin.org/` | `000` tras `10.002784s` (timeout 10 s), 14:52 MST |
| 4 | Directo `git` (esta VM) | `git ls-remote https://github.com/n00bcodr/jellyfin-plugins.git HEAD` | sin salida en 15 s (`timeout 15`), 14:52 MST |
| 5 | **fleet-1 vía mesh.py** | `mesh.py whoami fleet-1` | **OK** (`daniela-fleet-1`), 14:59 MST |
| 6 | **fleet-1 → CiverPlay público** | `curl https://civerplay.inea.mx/System/Info/Public` | **200 en 0.146530 s**, ~15:00 MST |
| 7 | fleet-1 → Lenovo local | `curl http://192.168.1.86:8096/System/Info/Public` | `000` tras `10.002647s` (fleet-1 no está en la LAN; lo público sí responde) |
| 8 | **fleet-1 → GitHub** | `curl https://github.com/` | **200 en 0.192419 s** |
| 9 | **fleet-1 `git ls-remote`** | 21 repos (ver abajo) | **21/21 resuelven** (18 a la primera + 3 con nombre corregido) |
| 10 | **fleet-1 clones** | `git clone --depth 1` × 21 | **21/21 clonados** en `~/jellyfin-audit-20261209/` |
| 11 | **fleet-1 manifests/CSS** | `curl` a 7 manifests + 2 `@import` CSS | 200 en todos salvo `skin.json` (404, ver nota) |
| 12 | Navegador (`browser.search`) | guías, docs oficiales, awesome-jellyfin | **Funciona** — todas las URLs de guías verificadas por esta vía |
| 13 | API (OpenAPI oficial) | `api.jellyfin.org/openapi/jellyfin-openapi-stable.json` | Verificado por búsqueda web (spec 12.0.0); endpoints en skill `jellyfin-api-reference` |
| 14 | GitHub como puente (push Lenovo / pull aquí) | — | **No hizo falta**: fleet-1 ya tiene egress directo a GitHub; no se subió nada a GitHub desde Lenovo ni se movieron claves |

- **Reintentos:** los 3 repos oficiales que fallaron a la primera
  (`playback-reporting`, `tmdb-box-sets`, `subtitle-extract`) no era
  timeout: era **nombre de repo distinto** al supuesto. Se corrigió por
  búsqueda web y los 3 resolvieron (`jellyfin-plugin-playbackreporting`,
  `jellyfin-plugin-tmdbboxsets`, `jellyfin-plugin-subtitleextract`).
- **Credenciales:** todas las pruebas vía fleet-1 fueron **sin
  credenciales** (endpoints públicos + repos públicos). No se leyó,
  movió ni probó ninguna API key ni contraseña en este pase.
- **No se tocó:** el Jellyfin vivo (nada instalado), CiverCode, ni
  `jellyfin-docs/_upstream/` (solo `.git` sin archivos; no se opera
  sobre ese repo).

### Nota: los `skin.json` de las guías 2026 devuelven 404
Las 4 URLs `skin.json` de la guía jellywatch (Ultrachromic,
Monochromic, JellyFlix, ScyFin) dan **404 verificado vía fleet-1**
(14B, ~0.1 s) y `find skin.json` en los clones no encuentra el
archivo a ninguna profundidad. La guía está desactualizada en eso.
**La vía segura para temas es CSS `@import`** (verificada 200 en
Ultrachromic y ElegantFin). Si Skin Manager pide un repositorio,
verificar su formato actual en el README del plugin antes de añadir
nada. Detalle en `skins.md`.

## Contenido

| Archivo | Qué hay |
|---|---|
| `plugins.md` | 12 plugins (8 oficiales + 4 comunidad): qué hace, URL, licencia **verificada en clon + SHA**, instalación en CiverPlay, riesgo y reversión |
| `skins.md` | 7 temas/skins CSS (+2 extras): qué hace, URL, licencia **verificada en clon + SHA**, instalación, riesgo y reversión |
| `INDICE.md` | Este archivo: decisión, vías probadas, resumen |

## Resumen — plugins

| # | Plugin | Origen | JF 12.4.0 | Licencia (verificada) |
|---|---|---|---|---|
| 1 | Trakt | Catálogo oficial | Sí | MIT |
| 2 | Open Subtitles | Catálogo oficial | Sí | GPL-3.0 |
| 3 | Fanart | Catálogo oficial | Sí | MIT |
| 4 | Playback Reporting | Catálogo oficial | Sí | GPL-3.0 |
| 5 | TMDb Box Sets | Catálogo oficial | Sí | MIT |
| 6 | TheTVDB | Catálogo oficial | Sí | GPL-3.0 |
| 7 | Subtitle Extract | Catálogo oficial | Sí | GPL-3.0 |
| 8 | Webhook | Catálogo oficial | Sí | GPL-3.0 |
| 9 | Intro Skipper | `intro-skipper.org` | Sí (12.4+) | GPL-3.0 |
| 10 | Jellyfin Enhanced | `n00bcodr` | Sí (12.x) | GPL-3.0 |
| 11 | Skin Manager | `danieladov` | Verificar* | MIT |
| 12 | Custom Logo | `WimWamWom` | Sí (✅ JF12) | GPL-3.0 |

\* Skin Manager: último commit visto 2026-11-17; confirmar build 12.x en
su repo antes de instalar (ver `plugins.md`).

Catálogo oficial (verificado por búsqueda web):
`https://repo.jellyfin.org/files/plugin/manifest.json`

## Resumen — skins / temas CSS

| # | Tema | Autor | Instalar | Licencia (verificada) |
|---|---|---|---|---|
| 1 | Ultrachromic | CTalvio | `@import` (200 ✓) | MIT |
| 2 | Monochromic | CTalvio | `@import` preset | Sin LICENSE en raíz |
| 3 | ElegantFin | lscambo13 | `@import` (200 ✓) | GPL-2.0 |
| 4 | JellyFlix | prayag17 | — | Sin LICENSE en raíz; **ROTO en 10.11+** |
| 5 | ScyFin (Finnergie) | loof2736 | `@import`/CSS | GPL-3.0 |
| 6 | Catppuccin | catppuccin | Ver su README | MIT |
| 7 | DarkFlix | DevilsDesigns | CSS | GPL-3.0 |

**CiverPlay ya tiene su propio skin** (kit en
`~/workspace/your_files/civerplay-jellyfin-kit/`, `custom.css` +
`rebrand-persistent.css`, logo v3 aprobado). Los temas de arriba son
**base opcional debajo** del rebrand CiverPlay, nunca sustituto: si se
prueba uno, la capa CiverPlay va **después** (ver skill
`jellyfin-rebranding-total`). La integración de JellyFlix desde ASUS la
lleva otro agente (ef183d2f); no se duplica aquí.

## Riesgos generales (todos)

- **Plugins de terceros = código con acceso total al servidor.** Solo
  repos del autor oficial, nunca manifests de comentarios/foros. Instalar
  de uno en uno y nunca junto a un upgrade del servidor.
- **Jellyfin 12 rompe plugins viejos:** solo builds con `targetAbi` 12.x.
  Un plugin 10.11 no carga en 12.4.0.
- **CSS con `@import` a `@main`/`main`:** cada carga trae el último
  código; un update del tema cambia la UI sin aviso. Para producción,
  fijar tag/release concreto.
- **Reversión general:** plugin → Panel → Plugins → Mis plugins →
  Desinstalar → reiniciar si lo pide. Tema CSS → borrar el CSS
  personalizado y guardar (o quitar el skin en Skin Manager). Nada de
  esto toca bibliotecas ni usuarios. Antes de instalar nada: snapshot
  (ver `skills/jellyfin-plugins-install` y el kit
  `scripts/snapshot-civerplay.ps1`).

## Fuentes (verificadas 2026-12-09)

- Docs oficiales plugins: <https://jellyfin.org/docs/general/server/plugins/>
- Catálogo awesome: <https://github.com/awesome-jellyfin/awesome-jellyfin>
- Clones de auditoría en fleet-1: `~/jellyfin-audit-20261209/` (21 repos,
  `--depth 1`, HEAD SHA por entrada en `plugins.md` / `skins.md`)
- Guías 2026: <https://jellymeme.armanckeser.com/guides/jellyfin-plugins/>,
  <https://electronicenzo.com/guides/jellyfin-plugins-worth-installing/>,
  <https://bishalkshah.com.np/blog/best-jellyfin-plugins-themes-2026>,
  <https://jellywatch.app/blog/jellyfin-custom-css-snippets-netflix-theme-guide-2026>
