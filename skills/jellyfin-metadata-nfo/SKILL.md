---
name: jellyfin-metadata-nfo
description: Metadata local .nfo, identificadores, imágenes de capítulos y segmentos de medios en Jellyfin, desde docs oficiales absorbidos 85-88/100.
---

# Jellyfin Metadata NFO

Fuente absorbida 2026-12-15: `jellyfin-docs/general/server/metadata/{nfo,identifiers,chapter-images,media-segments}.md`.

## Reglas
1. `.nfo` junto al medio importa/exporta metadata con otros programas; activar lectura/escritura NFO en la biblioteca.
2. Identificadores en carpeta/archivo: `[tmdbid-123]`, `[imdbid-tt123]` fijan identificación sin adivinar.
3. Imágenes de capítulos: extracción programada; segmentos (intro/recap/créditos) vía proveedores/plugins (Intro Skipper ya activo en CiverPlay).
4. En CiverPlay el catálogo .strm ya usa `[tmdbid-...]` en nombres (verificado en logs 11 dic).

## Prueba real 2026-12-15
`search-docs.py "nfo metadata"` → 6 resultados en 157.8 ms, nfo.md línea 15.

## Reversión
Desactivar NFO en biblioteca; los .nfo quedan como archivos inertes.
