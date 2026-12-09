# Verificación en vivo — 2026-12-09 (API + branding)

Registro de lo que se probó de verdad, por qué vía, con qué resultado
y cuánto tardó. Nada de lo aquí anotado se da por hecho sin su línea
correspondiente. Horas en MST (UTC-7); los logs de fleet-1 salen en UTC
y se convierten restando 7 h.

## Vías probadas (resumen; detalle en `../jellyfin-rebranding/VIAS-ACCESO.md`)

| # | Vía | Comando / acción | Resultado | Tiempo |
|---|---|---|---|---|
| V1 | Egress directo terminal VM → `api.github.com` | `curl -m 15 https://api.github.com/repos/jellyfin/jellyfin` | **timeout** (curl 28) | 15,00 s |
| V2 | Egress directo terminal VM → `raw.githubusercontent.com` | `curl -m 15 .../jellyfin-web/master/src/index.html` | **timeout** (curl 28) | 15,00 s |
| V3 | Egress directo terminal VM → `jellyfin.org`, `youtube.com` | `curl -m 8` (reintento 15:0x MST) | **timeout** (000) | 8,00 s c/u |
| V4 | Egress directo vía fwdproxy `:18080` → `api.github.com` | `curl -m 10 -x http://127.0.0.1:18080 ...` | **timeout** (000) | 10,00 s |
| V5 | SSH directo VM → fleet-1 `18.119.47.244` | `ssh -i daniela-fleet.pem ec2-user@18.119.47.244` | **reseteado por el proxy de egress** (`Connection reset by 198.19.0.1:3128`) | <1 s |
| V6 | Malla Tailscale → fleet-1 | `python3 ops/mesh/mesh.py whoami fleet-1` | **OK** (`ec2-user`, `PRIV:SUDO-NOPASSWD`) | <1 s |
| V7 | fleet-1 → `civerplay.inea.mx/System/Info/Public` | `curl -m 10 https://civerplay.inea.mx/System/Info/Public` | **HTTP 200** | 0,39 s |
| V8 | fleet-1 → `api.github.com` | `curl -m 10 -o /dev/null -w ... https://api.github.com/repos/jellyfin/jellyfin` | **HTTP 200** | 0,20 s |
| V9 | fleet-1 → LAN Lenovo `192.168.1.86:8096` | `curl -m 10 http://192.168.1.86:8096/System/Info/Public` | **timeout** (000, 10 s) — fleet-1 no está en la LAN de casa | 10,00 s |
| V10 | Navegador `browser.search` / `browser.open` | Docs oficiales, GitHub web, guías | **OK** (jellyfin.org, github.com, pub.dev, foros) | — |
| V11 | Navegador `browser.open` → `raw.githubusercontent.com` | `src/index.html` en raw | **Sin texto extraíble** (no es un bloqueo: el raw no es HTML legible) | — |
| V12 | Mesh → Lenovo directo (`mesh.py whoami lenovo`) | 2026-12-09 14:14 MST (kit REBRAND-INVESTIGACION.md) | **Colgado 60 s, sin salida** (sin ruta verificada desde esta VM en ese momento) | 60 s |

> Redacción correcta (orden Rubén 14:50 MST): **egress directo desde
> terminal con timeout, no falta de internet general**. La búsqueda web,
> el navegador y el chat funcionan. Lo que funcionó para llegar a
> internet "de verdad" fue la malla → fleet-1 (V6–V8).

## Probes contra CiverPlay 12.4.0 (vía fleet-1, 2026-12-09 ~22:04–22:07 UTC = 15:04–15:07 MST)

| Endpoint | Resultado |
|---|---|
| `GET /System/Info/Public` | **200, 0,39 s.** `{"LocalAddress":"http://127.0.0.1:8096","ServerName":"CiverPlay","Version":"12.4.0","ProductName":"Jellyfin Server","OperatingSystem":"","Id":"7752a01bf622422ca345a4e9c6fc4ceb","StartupWizardCompleted":true}` |
| `GET /Branding/Configuration` | **200, 0,33 s, sin auth.** `{"LoginDisclaimer":"","CustomCss":"","SplashscreenEnabled":true}` → sin aviso legal, sin Custom CSS, splash activado |
| `GET /Branding/Css.css` | **200, 0,35 s, 0 B, sin auth** → sin Custom CSS aplicado |
| `GET /Branding/Splashscreen?format=jpg` | **200, 0,52 s, 850.765 B, image/jpeg** → hay splash servido (no se distingue si es subido o generado sin comparar hash) |
| `HEAD /Branding/Splashscreen` | **405** (`Allow: DELETE, GET, POST`) — HEAD no permitido |
| `GET /System/Info` (sin auth) | **401, 0,33 s** → auth exigida, como corresponde |
| `GET /openapi.json`, `/api/openapi.json`, `/swagger/v1/swagger.json` | **404** en los tres (el spec auto-servido no vive ahí; la 1ª ruta candidata `/api-docs/swagger.json` no quedó registrada por el corte de salida — NO VERIFICADO) |
| `GET /System/Info/Public` por LAN desde fleet-1 | timeout (V9) — la vía pública es la que responde |

