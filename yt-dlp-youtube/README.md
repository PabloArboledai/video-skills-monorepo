# yt-dlp / YouTube — carpeta del ecosistema

> **Corrección de término dictado (voz a texto):** lo que Rubén dictó como
> "YETEP", "YTPL" o "YT de LP" es **yt-dlp** y el ecosistema de YouTube
> (yt-dlp, YouTube Playlist, descarga y análisis de YouTube). No existe
> ningún producto llamado YETEP / LP / YTPL. En todo el repo se usan los
> nombres técnicos correctos. Esta carpeta se llamaba `yetep-lp/` en el
> encargo inicial y se renombró a `yt-dlp-youtube/`.

## Qué es yt-dlp

Descargador de video/audio de YouTube (y 1000+ sitios) por línea de
comandos. Es la herramienta base de `video-analysis-pipeline/`.

## Instalación

```bash
pip install --user yt-dlp
# o binario directo:
curl -L https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp \
  -o ~/workspace/.bin/yt-dlp && chmod +x ~/workspace/.bin/yt-dlp
yt-dlp --version
```

## Recetas (las que usa este monorepo)

```bash
# 1. Listar una playlist SIN descargar nada (id, título, duración, canal, URL)
yt-dlp --flat-playlist \
  --print "%(id)s %(title)s %(duration)s %(uploader)s %(webpage_url)s" \
  "https://www.youtube.com/playlist?list=PL9k8nMt_92os2wsIqGTqHtXgT2m_bo6Qm"

# 2. Metadata + descripción + subtítulos (es/en) de un video, sin descargar el video
yt-dlp --skip-download --write-info-json --write-description \
  --write-subs --write-auto-subs --sub-langs "es.*,en.*" --sub-format vtt \
  "https://www.youtube.com/watch?v=VIDEOID"

# 3. Descargar solo el audio en mp3 (para música / audiolibros)
yt-dlp -x --audio-format mp3 "https://www.youtube.com/watch?v=VIDEOID"

# 4. Mejor video+audio en mp4
yt-dlp -f "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]" "https://www.youtube.com/watch?v=VIDEOID"

# 5. Toda una playlist a una carpeta, con título como nombre
yt-dlp -o "%(playlist_index)s - %(title)s.%(ext)s" \
  "https://www.youtube.com/playlist?list=PLxxxx"
```

## youtube-transcript-api

Transcripciones sin descargar el video:

```bash
pip install --user youtube-transcript-api
python3 ../video-analysis-pipeline/transcript_fetch.py VIDEOID salida.txt
```

## Verificación

```bash
yt-dlp --version
yt-dlp --flat-playlist --print "%(id)s" "https://www.youtube.com/playlist?list=PLxxxx" | wc -l
```

## Enlaces

- yt-dlp: https://github.com/yt-dlp/yt-dlp
- youtube-transcript-api: https://github.com/jdepoix/youtube-transcript-api
- Documentación de formatos: `yt-dlp --help | grep -A5 format`
