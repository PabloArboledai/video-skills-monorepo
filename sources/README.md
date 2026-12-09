# sources/ — fuentes, enlaces y recursos por video

Cada video tiene su carpeta en `videos/<slug>/` con:
- `metadata.json` — título, canal, URL, duración, fecha (lo verificado)
- `descripcion.txt` — descripción tal como la entrega YouTube (si se obtuvo)
- `transcript.txt` — transcripción (si se obtuvo)
- `capitulos.json` — capítulos con tiempos (si los hay)
- `fuentes.md` — enlaces citados en la descripción del video

## Enlaces verificados (de descripciones obtenidas de verdad)

| Recurso | URL | De qué video |
|---|---|---|
| Ko-fi del creador (José Sánchez) | https://ko-fi.com/josesanchezhuman | #35 (descripción verificada) |
| Trakt | https://trakt.tv | #35 |
| Open Subtitles | https://opensubtitles.com | #35 |
| Fanart.tv | https://fanart.tv | #35 |
| Jellyfin — docs oficiales de plugins | https://jellyfin.org/docs/general/server/plugins/ (truncada en la fuente: `.../general/ser...`) | #35 |
| Repo intros (BrianCArnold) | https://github.com/BrianCArnold/jelly... (truncada en la fuente) | #35 |
| Repo Skin Manager (danieladov) | https://github.com/danieladov/jellyfi... (truncada en la fuente) | #35 |
| Discord (video suelto Docker) | discord.gg/ZsUpJJc | Video suelto #43 |
| Gist Docker Compose Jellyfin (HectorPulido) | https://gist.github.com/HectorPulido/... (truncada en la fuente) | Video suelto #43 |
| Trash-guides (servicios opcionales) | https://trash-guides.info/ | Video suelto #43 |

> Las URLs truncadas con `...` vienen así del texto rastreado de YouTube;
> NO se completaron a mano. Para la URL exacta, abrir el video y copiarla
> de su descripción, o correr `pipeline.sh` en una máquina con internet.

## Enlaces generales del ecosistema

- Jellyfin: https://jellyfin.org + docs https://jellyfin.org/docs/
- yt-dlp: https://github.com/yt-dlp/yt-dlp
- youtube-transcript-api: https://github.com/jdepoix/youtube-transcript-api
- Ubuntu Server: https://ubuntu.com/download/server
- Nextcloud: https://nextcloud.com
- Tailscale: https://tailscale.com
- CasaOS: https://www.casaos.io (video de instalación enlazado en el video suelto)
- Docker: https://docs.docker.com
