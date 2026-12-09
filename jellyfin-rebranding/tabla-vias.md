# (b) Lo que la UI NO permite y CÓMO hacerlo igual

Tabla maestra UI vs API vs CSS vs parcheo vs proxy. Rutas exactas de
archivos a sustituir en `jellyfin-web`, Custom CSS, Branding API y
opción plugin. Fuentes: `../jellyfin-docs/api/codigo-fuente.md`
(verificado en fuente vía fleet-1) y kit
`REBRAND-INVESTIGACION.md` §1–§4.

## Tabla maestra

| Pieza visible | UI oficial | API | Custom CSS | Plugin (middleware) | Parcheo webdir / proxy |
|---|---|---|---|---|---|
| **Logo del header** (triángulo + "Jellyfin") | ❌ No hay campo de logo | ❌ No hay endpoint de logo | ⚠️ Parcial: cambia la imagen de fondo (`.pageTitleWithLogo`, `.pageTitleWithDefaultLogo`), no el texto | ✅ **Custom Logo**: logo + header text (`CiverPlay.com` / sin texto). **Jellyfin Enhanced**: `icon-transparent.png` | Parcheo: sustituir `<webdir>/assets/img/icon-transparent.png` + el import en el bundle. Proxy: `sub_filter` no cambia imágenes binarias |
| **Texto "Jellyfin" junto al logo** | ❌ | ❌ | ⚠️ Se puede ocultar (`font-size: 0`) y poner `::after { content: "CiverPlay.com" }` (lo hace `rebrand-persistent.css`) | ✅ Custom Logo lo cambia o lo quita de verdad (header text) | Parcheo: editar el bundle JS (frágil, cambia en cada build). Proxy: `sub_filter` sobre el HTML/JS servido |
| **Splash / logo de carga** | ✅ Subir imagen 16:9 (ver `ui-oficial.md`) | ✅ `POST /Branding/Splashscreen` (base64) | ⚠️ Refuerzo: `.splashLogo { background-image: ... }` | ✅ Custom Logo (splash) / JE (`banner-light.png`, `banner-dark.png`) | Parcheo: `<webdir>/assets/img/banner-light.png` y `banner-dark.png` |
| **Favicon (pestaña)** | ❌ (en algunas versiones el logo de Branding lo cambia; en 12.4.0 NO VERIFICADO) | ❌ | ❌ El CSS no cambia el favicon | ✅ Custom Logo (favicon + apple-touch + tile). JE (`favicon.ico`) | Parcheo: `<webdir>/favicon.ico` (en 10.11 el nombre llevaba hash, p. ej. `bc8d5140...ico`; en 12.x verificar el nombre real en el webdir) |
| **Touch icons / PWA** | ❌ | ❌ | ❌ | ✅ JE (`apple-touch-icon.png` 180×180; variantes 72/114/144/512) / Custom Logo | Parcheo: `<webdir>/touchicon*.png` + `<webdir>/manifest.json` |
| **`<title>Jellyfin</title>`** | ❌ | ❌ | ❌ | ❌ (Custom Logo: usar ServerName; el título lo pone el cliente con `ServerName=CiverPlay` tras cargar) | Parcheo: `<webdir>/index.html` línea 23. Proxy: `sub_filter '<title>Jellyfin</title>' '<title>CiverPlay</title>'` |
| **Meta `application-name`, `og:title`, `og:site_name`** | ❌ | ❌ | ❌ | ❌ | Parcheo: `<webdir>/index.html` línea 12 y og tags. Proxy: `sub_filter` |
| **Drawer de admin / menú principal** | ❌ | ❌ | ⚠️ `.adminDrawerLogo img` (legacy; en Modern verificar) | ✅ Custom Logo (admin drawer logo) | Parcheo: mismo `icon-transparent.png` |
| **Login: fondo + botones + tarjetas** | ⚠️ Solo vía Custom CSS (no hay "tema" en Branding) | ✅ Vía `CustomCss` en `POST /System/Configuration/Branding` | ✅ `custom.css` / `rebrand-persistent.css` del kit | — | — |
| **Página About ("Jellyfin 12.4.0")** | ❌ | ❌ (`ProductName` viene del ensamblado) | ⚠️ Se puede ocultar la página con CSS/JS, pero la API seguirá diciendo Jellyfin | ❌ | ❌ (sin fork no se cambia) |
| **Apps nativas (Android TV, Swiftfin, Roku, Kodi)** | ❌ | ❌ | ❌ (no cargan CSS ni plugins de branding) | ❌ | ❌ (solo fork/rebuild de cada app) |
| **DLNA (Xbox 360)** | ✅ Nombre por ServerName | ✅ `POST /System/Configuration` (`ServerName`) | — | — | — (DLNA no transmite logo, solo nombre) |

