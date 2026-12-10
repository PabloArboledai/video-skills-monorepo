# CiverPlay — Eliminar el triángulo de Jellyfin por completo

Quita el logo oficial de Jellyfin (triángulo) de TODAS partes de la plataforma
CiverPlay en Lenovo y lo reemplaza por el leoncito oficial, de forma que
sobreviva a actualizaciones de Jellyfin y a la caché de los navegadores.

Documento completo con evidencia:
`~/workspace/civerplay-coordinacion/DOCUMENTACION-COMPLETA-LOGO-TRIANGULO-2026-12-09.md`

## Reglas (órdenes de Rubén, no negociables)

- Ortografía SIEMPRE **CiverPlay** con V, nunca “CyberPlay”.
- Logo oficial: leoncito de peluche dorado con claqueta de cine neón #3,
  texto `CiverPlay` y `.com` abajo. Preferible ningún logo antes que el triángulo.
- NO tocar el fondo/wallpaper del login (collage de pósteres).
- NO tocar configuraciones de CiverCode en ningún servidor.
- Nunca reiniciar el servidor Lenovo; solo el servicio `JellyfinServer`.
- Todo cambio reversible, con respaldo antes de escribir.
- Nada se da por verificado sin evidencia en vivo (curl/log/captura).
- Nunca pedir ni guardar contraseñas. Rubén las resuelve él.
- Nada en temporales: trabajo en `~/workspace/` y `D:\civerplay-kit\`.

## Dónde vive cada logo (verificado en el código fuente Jellyfin 12.4)

| Lugar | Origen |
|---|---|
| Splash | `main.jellyfin.<hash>.css` `.splashLogo` → `icon-transparent.<hash>.png` (<992px) / `banner-light.<hash>.png` (≥992px) |
| Login arriba a la izquierda (triángulo + texto) | Chunk `73233`: `ue="Jellyfin"` + clase `.pageTitleWithDefaultLogo` en `.pageTitle`; imagen en `themes/<tema>/theme.css` |
| Home, header | Misma clase, en `themes/<tema>/theme.css` (7 temas): desktop `banner-light/dark.<hash>.png`, TV `icon-transparent.<hash>.png` |
| Nombre del servidor (drawer) | Chunks `6496` y `78701`: `ServerName \|\| "Jellyfin"` |
| Favicon/touch/PWA | `favicon.<hash>.ico`, `touchicon{,72,114,144,512}.png`, `notificationicon`, `32px`, `40px` |
| Arranque del servidor | `ServerSetupApp\index.mstemplate.html` (SVG gradiente `#aa5cc3`→`#00a4dc`) |
| Swagger | `wwwroot\api-docs\jellyfin.svg` |
| ProductName / About / DLNA | Solo con fork (`AssemblyInfo.cs:13`, plugin DLNA aparte) |

## Por qué el triángulo seguía saliendo (la lección)

1. `theme.css` no tiene hash en el nombre y se carga sin versión
   (`"themes/".concat(e,"/theme.css")` en `main.jellyfin.bundle.js`).
   El navegador usaba su `theme.css` viejo → apuntaba al triángulo viejo.
2. Los chunks JS tienen nombre fijo con hash; parchear el contenido sin
   cambiar el nombre no sirve, el navegador usa su copia vieja.
3. Borrar el historial NO borra la caché de archivos. Hay que cambiar la
   URL (query-bust / renombre) o borrar “imágenes y archivos en caché”.
4. La purga de Cloudflare NO funciona con el token actual
   (`code 10000 Authentication error`, sin permiso Cache Purge).

## Procedimiento (el que ya está aplicado en Lenovo)

Servidor Lenovo, webdir `D:\Jellyfin\jellyfin\jellyfin-web`, vía mesh
(`python3 ops/mesh/mesh.py ssh lenovo`, cmd.exe, `C:\Python314\python.exe`):

1. Regenerar los archivos con hash desde el león apilado
   (`D:\civerplay-backup\*\splashscreen-upload.png`) con PIL:
   icon 536×536, banner 1302×378, touchicon, favicon .ico.
2. Copias con nombres nuevos: `icon-transparent.civerplay.png`,
   `banner-light/dark.civerplay.png`, `touchicon.civerplay.png`,
   `favicon.civerplay.ico`, etc.
3. Parchear referencias hash viejo → `.civerplay` en `*.js/*.css/*.html`
   (0 ocurrencias de `baba78f2`/`b113d4d1`/`31011bc0` después).
4. Query-bust en `index.html`: `d66e3c0638b9381c83a7` → `civerplay20261209`.
5. Loader de temas en `main.jellyfin.bundle.js`:
   `theme.css` → `theme.css?civerplay20261209`.
6. Texto: chunk `73233` `ue="Jellyfin"` → `ue="CiverPlay"`;
   chunks `6496`/`78701` `||"Jellyfin"` → `||"CiverPlay"`.
7. Renombrar chunks: `73233/6496/78701.<hash>.chunk.js` →
   `73233/6496/78701.civerplay.chunk.js`; mapa en `runtime.bundle.js`
   (`73233:"<hash>"` → `73233:"civerplay"`, x3).
8. Startup: `index.mstemplate.html` logo → león data URI JPEG 192px;
   `jellyfin.svg` → svg con león.
9. Reiniciar SOLO el servicio: `net stop JellyfinServer` + `net start JellyfinServer`.
10. Verificar por fleet-1 (sin caché de navegador):
    chunk nuevo 200 con “CiverPlay”, viejo 404, home 200, icon/banner/favicon 200.

## Automatización

- Script: `D:\civerplay-kit\reapply-logo.py` (v2; copia en
  `~/workspace/civerplay-coordinacion/startup/reapply-logo-v2.py`).
  Hace TODOS los pasos de arriba, idempotente, con respaldo y log JSON en
  `D:\civerplay-backup\auto-rebrand\logs\`. NO toca `branding.xml` ni el splash.
- Tarea programada: `CiverPlay-Reapply-Logo`, cada 30 min.
- Herramientas MCP: `~/workspace/civerplay-coordinacion/mcp-tools/`
  (`civerplay_logo_mcp.py` servidor MCP stdio, `civerplay-logo` CLI):
  `logo_status`, `logo_verify`, `logo_reapply`, `logo_triangle_hunt`,
  `tunnel_status`, `asus_jellyfin_status`.

## ASUS (ya eliminado, 2026-12-09 22:00 MST)

- Servicio `JellyfinServer`: no existe (`ERROR 1060`).
- `C:\Program Files\Jellyfin` y `C:\ProgramData\Jellyfin`: no existen.
- `:8096` en ASUS: 000. Respaldo del programa en
  `E:\Respaldo-C-2026-12-09\Program Files\Jellyfin\Server` (472 archivos, 472 MB).
- El servidor viejo de la ASUS se llamaba `CiverPlay de Sherlyn`; por eso los
  celulares guardaban ese Id y salía “Desajuste de servidor” al contestar Lenovo.
  Solución en el celular: “Conectar de todos modos”.

## Túnel y control manual

- Error 1033 (19:39 MST): la tarea `\CiverLenovo_CloudflaredTunnel` estaba
  Deshabilitada. Arreglo: `schtasks /Change /Enable` + `/Run`.
- Escritorio Lenovo: `C:\Users\Usuario\Desktop\CiverPlay-Control\`
  (5 .VBS sin ventanas + LEEME.txt; copias en
  `~/workspace/civerplay-coordinacion/control-vbs/`).