Notas:
- La respuesta pública pasa por Cloudflare (`server: cloudflare`,
  `cf-ray` en cabeceras): `civerplay.inea.mx` está detrás de Cloudflare.
- El `Id` del servidor (`7752a01b...`) es el `ServerId` que usan los
  clientes para identificar a CiverPlay.

## Fuente (GitHub, vía fleet-1)

| Archivo | Resultado |
|---|---|
| `jellyfin/jellyfin-web` `src/index.html` (master, raw) | **OK.** Líneas verificadas: 12 (`application-name`), 18–20 (touchicon/favicon/TileImage desde `@jellyfin/ux-web/favicons/`), 23 (`<title>Jellyfin</title>`), 91 (`<div class="splashLogo">`). El bloque de estilo `.splashLogo {` **no** está ya en `index.html` (se movió; destino NO VERIFICADO). |
| `jellyfin/jellyfin-web` `src/styles/` (API contents) | **OK.** 17 archivos SCSS; **no existe `branding.scss` en master** (es un archivo del fork velvetok). |
| `jellyfin/jellyfin-web` `src/components/` (API contents) | **OK.** Existen `AppHeader.tsx` y `ResponsiveDrawer.tsx` (los que importan el logo en el fork). |
| `jellyfin/jellyfin` `Jellyfin.Api/Controllers/` (API contents) | **OK.** 50 controllers, incluidos `BrandingController.cs`, `ImageController.cs`, `SystemController.cs`, `PluginsController.cs`, `PackageController.cs`, `ScheduledTasksController.cs`, `LibraryController.cs`, `UserController.cs`, `ApiKeyController.cs`. |
| `jellyfin/jellyfin` `BrandingController.cs` (master, raw) | **OK.** `GetBrandingOptions` `[HttpGet("Configuration")]` (línea ~30), `GetBrandingCss` `[HttpGet("Css")]` + `[HttpGet("Css.css")]` (líneas ~55–56). |
| `jellyfin/jellyfin` `ImageController.cs` (master, raw) | **OK.** Splashscreen GET (~1652), POST con `RequiresElevation` (~1726), DELETE (~1763); cuerpo base64; guarda en `<DataPath>/splashscreen-upload.<ext>`. |
| `jellyfin/jellyfin` `MediaBrowser.Model/Branding/BrandingOptions.cs` (master, raw) | **OK, verbatim.** 4 campos: `LoginDisclaimer`, `CustomCss`, `SplashscreenEnabled = false`, `SplashscreenLocation`. |
| GitHub code search (`DisableLegacyAuthorization`) | **401** (exige autenticación) → afirmación sobre auth legacy NO VERIFICADA. |

## NO VERIFICADO (con causa)

1. Cuerpos de respuesta de endpoints autenticados (sin API key en este
   pase; no se pidió ni se inventó ninguna credencial).
2. `POST /System/Configuration/Branding` en 12.4.0 (escritura; no se
   ejecutó nada contra producción).
3. `DisableLegacyAuthorization` en Jellyfin 12 (búsqueda de código
   GitHub 401 sin token; fuente secundaria mothermachine.ai).
4. Rutas reales en la Lenovo (`D:\Jellyfin\jellyfin`,
   `D:\civer_media\`, webdir, datadir): sin acceso verificado a la
   Lenovo desde esta sesión en el momento del kit (14:14 MST) y sin
   reintento posterior por malla a Lenovo en este pase — la verificación
   se hizo por la vía pública (fleet-1 → civerplay.inea.mx).
5. Ubicación actual del estilo `.splashLogo` en master de jellyfin-web
   (salió de `index.html`; candidatos `site.scss`/React sin confirmar).
6. Contenido de `jellyfin-web/config.json` en 12.4.0.
7. Atributo de auth exacto de `POST /System/Configuration/Branding`
   y de los endpoints de escritura de plugins/tasks (salvo splashscreen,
   verificado `RequiresElevation`).
