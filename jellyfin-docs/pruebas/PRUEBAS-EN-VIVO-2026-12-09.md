# Pruebas COMPLETAS en vivo — Jellyfin CiverPlay — 2026-12-09

Orden Rubén 15:13 MST Dec 9. **Solo lectura** (únicamente GET; nada escrito, borrado, cambiado, escaneado ni reiniciado; no se tocó CiverCode).
Vía: `python3 ops/mesh/mesh.py ssh fleet-1` desde `~/workspace/kaggle-models-monorepo` (egress total desde fleet-1).
Horas: 15:22–15:31 MST (22:22–22:31 UTC). Tiempos reales medidos con `curl -w %{time_total}` en fleet-1.

Servidor: **CiverPlay 12.4.0**, `ServerId 7752a01bf622422ca345a4e9c6fc4ceb`, pública `https://civerplay.inea.mx` (detrás de Cloudflare: `server: cloudflare`, `cf-ray` en cabeceras), LAN Lenovo `http://192.168.1.86:8096`.

Resultados crudos: [`resultados-2026-12-09.json`](resultados-2026-12-09.json) (44 endpoints).
Cuerpos/cabeceras/errores tal cual llegaron: `crudo-2026-12-09/jfprobe-20261209/` (fase 1, 53 archivos) y `crudo-2026-12-09/jfprobe2-20261209/` (fase 2: manifest, 3 SCPD, fuentes GH).
Scripts ejecutados en fleet-1: `probe-jellyfin-20261209.sh`, `probe2-jellyfin-20261209.sh`.

## Resumen: 44 probes

| Código | Cantidad | Qué significa |
|---|---|---|
| 200 | 29 | Público y sirviendo |
| 401 | 7 | Existe, exige auth (correcto) |
| 404 | 3 | Ruta que no existe |
| 405 | 1 | GET no permitido (es POST) |
| 000 (timeout 20 s) | 4 | LAN desde fleet-1: sin ruta |

## Tabla maestra (pública `https://civerplay.inea.mx`)

| Endpoint | Código | Tiempo | Qué hace / qué devuelve |
|---|---|---|---|
| `GET /System/Info/Public` | 200 | 0,34 s | `ServerName: CiverPlay`, `Version: 12.4.0`, `ProductName: Jellyfin Server`, `Id: 7752a01b…`, `StartupWizardCompleted: true`, `LocalAddress: http://127.0.0.1:8096`, `OperatingSystem: ""`. 207 B |
| `GET /Branding/Configuration` | 200 | 0,13 s | `{"LoginDisclaimer":"","CustomCss":"","SplashscreenEnabled":true}`. Sin aviso legal, **sin Custom CSS**, splash activado. 64 B |
| `GET /Branding/Css.css` | 200 | 0,05 s | **0 B**: no hay Custom CSS aplicado |
| `GET /Branding/Splashscreen?format=jpg` | 200 | 0,39 s | `image/jpeg`, **850.765 B**, sha256 `4aaa1eec…80fe9`, `last-modified: 22:05:11 GMT` (15:05:11 MST, hoy). Hay splash subido |
| `GET /Library/GetVirtualFolders` | **404** | 0,13 s | 0 B. Ruta antigua retirada (ver §404) |
| `GET /Library/VirtualFolders` | 401 | 0,12 s | Ruta vigente; exige auth |
| `GET /Library/GetVirtualFolders/` | 404 | 0,13 s | La slash final no la resucita |
| `GET /Library/Media/Updated` | 405 | 0,14 s | GET no permitido (es POST) |
| `GET /Search/Hints?SearchTerm=Civer…` | 401 | 0,15 s | Búsqueda exige auth |
| `GET /dlna/7752a01b…/description.xml` | 200 | 0,15 s | DLNA vivo (ver §DLNA). 3.712 B |
| `GET /Sessions` | 401 | 0,13 s | No hay sesiones públicas |
| `GET /Plugins` | 401 | 0,15 s | Lista de plugins exige auth |
| `GET /ScheduledTasks` | 401 | 0,14 s | Tareas exigen auth |
| `GET /web/index.html` | 200 | 0,15 s | Cliente web **stock Jellyfin** (ver §web). 5.441 B |
| `GET /System/Info` | 401 | 0,13 s | Como se esperaba |
| `GET /Users` | 401 | 0,14 s | Como se esperaba |
| `GET /Users/Public` | 200 | 0,14 s | **2 usuarios sin login** (ver §usuarios). 4.284 B |
| `GET /api-docs/swagger.json` | 404 | 0,13 s | El spec OpenAPI no vive ahí |
| `GET /web/manifest.json` | 200 | 0,64 s | `name: Jellyfin`, `theme #101010`, iconos favicons 72/114/144/512. Stock |
| `GET /web/serviceworker.js` | 200 | 0,04 s | 762 B |

Tiempos de la fase 1: segunda medición (re-probe 22:24 UTC); la primera corrida dio los mismos códigos.

## LAN desde fleet-1: 4× timeout (esperado, con evidencia)

