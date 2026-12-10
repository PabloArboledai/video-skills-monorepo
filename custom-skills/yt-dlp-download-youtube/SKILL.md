---
name: yt-dlp-download-youtube
description: "Descarga videos y audio de YouTube (y 1000+ sitios) con yt-dlp: lista, descarga, audio mp3, playlists. Úsala para bajar contenido o para analizar videos sin navegador."
---

# yt-dlp: descarga de YouTube

> Corrección de término dictado: "YETEP" / "YT de LP" = **yt-dlp**.

## Cuándo usarla
- Descargar un video o su audio; listar una playlist sin descargar nada.
- Sacar metadata/descripción/subtítulos de un video para analizarlo.

## Instalación
```bash
pip install --user yt-dlp
# o binario:
curl -L https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp \
  -o ~/workspace/.bin/yt-dlp && chmod +x ~/workspace/.bin/yt-dlp
yt-dlp --version
```

## Recetas
```bash
# Listar playlist (sin descargar)
yt-dlp --flat-playlist --print "%(id)s %(title)s %(duration)s %(uploader)s %(webpage_url)s" \
  "https://www.youtube.com/playlist?list=PLxxxx"

# Metadata + descripción + subtítulos (sin descargar el video)
yt-dlp --skip-download --write-info-json --write-description \
  --write-subs --write-auto-subs --sub-langs "es.*,en.*" --sub-format vtt \
  "https://www.youtube.com/watch?v=VIDEOID"

# Solo audio mp3
yt-dlp -x --audio-format mp3 "https://www.youtube.com/watch?v=VIDEOID"

# Mejor video+audio mp4
yt-dlp -f "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]" "https://www.youtube.com/watch?v=VIDEOID"
```

## Verificación
```bash
yt-dlp --version
ls -la *.info.json *.vtt 2>/dev/null   # tras la receta de metadata
```

## Errores comunes
- `ERROR: Unable to extract`: yt-dlp desactualizado → `pip install -U yt-dlp`.
- Sin red en la VM de Muse: el egress está bloqueado; corre en una máquina
  con internet (Lenovo/ASUS/HP One/fleet) o usa `browser.open`.
- Formato no disponible: `yt-dlp -F URL` lista formatos y elige con `-f`.

## Herramienta de este repo
`tools/yt-dlp-download.sh <url> [dir] [--audio|--video]`
