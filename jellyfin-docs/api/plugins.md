# Plugins + Packages + Repositories — API

Fuente: OpenAPI 12.0.0 (tabla generada). Controladores:
`Jellyfin.Api/Controllers/` `PluginsController.cs`,
`PackageController.cs`. **Ningún endpoint de este archivo se probó en
vivo contra CiverPlay** (todos exigen admin y no hubo API key en este
pase): método, ruta y descripción vienen del spec; los cuerpos son
esquemas según spec, NO VERIFICADO.

Para el rebranding estos endpoints son la vía para instalar y configurar
los plugins que ponen el logo (Custom Logo, Jellyfin Enhanced) sin pasar
por la UI — ver `../../jellyfin-rebranding/kit-civerplay.md`.

## Plugins instalados

| Método | Ruta | Auth | Qué hace |
|---|---|---|---|
| `GET` | `/Plugins` | admin | Lista los plugins instalados (nombre, versión, estado, id) |
| `GET` | `/Plugins/{pluginId}/Configuration` | admin | Lee la configuración de un plugin |
| `POST` | `/Plugins/{pluginId}/Configuration` | admin | **Escribe la configuración de un plugin** (cuerpo JSON según el plugin) |
| `POST` | `/Plugins/{pluginId}/{version}/Enable` | admin | Activa un plugin desactivado |
| `POST` | `/Plugins/{pluginId}/{version}/Disable` | admin | Desactiva un plugin |
| `DELETE` | `/Plugins/{pluginId}` | admin | **Desinstala un plugin** |
| `DELETE` | `/Plugins/{pluginId}/{version}` | admin | Desinstala una versión concreta |
| `GET` | `/Plugins/{pluginId}/{version}/Image` | admin | Imagen del plugin |
| `POST` | `/Plugins/{pluginId}/Manifest` | admin | Manifiesto del plugin |
| `GET` | `/web/ConfigurationPages` | admin | Páginas de configuración web (las que añaden los plugins al dashboard) |
| `GET` | `/web/ConfigurationPage` | admin | Una página de configuración del dashboard |

```bash
# Lista de plugins instalados
curl -s https://civerplay.inea.mx/Plugins -H "X-Emby-Token: $JF_API_KEY"

# Config de un plugin (el id es el GUID del plugin; se saca de GET /Plugins)
curl -s "https://civerplay.inea.mx/Plugins/<pluginId>/Configuration" \
  -H "X-Emby-Token: $JF_API_KEY"
```

Ejemplo de respuesta de `GET /Plugins` (esquema según spec,
NO VERIFICADO en vivo):

```json
[{"Name": "Custom Logo", "Version": "1.2.0.0", "Id": "<guid>",
  "Status": "Active", "Description": "...", "AssemblyFilePath": "..."}]
```

## Paquetes (catálogo) e instalación

| Método | Ruta | Auth | Qué hace |
|---|---|---|---|
| `GET` | `/Packages` | admin | Paquetes disponibles en los repositorios |
| `GET` | `/Packages/{name}` | admin | Un paquete por nombre o GUID de ensamblado |
| `POST` | `/Packages/Installed/{name}` | admin | **Instala un paquete** (por nombre o GUID) |
| `DELETE` | `/Packages/Installing/{packageId}` | admin | Cancela una instalación en curso |

```bash
# Instalar un paquete del catálogo (ejemplo genérico; el nombre exacto
# sale de GET /Packages). Requiere reinicio de Jellyfin después.
curl -s -X POST "https://civerplay.inea.mx/Packages/Installed/Custom%20Logo" \
  -H "X-Emby-Token: $JF_API_KEY"
```

## Repositorios de plugins

| Método | Ruta | Auth | Qué hace |
|---|---|---|---|
| `GET` | `/Repositories` | admin | Lista los repositorios de paquetes configurados |
| `POST` | `/Repositories` | admin | **Define los repositorios** (activos y existentes; cuerpo: lista) |

El repositorio de Custom Logo se añade con esta URL (verificada en el
README del plugin, vía `browser.open` a github.com):

```
https://raw.githubusercontent.com/WimWamWom/jellyfin-plugin-custom-logo/main/manifest.json
```

Por UI: Dashboard → Plugins → Repositories → añadir la URL.
Por API: `POST /Repositories` con la lista completa (ojo: **reemplaza**
la lista, no añade uno: leer primero con GET, añadir la entrada y
reenviar todo). Cuerpo exacto NO VERIFICADO en vivo.

## Notas para el rebranding

- **Custom Logo** (WimWamWom/jellyfin-plugin-custom-logo, GPL-3.0,
  requiere Jellyfin 12.0+; CiverPlay es 12.4.0): su config se edita
  desde su página en el dashboard (logo por URL o subida + texto de
  header). Su configuración por API es `POST
  /Plugins/{pluginId}/Configuration` con el cuerpo propio del plugin —
  el esquema exacto NO VERIFICADO (no está en el spec genérico; hay que
  leerlo de `GET /Plugins/{id}/Configuration` una vez instalado).
- **Jellyfin Enhanced** (n00bcodr): su Custom Branding guarda los
  archivos en `<datadir>/plugins/configurations/Jellyfin.Plugin.JellyfinEnhanced/custom_branding/`
  con nombres fijos (`icon-transparent.png`, `banner-light.png`,
  `banner-dark.png`, `favicon.ico`, `apple-touch-icon.png`) y los sirve
  por middleware propio. No hay endpoint de subida documentado en el
  spec de Jellyfin: se suben desde su pestaña Extras → Custom Image
  Assets.
- **No instalar Custom Logo y Jellyfin Enhanced a la vez para el mismo
  asset sin probar**: si los dos pelean por el mismo logo, gana el que
  inyecte último y el resultado es impredecible (advertencia del kit
  `REBRAND-INVESTIGACION.md` §4). Elegir UN dueño del logo
  (recomendado: Custom Logo).
- Tras instalar/actualizar un plugin, Jellyfin pide reinicio
  (`POST /System/Restart`, ver `system.md`). Y tras cada update mayor
  de Jellyfin hay que verificar que el plugin sigue cargando (un salto
  de ABI, como 10.11→12, deja plugins viejos sin cargar hasta que el
  autor los recompile).
