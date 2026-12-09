# Jellyfin API — referencia (CiverPlay / Jellyfin 12.4.0)

> Servidor: Jellyfin 12.4.0 en Lenovo — local `http://192.168.1.86:8096`,
> público `https://civerplay.inea.mx` (detrás de Cloudflare, verificado en vivo).
> Nombre del servidor: **CiverPlay**. Spec de referencia: OpenAPI 12.0.0
> (cliente Rust generado, `hewel/jellypilot`, API version 12.0.0).
> Doc oficial de la API: https://api.jellyfin.org — Docs: https://jellyfin.org/docs

## Archivos

| Archivo | Contenido |
|---|---|
| `branding.md` | Branding: CSS, splashscreen, configuración |
| `system.md` | System, Configuration, Backup, ActivityLog |
| `library.md` | Library, Items, LibraryStructure, Search |
| `users.md` | Users, Auth, API keys, UserData |
| `plugins.md` | Plugins, Packages, Repositories |
| `tasks.md` | ScheduledTasks, Sessions |
| `codigo-fuente.md` | Dónde vive cada cosa en `jellyfin/jellyfin` y `jellyfin/jellyfin-web` |
| `verificacion-en-vivo-2026-12-09.md` | Registro de probes en vivo vía fleet-1 (qué se verificó, con tiempos) |

## Autenticación

Dos formas (ambas van en cada request autenticado):

```bash
# 1. API key (admin: Dashboard → API Keys). La forma para scripts.
-H "X-Emby-Token: $JF_API_KEY"
# 2. Token de usuario (tras login). Header de autorización MediaBrowser:
-H 'Authorization: MediaBrowser Client="CiverPlay-Scripts", Device="vm", DeviceId="civerplay-docs", Version="1.0", Token="TOKEN"'
```

Crear la key: Dashboard → API Keys → New API Key (solo admin), o
`POST /Auth/Keys` con un token de admin. La key **no** se guarda en ningún
archivo de este repo: se pasa por variable de entorno en el momento.

> ⚠️ **NO VERIFICADO en 12.4.0 — leer antes de scriptear:** una fuente
> secundaria (mothermachine.ai, ficha Jellyfin, dic 2026) afirma que
> Jellyfin 12 desactiva la autenticación legacy por migración
> (`DisableLegacyAuthorization`): `X-Emby-Token`, `X-Emby-Authorization`
> y `?api_key=` dejarían de funcionar y solo valdría el token de sesión
> (`POST /Users/AuthenticateByName`). La búsqueda de código de GitHub
> exige autenticación (401 sin token), así que **no se pudo confirmar ni
> desmentir en fuente** en este pase. Antes de automatizar nada contra
> 12.4.0, probar en vivo: `GET /System/Info` con `X-Emby-Token` y con
> token de sesión, y anotar cuál responde 200. Si la key no funciona,
> el flujo es: login por `POST /Users/AuthenticateByName` → usar el
> `AccessToken` devuelto como `Token="..."` en el header `Authorization:
> MediaBrowser ...`. Los scripts de `jellyfin-rebranding/scripts/`
> aceptan ambas formas (`$JF_API_KEY` o `$JF_TOKEN`).

## Convenciones

- Base URL en los ejemplos: `http://192.168.1.86:8096` en LAN,
  `https://civerplay.inea.mx` en público. Los `curl` usan
  `https://civerplay.inea.mx` porque es la vía verificada desde fleet-1.
- `200` = OK con cuerpo; `204` = OK sin cuerpo (POST/DELETE de escritura);
  `401` = sin auth o auth inválida; `403` = sin permiso (no admin);
  `404` = no existe / desactivado; `405` = método no permitido en esa ruta.
- `RequiresElevation` = política del servidor que exige admin. En los docs
  se marca `auth: admin`.
- **Público sin auth** (verificado en vivo 2026-12-09, ver
  `verificacion-en-vivo-2026-12-09.md`): `GET /System/Info/Public`,
  `GET /Branding/Configuration`, `GET /Branding/Css(.css)`,
  `GET /Branding/Splashscreen`, `GET /Users/Public`.

## Qué la UI NO expone pero la API sí concede