| Endpoint LAN `http://192.168.1.86:8096…` | Código | Tiempo | Error |
|---|---|---|---|
| `/System/Info/Public` | 000 | 20,00 s | `curl_rc=28` timeout |
| `/dlna/7752a01b…/description.xml` | 000 | 20,00 s | `curl_rc=28` timeout |
| `/web/index.html` | 000 | 20,00 s | `curl_rc=28` timeout |
| `/Branding/Configuration` | 000 | 20,00 s | `curl_rc=28` timeout |

fleet-1 **no está en la LAN de casa** (confirma V9 de `api/verificacion-en-vivo-2026-12-09.md`). La única vía que responde es la pública `https://civerplay.inea.mx`. La LAN 192.168.1.86:8096 solo se puede probar desde dentro de casa (Lenovo/HP One/ASUS), no desde fleet-1.

## El 404 de GetVirtualFolders — resuelto contra el código fuente

`GET /Library/GetVirtualFolders` da **404 y no 401**, a diferencia de todos los demás endpoints con auth. Verificado por fuente en esta misma pasada (vía fleet-1, GitHub público):

- `jellyfin/jellyfin` master `Jellyfin.Api/Controllers/LibraryController.cs` (200, 43.357 B): **cero menciones de `VirtualFolder`**.
- `LibraryStructureController.cs` (200, 19.658 B), línea 35: `[Route("Library/VirtualFolders")]`, línea 74: `GetVirtualFolders()`.
- `GET /Library/VirtualFolders` en CiverPlay da **401** — es la ruta vigente y exige auth.

Conclusión: la ruta antigua está retirada en el servidor actual; no es un fallo de auth ni de permisos.

## DLNA — vivo y completo por el puerto 8096

`GET /dlna/7752a01b…/description.xml` → **200, 3.712 B**, sha256 `4661ac8e…68a23`:

```xml
<friendlyName>CiverPlay</friendlyName><manufacturer>Jellyfin</manufacturer>
<modelName>Jellyfin Server</modelName><modelNumber>01</modelNumber>
<dlna:X_DLNADOC>DMS-1.50</dlna:X_DLNADOC><dlna:X_DLNADOC>M-DMS-1.50</dlna:X_DLNADOC>
<UDN>uuid:7752a01bf622422ca345a4e9c6fc4ceb</UDN>
```

- Servicios (3): `ContentDirectory:1`, `ConnectionManager:1`, `X_MS_MediaReceiverRegistrar:1` (este último es compatibilidad Windows/Xbox).
- SCPD, todos 200: `contentdirectory.xml` (7.868 B, acciones `Browse`, `Search`, `GetSearchCapabilities`, `GetSortCapabilities`, `GetSystemUpdateID`), `connectionmanager.xml` (4.658 B), `mediareceiverregistrar.xml` (2.500 B).
- Iconos DLNA, todos 200: `logo240.png` (13.339 B) / `logo240.jpg` (11.483 B), `logo120.png` (6.201 B) / `logo120.jpg` (5.337 B), `logo48.png` (2.263 B) / `logo48.jpg` (1.839 B).
- El DLNA usa el **mismo puerto HTTP 8096** para description/SCPD/iconos. El descubrimiento SSDP es UDP 1900 multicast y **no es testeable con curl** (no verificado por esta vía; tampoco se escaneó ningún puerto).
- Qué NO hace: el description no lista contenido ni bibliotecas; para eso la Xbox usa `Browse` del ContentDirectory. Que la Xbox 360 vea "CiverPlay" sigue pendiente de verificación física en la LAN de casa.

## Web client — stock Jellyfin, el rebranding NO llegó aquí

`GET /web/index.html` (5.441 B, sha256 `dda2b56c…c0d6`):

- `<title>Jellyfin</title>`, `application-name: Jellyfin`, `theme-color #202020`, `<div class="splashLogo">`.
- Bundles con hash `?d66e3c0638b9381c83a7` (`runtime`, `node_modules.@jellyfin.sdk`, `@mui.*`, `lodash-es`, `react`, `main.jellyfin`).
- `manifest.json`: `name: Jellyfin`, `short_name: Jellyfin`, `theme_color #101010`, `background_color #101010`.
- Logos servidos por el web client, todos 200 y todos stock (nombres con hash del build, sin rastro de CiverPlay):
  `touchicon.f5bbb798…png` (8.515 B), `favicon.bc8d5140…ico` (6.830 B), `touchicon144.39209dd2…png` (7.479 B),
  `favicons/touchicon72.png` (3.516 B), `touchicon114.png` (5.701 B), `touchicon144.png` (7.479 B — mismo archivo que el hasheado), `touchicon512.png` (25.694 B).
