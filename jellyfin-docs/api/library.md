# Library + Items — API

Fuente: OpenAPI 12.0.0 (tabla generada). Controladores:
`Jellyfin.Api/Controllers/` `LibraryController.cs`,
`LibraryStructureController.cs`, `ItemsController.cs`,
`UserLibraryController.cs`, `UserViewsController.cs`,
`ItemUpdateController.cs`, `ItemRefreshController.cs`,
`SearchController.cs`. **Ningún endpoint de este archivo se probó en
vivo contra CiverPlay** (todos exigen token de usuario o admin y no hubo
API key en este pase): método, ruta y descripción vienen del spec;
los cuerpos de respuesta son esquemas según spec, NO VERIFICADO.

Bibliotecas actuales de CiverPlay (según kit, verificar en vivo):
Películas `H:\Peliculas`, Series `H:\Series`, Música `H:\Musica`.

## Lectura

| Método | Ruta | Auth | Qué devuelve |
|---|---|---|---|
| `GET` | `/Library/MediaFolders` | usuario | Carpetas de medios del usuario |
| `GET` | `/Library/VirtualFolders` | admin | Bibliotecas (virtual folders) con sus rutas |
| `GET` | `/Library/PhysicalPaths` | admin | Rutas físicas de las virtual folders |
| `GET` | `/Libraries/AvailableOptions` | admin | Opciones disponibles para una biblioteca |
| `GET` | `/Items` | usuario | Ítems con query (`searchTerm`, `includeItemTypes`, `parentId`, `limit`, `sortBy`, `Recursive=true`, ...) |
| `GET` | `/Items/{itemId}` | usuario | Detalle completo de un ítem |
| `GET` | `/Items/Counts` | usuario | Conteos por tipo |
| `GET` | `/Items/Root` | usuario | Carpeta raíz de la biblioteca del usuario |
| `GET` | `/Items/Latest` | usuario | Últimos medios añadidos |
| `GET` | `/Items/Suggestions` | usuario | Sugerencias |
| `GET` | `/Items/{itemId}/Ancestors` | usuario | Padres de un ítem |
| `GET` | `/Items/{itemId}/Similar` | usuario | Ítems similares |
| `GET` | `/Items/{itemId}/Collections` | usuario | Colecciones que incluyen el ítem |
| `GET` | `/Items/{itemId}/ThemeSongs` | usuario | Canciones de tema |
| `GET` | `/Items/{itemId}/ThemeVideos` | usuario | Vídeos de tema |
| `GET` | `/Items/{itemId}/LocalTrailers` | usuario | Tráilers locales |
| `GET` | `/Items/{itemId}/SpecialFeatures` | usuario | Extras |
| `GET` | `/Items/{itemId}/Intros` | usuario | Intros previas al ítem |
| `GET` | `/Items/{itemId}/Download` | usuario | Descarga el medio |
| `GET` | `/Items/{itemId}/File` | usuario | Archivo original del ítem |
| `GET` | `/Items/{itemId}/Images` | usuario | Info de imágenes del ítem |
| `GET` | `/Items/{itemId}/Images/{imageType}` | usuario | Imagen (póster, logo, fondo...) |
| `GET` | `/UserItems/Resume` | usuario | Continuar viendo |
| `GET` | `/Search/Hints` | usuario | Sugerencias de búsqueda |
| `GET` | `/Items/Filters2` | usuario | Filtros de query |
| `GET` | `/Shows/NextUp`, `/Shows/Upcoming` | usuario | Próximos episodios |
| `GET` | `/Movies/Recommendations` | usuario | Recomendaciones de películas |

Ejemplos:

```bash
# Bibliotecas (admin)
curl -s https://civerplay.inea.mx/Library/VirtualFolders -H "X-Emby-Token: $JF_API_KEY"

# Buscar (usuario; 5 resultados, recursivo)
curl -s "https://civerplay.inea.mx/Items?searchTerm=blade+runner&limit=5&Recursive=true" \
  -H "X-Emby-Token: $JF_API_KEY"

# Conteos
curl -s https://civerplay.inea.mx/Items/Counts -H "X-Emby-Token: $JF_API_KEY"

# Últimos añadidos
curl -s "https://civerplay.inea.mx/Items/Latest?limit=10" -H "X-Emby-Token: $JF_API_KEY"
```