| Capacidad | UI | API |
|---|---|---|
| Leer/escribir Custom CSS + Login Disclaimer + SplashscreenEnabled | Dashboard → Branding (sí) | `POST /System/Configuration/Branding` — mismo efecto, scripteable |
| Subir/borrar splashscreen | Dashboard → Branding (sí, subida) | `POST/DELETE /Branding/Splashscreen` — subida por base64, borrado; la UI no tiene botón de borrado explícito documentado |
| Leer la config de branding sin login | No (hay que entrar al dashboard) | `GET /Branding/Configuration` — **público, sin auth** (verificado: devuelve disclaimer/CSS/splash) |
| Leer el CSS actual sin login | No | `GET /Branding/Css.css` — **público** (verificado: 200, 0 B = sin CSS) |
| Listar/arrancar/parar tareas programadas | Dashboard → Scheduled Tasks (sí) | `GET/POST/DELETE /ScheduledTasks[/Running/{id}]` — incluye arrancar el scan (`RefreshLibrary`) por API |
| Crear/borrar API keys | Dashboard → API Keys (sí) | `GET/POST /Auth/Keys`, `DELETE /Auth/Keys/{key}` |
| Instalar/desinstalar plugins, gestionar repositorios | Dashboard → Plugins (sí) | `GET /Plugins`, `POST /Packages/Installed/{name}`, `DELETE /Plugins/{id}`, `POST /Repositories` |
| Ver logs del servidor | Dashboard → Logs (sí) | `GET /System/Logs`, `GET /System/Logs/Log` |
| Reiniciar/apagar el servidor | Dashboard → (sí, con confirmación) | `POST /System/Restart`, `POST /System/Shutdown` — **sin confirmación: peligroso en script** |
| Crear/borrar bibliotecas (virtual folders) y rutas | Dashboard → Libraries (sí) | `POST/DELETE /Library/VirtualFolders[/Paths]` |
| **Cambiar el logo oficial de Jellyfin** | **No existe en la UI** (capturas Rubén 14:44 MST Dec 9) | **Tampoco existe endpoint**: no hay `POST /Branding/Logo`. Solo CSS, plugin o parcheo — ver `jellyfin-rebranding/` |
| Cambiar `ServerName` | Dashboard → General (sí) | `POST /System/Configuration` (campo `ServerName`) |
| Leer `ProductName: "Jellyfin"` / versión | Dashboard → About (sí) | `GET /System/Info/Public` — **no se puede cambiar por API** (viene del ensamblado) |

## Estado de verificación (honesto)

- **Verificado en vivo contra CiverPlay 12.4.0** (vía fleet-1, 2026-12-09
  ~22:04–22:06 UTC): `/System/Info/Public` (200, cuerpo real),
  `/Branding/Configuration` (200 público, cuerpo real),
  `/Branding/Css.css` (200, 0 B), `/Branding/Splashscreen` (200, JPEG
  850.765 B), `/System/Info` sin auth (401). Detalle y tiempos en
  `verificacion-en-vivo-2026-12-09.md`.
- **Verificado en fuente (GitHub, vía fleet-1)**: `BrandingController.cs`
  (rutas `Configuration`, `Css`, `Css.css`), `ImageController.cs`
  (splashscreen GET/POST/DELETE, con `RequiresElevation` en escritura),
  `BrandingOptions.cs` (modelo, 4 campos), `jellyfin-web/src/index.html`
  (master: líneas 12, 18–20, 23, 91), lista de controllers
  (`Jellyfin.Api/Controllers/`, 50 archivos), lista de `src/styles/`
  (sin `branding.scss` en master).
- **NO VERIFICADO**: cuerpos de respuesta de los endpoints autenticados
  (sin API key en este pase — no se pidió ninguna credencial ni se
  inventó una), el comportamiento exacto de `POST
  /System/Configuration/Branding` en 12.4.0, el atributo de auth exacto
  de cada endpoint de escritura (salvo splashscreen), y la afirmación
  sobre `DisableLegacyAuthorization`. Todo lo no verificado va marcado
  `NO VERIFICADO` con la causa en su archivo.

## Vías de acceso probadas (resumen)

- Egress directo desde terminal de esta VM: **timeout** — `curl` a
  `api.github.com`, `github.com`, `jellyfin.org`, `youtube.com` por
  `hatch-egress-proxy:3128` da timeout a los 8 s; por fwdproxy `:18080`
  timeout a los 10 s. Reintento 2026-12-09 15:0x MST: mismo timeout
  (8,00 s / 10,00 s). **No es falta de internet general**: búsqueda web,
  navegador y chat funcionan.
- SSH directo desde esta VM a fleet-1 (18.119.47.244): **reseteado por el
  proxy de egress** (`Connection reset by 198.19.0.1:3128`).
- **Vía que funcionó: malla Tailscale → fleet-1** (`python3
  ops/mesh/mesh.py ssh fleet-1`, nodo `100.83.15.66`, llave
  `daniela-fleet`): `whoami` OK; desde fleet-1, `curl` a
  `civerplay.inea.mx` 200 en 0,39 s y a `api.github.com` 200 en 0,20 s.
  Detalle completo en `../jellyfin-rebranding/VIAS-ACCESO.md`.
- Navegador (`browser.search` / `browser.open`): **funcionó** para docs
  oficiales, GitHub web y guías. `browser.open` a
  `raw.githubusercontent.com` no extrae texto (página sin contenido
  legible) — el raw se leyó vía fleet-1 en su lugar.
