---
name: jellyfin-api-reference
description: "Consultar la API de Jellyfin (CiverPlay 12.4.0): qué endpoint hace qué, autenticación correcta para Jellyfin 12, y cómo probar sin romper nada. Úsala antes de escribir cualquier llamada a la API."
---

# Jellyfin: referencia de la API

Fuente: OpenAPI oficial de Jellyfin 12 + verificación en vivo de terceros
(2026-12-09). Servidor: CiverPlay, Jellyfin **12.4.0**,
`http://192.168.1.86:8096` (local), `https://civerplay.inea.mx`.
Herramienta: `tools/jellyfin-api.sh`. MCP: `jellyfin` (servidor vivo) y
`jellyfin-docs` (`listar-endpoints`).

## Cuándo usarla
- Antes de escribir un `curl`, un script o un MCP contra Jellyfin.
- Para saber qué endpoint cubre una necesidad (buscar, listar,
  re-escanear, branding, plugins, tareas).
- Cuando una llamada devuelve 401/404: casi siempre es autenticación
  (ver abajo) o un endpoint que cambió en Jellyfin 12.

## Referencia oficial (verificada por búsqueda web 2026-12-09)
- Docs web: <https://api.jellyfin.org> (referencia OpenAPI del servidor).
- Spec JSON estable: `https://api.jellyfin.org/openapi/jellyfin-openapi-stable.json`
  (versión 12.0.0, sha256 `86ef6b6c…` según la captura de terceros
  2026-09; re-verificar el hash antes de confiar en una copia local).
- Cliente Python generado del spec (API 12.4.0): `jellyfin-py`
  (<https://pypi.org/project/jellyfin-py/>), por si hace falta un
  cliente en vez de curl.
- Docs generales: <https://jellyfin.org/docs/general/server/plugins/>

## Autenticación — Jellyfin 12 cambia el header (importante)
- **Válido en 12.x:** `Authorization: MediaBrowser Token="<API-KEY>"`
  (verificado en vivo 2026-09-13 contra Jellyfin 12.0.0: `GET
  /System/Info` → 200 con este header solo).
- **Roto en 12.0:** el header legacy `X-Emby-Token` → **401**.
  No usarlo en 12.x. Fuente:
  `https://forgejo.vaderrp.com/operinko-labs/autoposter/.../2026-09-jellyfin-openapi-12.md`.
- La API key se crea en el panel (admin → API Keys). **Nunca va en el
  repo ni en un commit**; solo por variable de entorno
  (`JELLYFIN_API_KEY`).
- ⚠️ El MCP `jellyfin` existente del repo (`mcp-servers/jellyfin/`)
  envía AMBOS headers: `Authorization: MediaBrowser Token="<key>"`
  (el válido en 12.x) y `X-Emby-Token` legacy por compatibilidad con
  10.x. Verificado en el código 2026-12-09; el header nuevo manda.

## Endpoints que más se usan (CiverPlay)

| Método | Ruta | Para qué |
|---|---|---|
| GET | `/System/Info` | Versión, nombre, estado |
| GET | `/System/Info/Public` | Info pública (sin key) |
| GET | `/Users` | Usuarios (sin contraseñas) |
| GET | `/Library/VirtualFolders` | Bibliotecas y rutas |
| GET | `/Search/Hints?searchTerm=X&limit=20` | Búsqueda |
| GET | `/Items?parentId=…&recursive=true&includeItemTypes=Movie…` | Listar media (`/Items` **no** tiene `anyProviderIdEquals`) |
| POST | `/Library/Refresh` | Re-escanear todo |
| POST | `/Library/Media/Updated?libraryId=…` | Re-escanear una biblioteca |
| GET | `/Plugins` | Plugins instalados |
| GET | `/ScheduledTasks` | Tareas y último resultado |
| GET | `/Branding/Configuration` | Config de branding |
| GET | `/Auth/Keys` | Listar API keys (admin) |
| POST | `/Auth/Keys` | Crear API key (admin) |
| GET | `/health` | Salud (`curl -i http://servidor:8096/health`) |

La tabla completa vive en el MCP `jellyfin-docs` (`listar-endpoints`,
con filtro por palabra). El spec OpenAPI es la fuente canónica: si
este archivo y el spec discrepan, manda el spec.

## Pasos (con la tool)
```bash
export JELLYFIN_URL=http://192.168.1.86:8096
export JELLYFIN_API_KEY="<tu-key>"   # nunca en el repo
tools/jellyfin-api.sh status          # GET /System/Info
tools/jellyfin-api.sh users           # GET /Users
tools/jellyfin-api.sh libraries       # GET /Library/VirtualFolders
tools/jellyfin-api.sh plugins         # GET /Plugins
tools/jellyfin-api.sh search "Dune"   # GET /Search/Hints
tools/jellyfin-api.sh get /health     # GET arbitrario (solo lectura)
tools/jellyfin-api.sh --dry-run status   # muestra el curl sin ejecutarlo
```
Escrituras (`POST` de re-escaneo, etc.): solo con orden expresa y
contra el servidor que toca; `tools/jellyfin-api.sh` no tiene
subcomandos de escritura salvo `refresh` (re-escaneo, documentado en
su `--help`).

## Verificación
```bash
tools/jellyfin-api.sh --help
tools/jellyfin-api.sh status   # debe devolver "Version": "12.4.0" aprox.
```

## Errores comunes
- `401`: header viejo (`X-Emby-Token`) o key incorrecta/revocada.
  Probar con `Authorization: MediaBrowser Token="..."`.
- `404` en un endpoint: el path cambió entre versiones; consultar el
  spec 12.x, no una guía de 10.x.
- `POST /Items/{id}/Images/{tipo}` con bytes crudos → 500: el body
  debe ir en **base64** (observación en vivo 12.0.0, no está en el spec).
- Sin ruta a la Lenovo desde esta VM: el comando falla por red, no por
  la API (ver el kit: `REBRAND-INVESTIGACION.md`). No insistir a ciegas.

## Reversión
Las lecturas no necesitan reversión. Un re-escaneo no se "deshace"
(solo vuelve a leer los archivos). Una API key creada por error se
borra con `DELETE /Auth/Keys/{key}` o desde el panel.
