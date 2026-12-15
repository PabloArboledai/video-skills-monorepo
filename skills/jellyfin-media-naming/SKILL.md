---
name: jellyfin-media-naming
description: Nombres y estructura de medios Jellyfin (películas, series, música, libros, multiversión, multipart, extras externos, placeholders, exclusiones) desde docs oficiales absorbidos 70-100/100.
---

# Jellyfin Media Naming

Fuente absorbida 2026-12-15: `jellyfin-docs/general/server/media/{movies,shows,music,music-videos,books,mixed-movies-and-shows,placeholders,excluding-directory,_video-*}.md` (absorbidos 070-084).

## Reglas
1. Película: carpeta `Título (Año)` + archivo igual; multiversión con sufijo ` - 1080p` / ` - Extended Cut` (orden por resolución 2160>1080>720>480>360).
2. Serie: `Serie (Año)/Season 01/Serie S01E01.ext`; multipart ` - part1/part2`.
3. Extras externos en subcarpetas `extras/`, `trailers/`, `backdrops/`; streams externos de audio/subtítulos junto al video con código de idioma.
4. `.ignore` en carpeta la excluye del escaneo; placeholders para episodios faltantes.
5. Música: `Artista/Álbum (Año)/01 - Pista.ext`. Libros: autor/título con portada `cover.jpg`.
6. No mezclar películas y series en la misma biblioteca salvo tipo mixto declarado.

## Prueba real 2026-12-15
`search-docs.py "multiversion"` → 9 resultados en 121.5 ms. Tool `tools/jellyfin-naming-check.py` probada con fixture bueno/malo (ver tutorial 56).

## Reversión
Renombrar de vuelta y re-escanear biblioteca; nada se borra.
