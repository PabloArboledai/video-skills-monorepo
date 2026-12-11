# Plan de pruebas — plugins y skins, uno a uno

Reglas vigentes (skill `jellyfin-plugins-install`): uno a uno, nunca en
lote; solo builds `targetAbi` 12.x; solo manifests del autor oficial;
snapshot antes; verificación y reversión documentadas por cada uno; lo
incompatible se marca 🔴 con evidencia, no se fuerza. GitHub antes de
lanzar: commit+push con recibo antes de probar en vivo.

Estado hoy (2026-12-11): 251 entradas, 250 🟠 sin probar, 1 🔴 roto
(prayag17/JellyFlix), 27 🔵 marcados JF12 en awesome-jellyfin.

## Orden por valor/riesgo

### Fase 1 — Temas CSS con línea ya verificada (riesgo bajo, solo CSS)
1. **Ultrachromic** (preset monocromo, `@import` verificado 200) —
   `presets.py aplicar ultrachromic` desde Lenovo, F5, captura,
   marcar 🟢/🔴, revertir o dejar según Rubén.
2. **Monochromic** (mismo preset).
3. **ElegantFin** (`@import` verificado 200; ojo layout Legacy vs
   companion ElegantFin 12 en JF12).

### Fase 2 — Temas awesome sin línea en la base (localizar @import oficial)
Abyss, Better Jellyfin UI, Evergarden, Finimalism, Finity, Flow,
ijelly, infinitv, Jamfin, Jellyfish, JellyThemes, Nebula, NetFin,
Netflin, NeutralFin, ScyFin, SleekFin, Zesty, Zombie Release,
Catppuccin, DarkFlix, JellySkin, Jellyfin-Icons.
Por cada uno: leer README del autor vía Lenovo → línea exacta →
verificar 200 → guardar en la base → probar como fase 1.
Vista previa antes de instalar: https://awesome-jellyfin.github.io/themes/

### Fase 3 — El tema del video (Netflix)
**Jellyflix de Reddit**: extraer el CSS del post, guardarlo versionado
en el repo con su fuente, probar en 12.4.0. Si se ve roto, 🔴 con
captura; el sustituto Netflix moderno sería NetFin/Netflin (fase 2).

### Fase 4 — Plugins de apariencia JF12 (🔵 primero)
Los 28 de `plugin-apariencia`, empezando por los marcados ✅ JF12.
Por cada uno: manifest del autor → verificar `targetAbi` 12.x en el
manifest (HTTP real vía Lenovo) → snapshot de config → instalar →
reiniciar si lo pide → verificar en panel y web → desinstalar o dejar
según Rubén → marcar estado con evidencia.
Incluye **Skin Manager** (verificar targetAbi y formato actual de
repositorios; los `skin.json` viejos dan 404) y **Jellyfin Enhanced**
(manifest ya verificado 200 el 2026-12-09) y **Custom Logo** (✅ JF12).

### Fase 5 — Plugins generales de valor (video 35 + JF12)
Local Intros (video 36: verificar targetAbi antes), Intro Skipper
(manifest verificado 2026-12-09), Trakt, Open Subtitles, Fanart,
Playback Reporting, TMDb Box Sets (build v12), TheTVDB, Subtitle
Extract, Webhook. Mismo protocolo que fase 4.

### Fase 6 — Resto del catálogo
86 plugins generales + 89 herramientas: se prueban por demanda de
Rubén o por valor detectado; la base ya los tiene localizados con
autor y fuente para no buscar a ciegas nunca más.

## Evidencia por prueba (obligatoria)
Fecha/hora Juárez, qué se aplicó, snapshot previo, HTTP/captura de
verificación, reversión ejecutada o decisión de dejarlo, y estado
actualizado en `catalogo.json` + `TABLA.md` regenerada + commit/push
con recibo.
