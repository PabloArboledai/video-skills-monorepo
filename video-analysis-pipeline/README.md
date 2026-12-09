# video-analysis-pipeline

La herramienta que analiza videos de YouTube y los convierte en
metadata + transcripción + tutorial + skill. Es la misma que se usó para
analizar la playlist del curso de Jellyfin de este monorepo.

## Uso rápido

```bash
./pipeline.sh <URL-video-o-playlist> [directorio-salida]
./pipeline.sh https://www.youtube.com/playlist?list=PL9k8nMt_92os2wsIqGTqHtXgT2m_bo6Qm ./out-jellyfin
./pipeline.sh https://youtu.be/_byYjHgJo8U ./out-docker-jellyfin
```

## Qué hace (4 pasos)

1. **Lista** — `yt-dlp --flat-playlist` vuelca `playlist.tsv`
   (`id, título, duración, canal, URL`) sin descargar nada.
2. **Metadata** — por cada video: `--write-info-json --write-description
   --write-subs --write-auto-subs` (es/en, formato vtt). Deja `*.info.json`,
   descripción y capítulos.
3. **Transcripción** — `transcript_fetch.py` usa `youtube-transcript-api`
   (es, es-419, en) y escribe `transcript.txt` con marcas `[MM:SS]`.
   Si el video no tiene subtítulos, lo dice y sigue.
4. **Índice** — `build_index.py` genera `INDICE.md` con estado por video
   (transcripción completa / solo .vtt / solo descripción).

## Requisitos

```bash
pip install --user yt-dlp youtube-transcript-api
# o: descarga el binario de yt-dlp a ~/workspace/.bin/
```

> En la VM de Muse la salida directa a internet está bloqueada
> (proxy de egress con timeout a youtube.com, pypi.org y github.com,
> verificado 2026-12-09). Corre el pipeline en una máquina con internet
> (Lenovo, ASUS, HP One, fleet AWS) o usa la vía del navegador
> (`browser.open` sobre la URL del video, que sí devuelve descripción).
>
> Hallazgo 2026-12-09 21:40 UTC: el fwdproxy local (`ops/fwdproxy.py`,
> 127.0.0.1:18080, en ejecución) tampoco resuelve el bloqueo: el proxy de
> egress (`hatch-egress-proxy:3128`) acepta el CONNECT con auth y luego
> agota el timeout (25 s) estableciendo el túnel a api.github.com:443
> (verificado con `curl -v`: "Connection timed out"). El bloqueo es del
> egress aguas arriba, no de la autenticación. 8+ hosts probados
> (youtube, github, pypi, google, wikipedia, bing, example.com) dan el
> mismo timeout. No es un problema de credenciales.

## Archivos

| Archivo | Qué es |
|---|---|
| `pipeline.sh` | Orquestador de los 4 pasos |
| `transcript_fetch.py` | Transcripción por video (youtube-transcript-api) |
| `build_index.py` | Genera INDICE.md desde la salida |
| `README.md` | Este archivo |

## Verificación

```bash
ls out-jellyfin/ | wc -l            # nº de videos procesados
grep -c . out-jellyfin/*/transcript.txt | head   # segmentos por transcripción
cat out-jellyfin/INDICE.md
```

Si un video queda en "solo descripción", el tutorial que se genere debe
marcarlo como NO VERIFICADO y no inventar pasos.