## Rutas exactas (jellyfin-web, en el servidor instalado)

`<webdir>` = carpeta del web client en la Lenovo. Según el kit (a
confirmar en vivo con `sc qc JellyfinServer` + log de arranque):
`D:\Jellyfin\jellyfin\jellyfin-web\`. **NO inventar la ruta**: si el
webdir real es otro, adaptar.

| Archivo en `<webdir>/` | Qué es | Servido como |
|---|---|---|
| `index.html` | `<title>Jellyfin</title>` (línea 23), `<meta name="application-name" content="Jellyfin">` (línea 12), favicon/touch icons (líneas 18–20), `<div class="splashLogo">` (línea 91) | `/web/index.html` |
| `favicon.ico` | Favicon de la pestaña | `/web/favicon.ico` |
| `touchicon.png`, `touchicon72.png`, `touchicon114.png`, `touchicon144.png`, `touchicon512.png` | Íconos táctiles / PWA / tile | `/web/touchicon*.png` |
| `manifest.json` | Manifiesto PWA | `/web/manifest.json` |
| `config.json` | `menuLinks` y opciones del web client | `/web/config.json` |
| `assets/img/icon-transparent.png` | Logo oficial (header, drawer, splash en móvil) | `/web/assets/img/icon-transparent.png` (en 12.x el bundle puede usar nombre con hash — verificar en el webdir real) |
| `assets/img/banner-light.png`, `assets/img/banner-dark.png` | Logo de carga en escritorio (≥992 px: light; resto: icon) | `/web/assets/img/banner-light.png` |
| Bundles JS (`*.js` con hash) | Imports del logo: `AppHeader.tsx` / `ResponsiveDrawer.tsx` importan `@jellyfin/ux-web/icon-transparent.png` | — (se regeneran en cada build) |

Origen de los assets en el repo: los favicons/touch icons vienen del
paquete npm `@jellyfin/ux-web` (`node_modules/@jellyfin/ux-web/favicons/`),
no de `src/` de jellyfin-web. En el servidor instalado ya están
copiados al webdir por el build.

## Las 4 vías, comparadas

### Vía 1 — Branding nativo + API (recomendado, base)

- Qué: aviso legal + splash 16:9 + Custom CSS (ver `ui-oficial.md`).
- Persistencia: **sí** (`<config>/branding.xml`, splash en datos).
- Coste: cero plugins, cero parcheo.
- Límite: no toca logo oficial, favicon, título ni metas.

### Vía 2 — Plugin con middleware (recomendado, dueño del logo)

**Opción 2a — Custom Logo** (WimWamWom/jellyfin-plugin-custom-logo,
GPL-3.0, Jellyfin 12.0+):

- Instalación: Dashboard → Plugins → Repositories →
  `https://raw.githubusercontent.com/WimWamWom/jellyfin-plugin-custom-logo/main/manifest.json`
  → Catalog → instalar → reiniciar. O por API (`plugins.md`).
- Config: página propia en el dashboard; logo por URL o subida;
  header text `CiverPlay.com` o "No text" (**recomendado "No text"**:
  el slim ya dice "CiverPlay.com"; poner texto duplicaría la marca).
- Targets (cada uno con su interruptor): splash `.splashLogo`, header
  `.pageTitleWithDefaultLogo` + toolbar, header text, admin drawer,
  favicon + apple-touch + tile.
- Cómo funciona: middleware que inyecta en el HTML en cada request,
  **sin escribir en el webdir** → sobrevive al update. Si el plugin
  deja de cargar tras un update mayor, fallback a capas 1+3 y se
  reinstala la build para la nueva ABI.
- Config en disco: `<datadir>/plugins/configurations/Jellyfin.Plugin.CustomLogo/`
  (nombre exacto a confirmar en vivo).

