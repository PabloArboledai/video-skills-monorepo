---
name: jellyfin-cleanup-unplayable
description: "Purga de CiverPlay lo que no se puede reproducir (archivos sin fuente, montes caídos, series sin episodios). Úsala cuando algo aparece en la biblioteca pero da error al darle play."
---

# CiverPlay: purga de lo no reproducible

## Contexto (orden Rubén 2026-12-09 13:31 MST)
Purgar TODO lo que no se puede reproducir, empezando por series. Ejemplo
real: "Loki Season 1, sin episodios, sin elenco, descripción en inglés, al
darle play: Error de reproducción: No se puede encontrar una fuente".

## Cuándo usarla
- Un ítem aparece pero al reproducir da "No se puede encontrar una fuente".
- Series sin episodios, películas sin archivo detrás (montes Drive caídos).

## Regla de oro
**Borrar solo con doble verificación** (hash/tamaño en S3 y/o Drive).
Si el archivo SÍ existe en Drive pero el monte está caído, NO se borra el
ítem: se repara el monte y se re-escanea.

## Pasos
1. Detecta candidatos por API (ítems con `Path` que no existe o con
   `TotalRecordCount` 0 en series):
   ```bash
   curl -s -H "X-Emby-Token: $JELLYFIN_API_KEY" \
     "$JELLYFIN_URL/Items?Recursive=true&IncludeItemTypes=Series&Fields=Path" \
     | python3 -c "import json,sys; [print(i.get('Name'), i.get('Path')) for i in json.load(sys.stdin)['Items']]"
   ```
2. Verifica cada candidato: ¿el archivo existe en el monte/Drive de origen?
   - Existe → el problema es el monte: repara el monte, re-escanea, NO borres.
   - No existe en ningún origen (ni Drive ni S3) → candidato a purga.
3. Purga desde la web (ítem → ⋮ → Eliminar) o por API `DELETE /Items/{id}`.
   Solo lo verificado en el paso 2.
4. Re-escanea la biblioteca y confirma que el ítem desapareció y que el
   resto sigue reproduciendo.

## Verificación
```bash
# Tras la purga, el ítem ya no debe salir en la búsqueda:
curl -s -H "X-Emby-Token: $JELLYFIN_API_KEY" \
  "$JELLYFIN_URL/Search/Hints?searchTerm=Loki&limit=5"
```

## Errores comunes
- Borrar en Jellyfin no borra el archivo en Drive: son dos cosas distintas.
  Si el archivo existe en Drive, el ítem volverá al re-escanear.
- Purgar con el monte caído: Jellyfin marca DELETEs que fallan; no fuerces
  borrados mientras los 8 montes no estén arriba.

## Reversión
Un ítem borrado de Jellyfin se recupera re-añadiendo su archivo y
re-escaneando (si el archivo sigue existiendo en origen).
