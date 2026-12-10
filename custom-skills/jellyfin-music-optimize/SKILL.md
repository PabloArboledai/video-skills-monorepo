---
name: jellyfin-music-optimize
description: "Optimiza la música en CiverPlay: biblioteca de música, metadatos, listas. Úsala cuando la música no aparece o suena desordenada."
---

# CiverPlay: música

Fuente: curso Jellyfin (Human Technology), video #32.

## Estado en CiverPlay
Biblioteca Música → `H:\Musica` (en Lenovo). Verificado 2026-12-08: las
carpetas de H: estaban vacías al instalar; si hoy hay música, debe estar
en `H:\Musica` con estructura `Artista/Álbum/01 - Canción.mp3`.

## Cuándo usarla
- La música no aparece, sale sin carátula o los álbumes se parten.

## Pasos
1. Estructura en disco (esto es lo que más importa):
   ```
   H:\Musica\Artista\Álbum (año)\01 - Título.mp3
   ```
2. En Jellyfin: Panel → Bibliotecas → la biblioteca Música → revisa ruta
   e idioma de metadatos. Escanea.
3. Si faltan carátulas: Panel → Bibliotecas → Música → "Obtener imágenes"
   y revisa que el proveedor de metadatos (MusicBrainz/AudioDB) esté activo.

## Verificación
```bash
# Por API: nº de canciones en la biblioteca de música
curl -s -H "X-Emby-Token: $JELLYFIN_API_KEY" \
  "$JELLYFIN_URL/Items?Recursive=true&IncludeItemTypes=Audio&Limit=1" \
  | python3 -c "import json,sys; print('canciones:', json.load(sys.stdin)['TotalRecordCount'])"
```

## Errores comunes
- Archivos sueltos sin carpeta de álbum: Jellyfin los agrupa mal.
- MP3 sin etiquetas ID3: sin artista/álbum no hay forma de ordenarlos;
  etiquétalos (MusicBrainz Picard) antes de escanear.
- La biblioteca apunta a una ruta que ya no existe (letra de disco cambiada):
  actualiza la ruta y re-escanea.

## Reversión
Borrar y recrear la biblioteca no borra los archivos, solo el índice.
