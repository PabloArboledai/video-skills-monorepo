# Auditoría de huecos — los 43 videos + Kaggle (2026-12-11)

Orden de Rubén (relay WhatsApp 10:44 MST): "falta muchísimo por hacer".
Auditoría directa del repo, números medidos hoy:

## Estado medido (44 carpetas de video)

| Dato | Antes (2026-12-10) | Hoy tras el análisis 36/37 |
|---|---|---|
| Transcripción completa | 2/44 | **4/44** (#35, #36, #37, #43) |
| Descripción completa | 3/44 | 3/44 (+ enlaces de 36/37 en metadata) |
| ID de video guardado | 0/44 | 4/44 (#35, #36, #37, #43) |
| Duración verificada | 2/44 | 4/44 |
| Tutorial con pasos reales del video | ~4/50 | 6/50 (#35, #36, #37, #43 + generados) |

Los otros 40 videos siguen en "solo título/posición": tutorial
generado desde el título + docs oficiales, sin transcripción, sin
descripción, sin enlaces seguidos. Rubén tiene razón: falta muchísimo.

## Huecos concretos encontrados hoy

1. **#36 y #37 eran stubs** ("Transcripción NO DISPONIBLE", 3 pasos
   genéricos). Hoy: transcripción completa, descripción, enlaces,
   tutorial y skill reescritos con timestamps.
2. **IDs no guardados:** ni siquiera los videos con transcript tenían
   su ID en `metadata.json`. Corregido para 35/36/37/43.
3. **Enlaces de descripciones sin seguir:** del #35 salieron Skin
   Manager, Intros, Trakt, OpenSubtitles, Fanart (ya en la base). De
   #36/#37: Jellyflix Reddit, awesome-jellyfin, prerolls.video (ya en
   la base). Quedan los relacionados con ID sin procesar:
   `5_dAtR2QNek` (organizar series), `SLzBe9jhix4` (universo de
   plugins), `-cP6bQo-80k` (servidor casero), `B9D_AQlhoIg` (dominio
   no confiable) + 6 de Nextcloud.
4. **#38 personalización definitiva** ("La guía DEFINITIVA de
   PERSONALIZACION", citado en la descripción del #35): sin ID, sin
   transcript. Es el video más importante que falta para este frente.
5. **Skills genéricas:** `jellyfin-css-themes` y
   `jellyfin-intros-netflix` reescritas hoy con datos del video; el
   resto de skills de videos sin transcript heredan el mismo hueco.

## Cómo se completa (vía probada hoy)

La ruta Lenovo funciona y es rápida: `yt-dlp` para metadata/descripción
y `youtube-transcript-api` para transcripción, base64 por stdout para
UTF-8 limpio (2-9 s por video medidos hoy). Plan:

1. Enumerar la playlist en Lenovo (`yt-dlp --flat-playlist`) → IDs de
   los 42 de una vez.
2. Por video: descripción + transcript + enlaces → `metadata.json`,
   `transcript.txt`, tutorial reescrito, skill actualizada.
3. Cada enlace/repo nuevo entra a la base de personalización o al
   catálogo que toque, con fuente y fecha.
4. Commit+push con recibo por tanda (GitHub antes de lanzar).

Ritmo medido hoy: 2 videos completos (metadata + descripción +
transcript + análisis) en ~15 min de reloj incluyendo la base de 251
entradas. Los 40 restantes son tandas del loop, no un bloqueo.
