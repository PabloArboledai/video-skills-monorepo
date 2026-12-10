---
name: jellyfin-libraries-organize
description: "Crea bibliotecas en Jellyfin y organiza películas, series, sagas y libros con nombres y carpetas correctos. Úsala cuando el contenido no aparece o aparece desordenado."
---

# Jellyfin: bibliotecas y organización

Fuente: curso Jellyfin (Human Technology), videos #23, #25–#30.

## Cuándo usarla
- Películas/series/libros no aparecen o salen con metadatos equivocados.
- Organizar sagas/trilogías en colecciones.

## Reglas de nombres (lo que Jellyfin espera)
```
Películas/
  Avatar (2009)/Avatar (2009).mkv
  El Padrino (1972)/El Padrino (1972).mp4
Series/
  Breaking Bad/Season 01/Breaking Bad S01E01.mkv
  Loki/Season 01/Loki S01E01.mkv
Libros/
  Autor/Nombre del libro.epub
```

## Pasos
1. En la web de Jellyfin: Panel de control → Bibliotecas → Añadir biblioteca.
2. Tipo de contenido correcto (Películas / Series / Música / Libros) y ruta
   (p. ej. `/mnt/disco1/Peliculas`). Idioma de metadatos: el tuyo.
3. Guarda y espera al escaneo (Panel → Bibliotecas → Escanear).
4. Sagas/trilogías: Panel → Bibliotecas → Colecciones, o selecciona las
   películas → "Añadir a colección" con el nombre de la saga.
5. Si algo sale mal identificado: abre el ítem → ⋮ → Identificar → busca el
   título correcto y elige el resultado.

## Verificación
```bash
# Por API (con JELLYFIN_API_KEY):
curl -s -H "X-Emby-Token: $JELLYFIN_API_KEY" \
  "$JELLYFIN_URL/Library/VirtualFolders" | python3 -m json.tool | grep -E '"Name"|Locations' -A2
```

## Errores comunes
- Nombres sin año o sin `S01E01`: Jellyfin mezcla o no identifica.
- Todo en una sola carpeta plana: usa carpeta por película/serie.
- Archivos `.strm` o montes de red caídos: el ítem aparece pero da
  "Error de reproducción: No se puede encontrar una fuente" → purga lo que
  no reproduce (ver skill jellyfin-cleanup-unplayable).
- Metadatos en inglés cuando los quieres en español: idioma de la biblioteca.

## Reversión
Borrar una biblioteca NO borra los archivos, solo el índice: Panel →
Bibliotecas → ⋮ → Eliminar. Se puede volver a crear.