**Opción 2b — Jellyfin Enhanced, Custom Branding** (n00bcodr; solo si
ya está instalado):

- Extras → Custom Image Assets; slots de nombres fijos:
  `icon-transparent.png` (512×512), `banner-light.png` /
  `banner-dark.png` (= slim), `favicon.ico`, `apple-touch-icon.png`
  (180×180). Límite 10 MiB por subida, PNG para PNG, ICO para favicon.
- Archivos en
  `<datadir>/plugins/configurations/Jellyfin.Plugin.JellyfinEnhanced/custom_branding/`.
- Middleware propio; "survives Jellyfin server and web updates"
  (docs JE). `DisableBrandingMiddleware=false` por defecto.
- **No usar 2a y 2b a la vez para el mismo asset.** Elegir UN dueño
  del logo (recomendado: Custom Logo, porque es su única función).

### Vía 3 — Custom CSS (refuerzo, nunca la única capa)

- `rebrand-persistent.css` del kit (después de JellyFlix). Cubre
  header con el slim, ocultar el texto "Jellyfin", splash/login,
  botones y fondo neón. La variable `--civerplay-logo-url` apunta por
  defecto a `/Branding/Splashscreen?format=jpg` (sobrevive a updates).
- Límites: Jellyfin 12 renderiza el CSS de Branding solo en páginas
  de usuario, no en admin (documentado por jellycanvas — para el admin
  haría falta File Transformation / middleware JE). Y si Jellyfin
  renombra clases en un update, algunos selectores dejan de aplicar
  (el plugin sigue cubriendo logo/favicon/splash).
- El CSS es **no soportado oficialmente**: si rompe algo, borrar el
  campo y guardar vuelve al tema por defecto.

### Vía 4 — Parcheo del webdir / reverse proxy (último recurso)

**Parcheo del webdir (plan B, NO persistente):**

```powershell
# EN LA LENOVO, tras snapshot. Sustituir (con respaldo previo):
#   <webdir>\assets\img\icon-transparent.png  <- assets\logo-512.png (o app-icon-512.png)
#   <webdir>\assets\img\banner-light.png      <- assets\logo-horizontal-slim.png
#   <webdir>\assets\img\banner-dark.png       <- assets\logo-horizontal-slim-blanco.png
#   <webdir>\favicon.ico                      <- assets\favicon.ico
#   <webdir>\touchicon*.png                   <- assets\touchicon*.png del kit
#   <webdir>\index.html                       <- editar <title> y metas (líneas 12, 23)
# Reiniciar solo el servicio Jellyfin si hace falta. Ctrl+F5.
# El próximo update de Jellyfin BORRA todo esto sin aviso:
# reponer con scripts/reapply-branding.ps1 del kit.
```

**Reverse proxy (refuerzo, persistente porque vive fuera de Jellyfin):**

- Solo si hace falta tapar lo que queda (`<title>`, metas og, algún
  texto residual). En **nginx**: `sub_filter` sobre `index.html`
  (ejemplo comunitario: gist `slikts/a2035246e462ac2bcd3acbe08689a266`).
  En **Caddy** no hay `sub_filter` nativo (haría falta plugin/middleware).
- **NO VERIFICADO** qué proxy sirve `civerplay.inea.mx`: la respuesta
  pública trae `server: cloudflare` (verificado en vivo), así que hay
  Cloudflare por delante; el proxy de origen (Caddy/nginx/en la Lenovo)
  está pendiente de verificar. **No inventar la config del proxy sin
  saber cuál es.**

### Vía 5 — Fork de jellyfin-web (fuera de alcance, referencia)

El fork `maikelthedev/jellyfin-web` (commit `9261cf3c37`) es la prueba
de cómo se hace un rebrand total por fork: `src/styles/branding.scss`
(nuevo, con `.pageTitleWithLogo` / `.pageTitleWithDefaultLogo` /
`.adminDrawerLogo img` / `.splashLogo`), `src/styles/site.scss`
(splash), `src/index.html` (title/metas/favicons), imports en
`ResponsiveDrawer.tsx` y `AppHeader.tsx`, script
`scripts/generate-brand-icons.sh` que regenera todos los iconos desde
una imagen maestra. Es el camino si algún día se quiere el 100%
(incluidas metas y About), a costa de mantener un fork y rebuilds.
**No se hace en este pase.**