Ejemplo de respuesta de `GET /Items/Counts` (esquema según spec,
NO VERIFICADO en vivo):

```json
{"MovieCount": 0, "SeriesCount": 0, "EpisodeCount": 0, "ArtistCount": 0,
 "ProgramCount": 0, "TrailerCount": 0, "SongCount": 0, "AlbumCount": 0,
 "MusicVideoCount": 0, "BoxSetCount": 0, "BookCount": 0, "ItemCount": 0}
```

## Escritura y mantenimiento

| Método | Ruta | Auth | Qué hace |
|---|---|---|---|
| `POST` | `/Library/Refresh` | admin | **Arranca un escaneo completo de la biblioteca** |
| `POST` | `/Library/Movies/Added` | admin | Avisa de películas nuevas (fuente externa) |
| `POST` | `/Library/Series/Added` | admin | Avisa de episodios nuevos |
| `POST` | `/Library/Media/Updated` | admin | Avisa de medios actualizados |
| `POST` | `/Library/Movies/Updated` | admin | Avisa de películas actualizadas |
| `POST` | `/Library/Series/Updated` | admin | Avisa de series actualizadas |
| `POST` | `/Library/VirtualFolders` | admin | **Crea una biblioteca** |
| `DELETE` | `/Library/VirtualFolders` | admin | **Borra una biblioteca** |
| `POST` | `/Library/VirtualFolders/Name` | admin | Renombra una biblioteca |
| `POST` | `/Library/VirtualFolders/Paths` | admin | Añade una ruta a una biblioteca |
| `DELETE` | `/Library/VirtualFolders/Paths` | admin | Quita una ruta de una biblioteca |
| `POST` | `/Library/VirtualFolders/Paths/Update` | admin | Actualiza una ruta |
| `POST` | `/Library/VirtualFolders/LibraryOptions` | admin | Actualiza opciones de biblioteca |
| `POST` | `/Items/{itemId}/Refresh` | admin | Refresca metadatos de un ítem |
| `POST` | `/Items/{itemId}` | admin | Actualiza un ítem (editor de metadatos) |
| `POST` | `/Items/{itemId}/ContentType` | admin | Cambia el tipo de contenido de un ítem |
| `GET` | `/Items/{itemId}/MetadataEditor` | admin | Info del editor de metadatos |
| `POST` | `/Items/{itemId}/Images/{imageType}` | admin | Pone una imagen a un ítem |
| `DELETE` | `/Items/{itemId}/Images/{imageType}` | admin | Borra la imagen de un ítem |
| `DELETE` | `/Items/{itemId}` | admin | **Borra un ítem de la biblioteca y del disco** |
| `DELETE` | `/Items` | admin | **Borra varios ítems (y del disco)** |

```bash
# Escaneo completo (el comando más usado en scripts)
curl -s -X POST https://civerplay.inea.mx/Library/Refresh -H "X-Emby-Token: $JF_API_KEY"
# Respuesta: 204 No Content (según spec; NO VERIFICADO en vivo)
```

> ⚠️ `DELETE /Items/{itemId}` borra también el **archivo del disco**.
> No es "quitar de la biblioteca": es borrar el medio. Nunca en un
> script sin lista explícita de IDs y sin respaldo.

## Imágenes de ítems (pósters, logos, fondos)

`GET/POST/DELETE /Items/{itemId}/Images/{imageType}` con
`imageType` en `Primary` (póster), `Backdrop`, `Logo`, `Banner`,
`Thumb`, `Art`, `Disc`, `Box`, `Screenshot`, `Menu`, `Chapter`.
También `GET /Items/{itemId}/Images/{imageType}/{imageIndex}` para
varias imágenes del mismo tipo, y `POST .../Index` para reordenarlas.
Las imágenes remotas (proveedores) van por
`/Items/{itemId}/RemoteImages` (GET lista, POST descarga).

Para el rebranding esto importa de forma indirecta: el splashscreen
generado se compone de imágenes de la biblioteca (pósters PG-13 o
inferior), así que un splash "generado" expone contenido — otra razón
para subir un splash propio (ver `branding.md`).
