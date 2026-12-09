# Código fuente — dónde vive el logo y el branding

Verificado vía fleet-1 (GitHub API + raw, 2026-12-09 ~22:05–22:07 UTC)
contra `jellyfin/jellyfin` y `jellyfin/jellyfin-web`, rama `master`.
La versión instalada es 12.4.0; master puede estar por delante de
12.4.0 — donde hay diferencia se marca. Lo verificado en la rama
`master` en este pase lleva la cita exacta; lo que viene de espejos o
de versiones anteriores lleva su marca.

## jellyfin/jellyfin (servidor, C#/.NET)

Lista de controllers verificada vía GitHub API
(`GET /repos/jellyfin/jellyfin/contents/Jellyfin.Api/Controllers`,
50 archivos). Los relevantes:

| Archivo | Qué controla |
|---|---|
| `Jellyfin.Api/Controllers/BrandingController.cs` | `GET /Branding/Configuration`, `GET /Branding/Css`, `GET /Branding/Css.css` |
| `Jellyfin.Api/Controllers/ImageController.cs` | `GET/POST/DELETE /Branding/Splashscreen` (líneas ~1652–1770) + todas las imágenes de ítems/usuarios |
| `Jellyfin.Api/Controllers/ConfigurationController.cs` | `POST /System/Configuration/Branding` y resto de config (según PR #13756; el atributo exacto de auth NO VERIFICADO en fuente) |
| `Jellyfin.Api/Controllers/SystemController.cs` | `/System/Info`, `/System/Info/Public`, `/System/Restart`, `/System/Shutdown`, `/System/Logs` |
| `Jellyfin.Api/Controllers/PluginsController.cs` | `/Plugins`, `/Plugins/{id}/Configuration` |
| `Jellyfin.Api/Controllers/PackageController.cs` | `/Packages`, `/Repositories` |
| `Jellyfin.Api/Controllers/ScheduledTasksController.cs` | `/ScheduledTasks` |
| `Jellyfin.Api/Controllers/LibraryController.cs` | `/Library/Refresh`, `/Items` (lectura/escritura) |
| `Jellyfin.Api/Controllers/LibraryStructureController.cs` | `/Library/VirtualFolders` |
| `Jellyfin.Api/Controllers/UserController.cs` | `/Users`, `/Users/AuthenticateByName` |
| `Jellyfin.Api/Controllers/ApiKeyController.cs` | `/Auth/Keys` |
| `Jellyfin.Api/Controllers/SessionController.cs` | `/Sessions` |

### BrandingController.cs (verificado, master)

```csharp
// línea ~30: [HttpGet("Configuration")] GetBrandingOptions()
//   lee _serverConfigurationManager.GetConfiguration<BrandingOptions>("branding")
//   y devuelve BrandingOptionsDto (sin SplashscreenLocation).
// línea ~55: [HttpGet("Css")]
// línea ~56: [HttpGet("Css.css", Name = "GetBrandingCss_2")]
//   GetBrandingCss() devuelve options.CustomCss ?? string.Empty.
```

### ImageController.cs — splashscreen (verificado, master)

```
línea ~1652: [HttpGet("Branding/Splashscreen")] GetSplashscreen(tag?, format?)
  - Si !SplashscreenEnabled y el usuario no es admin → 404.
  - Si BrandingOptions.SplashscreenLocation existe en disco → sirve ese archivo.
  - Si no → <DataPath>/splashscreen.png (collage generado); si no existe → 404.
línea ~1726: [HttpPost("Branding/Splashscreen")] UploadCustomSplashscreen()
  - [Authorize(Policy = Policies.RequiresElevation)] (admin).
  - Cuerpo en base64 (GetFromBase64Stream(Request.Body)).
  - Guarda en <DataPath>/splashscreen-upload.<ext> y escribe
    BrandingOptions.SplashscreenLocation + SaveConfiguration("branding").
línea ~1763: [HttpDelete("Branding/Splashscreen")] DeleteCustomSplashscreen()
  - [Authorize(Policy = Policies.RequiresElevation)] (admin). 204.
```

### Modelo y persistencia (verificado, master)

- `MediaBrowser.Model/Branding/BrandingOptions.cs` (verbatim en este pase):

```csharp
public class BrandingOptions
{
    public string? LoginDisclaimer { get; set; }
    public string? CustomCss { get; set; }
    public bool SplashscreenEnabled { get; set; } = false;
    public string? SplashscreenLocation { get; set; }
}
```

- `Emby.Server.Implementations/Branding/BrandingConfigurationFactory.cs`:
  registra la config con clave `"branding"` → se persiste en
  `<config>/branding.xml`. (Verificado en el diff del PR #13756;
  NO VERIFICADO el archivo completo en master en este pase.)
- `Emby.Server.Implementations/AppBase/BaseConfigurationManager.cs`:
  preserva `SplashscreenLocation` al actualizar branding (PR #13756).

### Rutas en disco (Lenovo, a confirmar en vivo)

Según el kit (`REBRAND-INVESTIGACION.md` §1, NO VERIFICADO en vivo
desde esta sesión): programa `D:\Jellyfin\jellyfin`, datos/config
`D:\civer_media\` (según memoria). Confirmar con `sc qc JellyfinServer`
y con el log de arranque (`Program data path:` / `Web resources path:`).
El webdir estándar en Windows es `<programa>\jellyfin-web\`; el
datadir estándar sería `C:\ProgramData\Jellyfin\Server` — aquí la
instalación es personalizada en `D:\`, así que **no asumir rutas**.

## jellyfin-web (cliente web, React/MUI, layout Modern en 12.x)

### src/index.html (verificado, master, vía fleet-1 raw)

| Línea (master) | Contenido | Qué significa |
|---|---|---|
| 12 | `<meta name="application-name" content="Jellyfin">` | Nombre de la app (PWA/metas) |
| 18 | `<link rel="apple-touch-icon" sizes="180x180" href="../node_modules/@jellyfin/ux-web/favicons/touchicon.png">` | Ícono táctil iOS/PWA |
| 19 | `<link rel="shortcut icon" href="../node_modules/@jellyfin/ux-web/favicons/favicon.ico">` | Favicon de la pestaña |
| 20 | `<meta name="msapplication-TileImage" content="../node_modules/@jellyfin/ux-web/favicons/touchicon144.png">` | Tile de Windows |
| 23 | `<title>Jellyfin</title>` | Título inicial de la pestaña |
| 91 | `<div class="splashLogo"></div>` | Contenedor del logo de carga |

Los favicons/touch icons **no viven en `src/`**: vienen del paquete
npm `@jellyfin/ux-web` (`node_modules/@jellyfin/ux-web/favicons/`).
En el servidor instalado se sirven desde `<webdir>/` (el build copia
esos archivos al webdir; en 10.11 aparecían con hash en el nombre,
p. ej. `baba78f2...png` / `bc8d5140...ico` — en 12.x verificar el
nombre real en el webdir de la Lenovo).

### .splashLogo — NO VERIFICADO en master actual

En el espejo de `src/index.html` indexado por el buscador (versión
10.x) el bloque inline era:

```css
.splashLogo {
  animation: fadein 0.5s; width: 30%; height: 30%;
  background-image: url(assets/img/icon-transparent.png);
  background-position: center center; background-repeat: no-repeat;
  background-size: contain; position: fixed;
  top: 50%; left: 50%; transform: translate(-50%, -50%);
}
@media screen and (min-device-width: 992px) {
  .splashLogo { background-image: url(assets/img/banner-light.png); }
}
```

En el `master` actual leído vía fleet-1 (2026-12-09), el `grep
"splashLogo {"` sobre `src/index.html` **no devolvió el bloque de
estilo** (solo el `<div>` de la línea 91): el estilo se movió fuera
de `index.html` (probablemente a SCSS/React). **NO VERIFICADO** dónde
vive ahora mismo en master: candidatos `src/styles/site.scss` y el
componente de splash de React. Antes de escribir CSS que dependa de
`.splashLogo`, verificar en el bundle servido por CiverPlay
(`https://civerplay.inea.mx/web/` → buscar `splashLogo` en el CSS/JS).

### .pageTitleWithLogo / .pageTitleWithDefaultLogo (header)

- El fork `maikelthedev/jellyfin-web` (commit `9261cf3c37`,
  2026-11-20, verificado vía búsqueda) muestra el mecanismo exacto
  para rebrandear por fork: su `src/styles/branding.scss` (archivo
  **creado por el fork**, NO existe en master — verificado: `src/styles/`
  en master tiene 17 archivos SCSS y ninguno es `branding.scss`) hace:

```scss
.pageTitleWithLogo,
.pageTitleWithDefaultLogo {
    background-image: url(../assets/brand/velvetok-logo.png) !important;
}
.adminDrawerLogo img {
    content: url(../assets/brand/velvetok-logo.png);
}
```

y su `site.scss` cambia `.splashLogo` a `url(@jellyfin/ux-web/...)` →
`url(../assets/brand/velvetok-logo.png)`. Ese fork es la prueba de
que el rebrand completo por fork toca: `src/index.html` (title/metas/
favicons), `src/styles/branding.scss` (nuevo), `src/styles/site.scss`
(splash), y los imports del logo en los componentes (ver abajo).

- Componentes que importan el logo oficial (verificado en el diff del
  fork): `src/components/ResponsiveDrawer.tsx` y el header moderno
  (`src/components/AppHeader.tsx` existe en master — verificado vía
  API de contenidos) importan
  `appIcon from '@jellyfin/ux-web/icon-transparent.png'`.
  El fork los cambia a `assets/brand/velvetok-logo.png`.
- El plugin Custom Logo documenta los mismos targets: splash
  `.splashLogo`, header `.pageTitleWithDefaultLogo` (TV/legacy) y el
  logo de la toolbar en el layout por defecto, admin drawer
  `.adminDrawerLogo img`.

### config.json del web client

`jellyfin-web/config.json` (en `<webdir>/config.json`, servido como
`/web/config.json`): `menuLinks` y opciones del cliente. **NO
VERIFICADO** su contenido en 12.4.0 en este pase. Se sobrescribe en
cada update (vive en webdir) — no es sitio para persistir nada.

## Qué controla cada endpoint (resumen)

| Endpoint | Controlador / modelo | Persistencia |
|---|---|---|
| `GET /Branding/Configuration` | `BrandingController.GetBrandingOptions()` → `BrandingOptionsDto` | Lee `<config>/branding.xml` |
| `GET /Branding/Css(.css)` | `BrandingController.GetBrandingCss()` | Lee `BrandingOptions.CustomCss` |
| `POST /System/Configuration/Branding` | `ConfigurationController` → `SaveConfiguration("branding")` | Escribe `<config>/branding.xml` |
| `GET /Branding/Splashscreen` | `ImageController.GetSplashscreen()` | Lee `SplashscreenLocation` o `<DataPath>/splashscreen.png` |
| `POST /Branding/Splashscreen` | `ImageController.UploadCustomSplashscreen()` | Escribe `<DataPath>/splashscreen-upload.<ext>` + `branding.xml` |
| `DELETE /Branding/Splashscreen` | `ImageController.DeleteCustomSplashscreen()` | Borra el splash subido |
| Logo oficial / favicon / title | `jellyfin-web/src/index.html` + `@jellyfin/ux-web` + `src/styles/site.scss` | **Webdir: se pierde en cada update** |