- Lo único con marca CiverPlay en lo público es: `ServerName: CiverPlay`, `friendlyName` DLNA `CiverPlay` y el splash JPEG subido (850.765 B, modificado hoy 15:05 MST — coincide con el trabajo del logo #3 aprobado 14:00 MST, pero sin comparar el hash con el archivo del kit **no se puede afirmar** que el splash servido sea ese logo).
- Los iconos DLNA (`logo240.png` etc.) tampoco se pueden atribuir al leoncito sin comparar su hash con el stock o con el kit. El agente def12bfe (15:31 MST) está mapeando los lugares del logo en el código fuente; estos datos son su línea base.

## Usuarios públicos — lo que la API muestra y la UI no

`GET /Users/Public` → **200, 4.284 B, 2 usuarios**:

| Usuario | Admin | Contraseña | AutoLogin | Último login | Idioma audio / subtítulos |
|---|---|---|---|---|---|
| `admin` | sí | sí | sí | **2026-12-09T21:42:47Z (14:42:47 MST, hoy)** | spa / spa |
| `Alma` | no | sí | no | **nunca** (`null`) | sin configurar |

La UI de login solo muestra nombres y avatar. La API pública expone además: roles, `HasPassword`, `EnableAutoLogin`, `LastLoginDate`, preferencias de idioma/subtítulos, `CastReceiverId: F007D354` y `PrimaryImageTag` de cada usuario.

**Observación (sin explicación verificada):** el 2026-12-08 `/Users/Public` devolvía `['admin', 'Ruben']` (MEMORY.md: usuario Ruben creado 19:03 MST Dec 8). Hoy devuelve `admin` + `Alma`, sin `Ruben`. Sin auth no se puede determinar si Ruben se renombró a Alma, se ocultó o se eliminó. Queda anotado, no inventado.

## Qué hace / qué NO hace cada endpoint público

| Endpoint | Hace | NO hace |
|---|---|---|
| `/System/Info/Public` | Identifica el servidor (nombre, versión, Id) sin login | No da rutas, bibliotecas, usuarios ni estado |
| `/Branding/Configuration` | Dice si hay disclaimer, Custom CSS y splash | No sirve el CSS ni el splash en sí |
| `/Branding/Splashscreen` | Sirve el splash JPEG | No dice qué imagen es ni de dónde salió |
| `/Users/Public` | Lista usuarios visibles con roles y último login | No da contraseñas, tokens ni contenido |
| `/dlna/…/description.xml` | Anuncia el servidor DLNA y sus servicios/iconos | No lista contenido; no prueba que la Xbox lo vea |
| `/web/index.html` + assets | Sirve el cliente web completo | No aplica marca CiverPlay (es stock Jellyfin) |
| `/Library/*`, `/Search/*`, `/Sessions`, `/Plugins`, `/ScheduledTasks`, `/System/Info`, `/Users` | — | **Nada sin auth: 401/404/405**. Contenido, bibliotecas, plugins y tareas quedan fuera del alcance público |

## La vía (cómo se llegó, con sus fallos)

- Egress directo desde esta VM: timeout (V1–V4 en `api/verificacion-en-vivo-2026-12-09.md`; no re-probado en esta pasada).
- `mesh.py ssh fleet-1`: 1er intento **falló** (directo `rc=255`, 52,64 s; fallback mux `rc=2`, sin `lan_ip` ni password en `nodes.yaml` para fleet-1). 2º intento **OK** (68 s, proxy CONNECT `:3130` lento). Un intento posterior con comando inline complejo **falló** por banner timeout (30 s) y el fallback mux rompió las comillas (`syntax error`): lección — los comandos complejos van en script subido por `mesh scp` (funcionó siempre: 16 s, 69 s, 86 s).
- Todo lo de arriba se ejecutó **en fleet-1**; ningún curl salió de esta VM salvo por el proxy de la malla.

## PENDIENTE (con auth — `JELLYFIN_API_KEY`, sin valor aquí)

No se pidió ninguna clave a nadie, no se leyó la bóveda ni archivos de credenciales. Con la API key, por fleet-1, mismo patrón `mesh.py ssh`:

```bash
H='X-Emby-Authorization: MediaBrowser Token="$JELLYFIN_API_KEY"'
curl -s -H "$H" https://civerplay.inea.mx/Library/VirtualFolders        # bibliotecas reales
curl -s -H "$H" "https://civerplay.inea.mx/Search/Hints?SearchTerm=Civer&Limit=5"
curl -s -H "$H" https://civerplay.inea.mx/Sessions
curl -s -H "$H" https://civerplay.inea.mx/Plugins                       # confirmar DLNA v14.0.0.0
curl -s -H "$H" https://civerplay.inea.mx/ScheduledTasks
curl -s -H "$H" https://civerplay.inea.mx/System/Info
curl -s -H "$H" https://civerplay.inea.mx/Users                        # aclarar Ruben/Alma
curl -s -X POST -H "$H" https://civerplay.inea.mx/Library/Media/Updated
```

También pendiente, fuera de esta vía: que la Xbox 360 vea "CiverPlay" por DLNA (verificación física en la LAN), SSDP UDP 1900, y la ruta correcta del spec OpenAPI (candidatas: `/swagger/index.html`, `/api-docs` con auth).
