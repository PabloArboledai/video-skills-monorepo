# Skins y temas CSS de Jellyfin para CiverPlay

Servidor: CiverPlay, Jellyfin **12.4.0** (Lenovo `192.168.1.86:8096`).
Fecha: **2026-12-09**. Licencias y SHAs **verificados leyendo el
`LICENSE` real** en clones `--depth 1` hechos en fleet-1
(`~/jellyfin-audit-20261209/`, ver `INDICE.md` vías probadas).
Lo no verificado va marcado **NO VERIFICADO**; nada inventado.

## Cómo se instala un tema (2 vías, ambas reversibles)

1. **CSS personalizado (sin plugin, vía preferida):** Panel → General →
   **CSS personalizado** → pegar una línea `@import url('...');` →
   Guardar. Aplica al instante en la web; **no toca archivos**; borrar
   el texto revierte todo.
2. **Skin Manager (plugin):** instalar el plugin (ver `plugins.md` #11)
   → Plugins → Skin Manager → aplicar el tema. ⚠️ Los `skin.json` de
   las guías 2026 **devuelven 404** (verificado vía fleet-1
   2026-12-09: las 4 URLs, 14 B, ~0,1 s; `find skin.json` en los
   clones no encuentra el archivo a ninguna profundidad). La guía
   jellywatch está desactualizada en eso: **usar CSS `@import`** hasta
   verificar el formato actual de repositorios de Skin Manager en su
   README.

> ⚠️ **Fijar versión:** los `@import` a `main`/`@main` traen siempre el
> último código; un update del tema cambia la UI sin aviso. Para
> producción, sustituir `main` por un tag/release concreto de GitHub y
> subirlo solo cuando se decida.

> ⚠️ **CiverPlay primero:** el kit propio
> (`~/workspace/your_files/civerplay-jellyfin-kit/`, `custom.css` +
> `rebrand-persistent.css`, logo v3 aprobado 2026-12-09) es la capa de
> marca. Un tema de esta lista solo se usa como **base debajo** del
> rebrand: primero el tema, después la capa CiverPlay (ver skill
> `jellyfin-rebranding-total`). Nunca borrar la capa CiverPlay para
> probar un tema; se desactiva temporalmente y se vuelve a poner.

---

## 1. Ultrachromic — CTalvio
- **Qué hace:** el tema comunitario más mantenido y modular. Oscuro,
  acentos vivos, pósters cinematográficos, todo tematizado (login,
  listas de episodios, fondos con blur, esquinas redondeadas o
  cuadradas, color de acento elegible). Presets de una línea.
- **Repo:** `CTalvio/Ultrachromic`, HEAD `ccbd43f3` (clon fleet-1).
- **Licencia:** **MIT** (verificado en clon).
- **CSS directo (preset monocromo, VERIFICADO vía fleet-1: 200, 1.267 B):**
  ```css
  @import url('https://cdn.jsdelivr.net/gh/CTalvio/Ultrachromic/presets/monochromic_preset.css');
  ```
  Otros presets: `kaleidochromic_preset.css`, `novachromic_preset.css`.
- **Skin Manager:** la URL de la guía
  (`.../CTalvio/Ultrachromic/main/skin.json`) da **404 verificado**;
  no usar hasta verificar el formato actual.
- **Compatibilidad JF 12.4.0:** el autor lo mantiene para la última
  estable; confirmar en su README al instalar.
- **Riesgo:** bajo. Solo CSS; si algo se ve roto, se quita.
- **Reversión:** borrar el `@import` del CSS personalizado y guardar.

## 2. Monochromic — CTalvio
- **Qué hace:** hermano minimalista de Ultrachromic: negro puro,
  colores apagados, pensado para OLED. Misma base modular.
- **Repo:** `CTalvio/Monochromic`, HEAD `746f0597`.
- **Licencia:** **sin archivo LICENSE en la raíz** (verificado en clon).
- **Skin Manager:** la URL de la guía
  (`.../CTalvio/Monochromic/main/skin.json`) da **404 verificado**.
- **CSS directo:** preset de Ultrachromic (`monochromic_preset.css`, ver
  #1) o su propio CSS según su README.
- **Compatibilidad JF 12.4.0:** misma base que Ultrachromic; confirmar
  en su README.
- **Riesgo:** bajo. Solo CSS.
- **Reversión:** borrar el `@import` y guardar.

## 3. ElegantFin — lscambo13
- **Qué hace:** el tema recomendado de 2026 para la mayoría: UI oscura
  moderna y pulida (tarjetas, espaciados, login, páginas de detalle),
  sin imitar a ninguna plataforma; recuerda a HBO Max. Tiene add-on
  Media Bar. Juega bien con Jellyfin Enhanced.
- **Repo:** `lscambo13/ElegantFin`, HEAD `fec12c60`.
- **Licencia:** **GPL-2.0** (verificado en clon: "GNU GENERAL PUBLIC
  LICENSE Version 2, June 1991").
- **CSS directo (VERIFICADO vía fleet-1: 200, 78.810 B):**
  ```css
  @import url("https://cdn.jsdelivr.net/gh/lscambo13/ElegantFin@main/Theme/ElegantFin-jellyfin-theme-build-latest-minified.css");
  ```
- **Compatibilidad JF 12.4.0:** el tema solo apunta al layout anterior;
  en Jellyfin 12 hay que poner **Display Mode → Desktop (Legacy) /
  Mobile (Legacy)** en ajustes de usuario, o añadir el companion
  **ElegantFin 12** (añadido a awesome-jellyfin en 2026). Verificar
  cuál usar antes de aplicar en 12.4.0.
- **Riesgo:** medio-bajo. En layout Modern sin companion puede verse
  incompleto; no rompe nada, solo se ve mal.
- **Reversión:** borrar el `@import` y guardar (y quitar el companion
  si se instaló).

## 4. JellyFlix — prayag17 ⚠️ ROTO en 10.11+
- **Qué hace:** aspecto Netflix: fondo oscuro, acentos rojos,
  tipografía gruesa, banners a todo lo ancho. Fue el tema más popular.
- **Repo:** `prayag17/JellyFlix`, HEAD `8dad232b`.
- **Licencia:** **sin archivo LICENSE en la raíz** (verificado en clon).
- **Skin Manager:** la URL de la guía
  (`.../prayag17/JellyFlix/master/skin.json`) da **404 verificado**.
- **Compatibilidad JF 12.4.0:** **NO — ROTO desde 10.11** según
  How-To Geek (2026-03-01): el CSS dejó de funcionar en 10.11 y el
  tema fue **eliminado de awesome-jellyfin** (PR #41). No instalar en
  12.4.0 esperando que funcione.
- **Riesgo:** alto como tema (se ve roto), nulo como prueba (solo CSS).
- **Nota de coordinación:** otro agente (ef183d2f, ASUS) está integrando
  JellyFlix en el camino ASUS → Lenovo. Este módulo **no lo reinstala
  ni lo duplica**: si ese trabajo trae una versión arreglada para 12.x,
  se documenta aquí como base opcional y la capa CiverPlay va encima.
- **Reversión:** borrar el `@import` y guardar.

## 5. ScyFin (Finnergie) — loof2736
- **Qué hace:** tema oscuro con acento propio ("Finnergie"), alternativa
  ligera a los chromic.
- **Repo:** `loof2736/scyfin`, HEAD `9012ea8c`.
- **Licencia:** **GPL-3.0** (verificado en clon).
- **Skin Manager:** la URL de la guía
  (`.../loof2736/scyfin/master/skin.json`) da **404 verificado**.
- **CSS directo:** tomar el `@import` de su README (vía no verificada
  en este pase; el CSS sí existe en el clon).
- **Compatibilidad JF 12.4.0:** NO VERIFICADA (no apareció estado 12.x
  en las búsquedas de este pase; probar en CSS y mirar).
- **Riesgo:** bajo-medio. Solo CSS, pero sin confirmación de
  compatibilidad 12.x.
- **Reversión:** borrar el `@import` y guardar.

## 6. Catppuccin — paletas pastel
- **Qué hace:** tema con las paletas Catppuccin (Latte, Frappé,
  Macchiato, Mocha): colores suaves, muy popular fuera de Jellyfin.
- **Repo:** `catppuccin/jellyfin`, HEAD `7a875012` (verificado por
  `ls-remote` + clon en fleet-1).
- **Licencia:** **MIT** (verificado en clon).
- **Instalación:** tomar el `@import`/CSS de su README en el clon.
  Vía exacta NO VERIFICADA en este pase (no se abrió su README).
- **Compatibilidad JF 12.4.0:** NO VERIFICADA.
- **Riesgo:** bajo (solo CSS) una vez localizada la URL oficial.
- **Reversión:** borrar el `@import` y guardar.

## 7. DarkFlix — DevilsDesigns
- **Qué hace:** tema oscuro estilo Netflix ("uno de los mejores temas
  Netflix oscuros para Jellyfin"), basado en JellyFlix según su autor.
- **Repo:** `DevilsDesigns/Jellyfin-DarkFlix-Theme`, HEAD `7e14cd4e`.
- **Licencia:** **GPL-3.0** (verificado en clon).
- **CSS directo:** tomar el `@import` de su README. Vía exacta
  NO VERIFICADA en este pase.
- **Compatibilidad JF 12.4.0:** NO VERIFICADA (al estar basado en
  JellyFlix, sospechar el mismo problema de 10.11+; verificar en su
  README/commits recientes).
- **Riesgo:** medio. Solo CSS, pero probable que esté roto como JellyFlix.
- **Reversión:** borrar el `@import` y guardar.

---

## Extras (no son temas completos)

- **JellySkin — prayag17:** tema con efecto cristal, colorido. Más
  viejo; verificar commits recientes y compatibilidad 12.x antes de
  usar. Repo `prayag17/JellySkin`, HEAD `4d465d8b`, licencia
  **GPL-3.0** (`LICENCE`, verificado en clon).
- **Jellyfin-Icons — prayag17:** cambia los iconos por defecto de
  Jellyfin por otro estilo. No es un tema: se combina con cualquiera de
  arriba. Repo `prayag17/Jellyfin-Icons`, HEAD `5249f11c`, **sin
  archivo LICENSE en la raíz** (verificado en clon).
- **Jellyfin CSS snippets:** retoques sueltos (cambiar acento,
  esconder logo del header) pegando CSS corto en el panel. Guía 2026:
  <https://jellywatch.app/blog/jellyfin-custom-css-snippets-netflix-theme-guide-2026>

## Verificación tras aplicar un tema

1. Ctrl+F5 en la web: el tema aplica al instante.
2. Mirar login, home, detalle de película/serie y reproductor.
3. Si algo se ve roto: borrar el CSS personalizado y guardar → vuelve
   el tema base. No tocar bibliotecas ni usuarios para probar un tema.
