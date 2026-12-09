---
name: youtube-transcript-extract
description: "Saca la transcripción de un video de YouTube con youtube-transcript-api o con los subtítulos de yt-dlp. Úsala para convertir un video en texto analizable."
---

# youtube-transcript-api: transcripciones

## Cuándo usarla
- Convertir un video en texto (para resumir, tutorizar o auditar).
- Cuando yt-dlp no trae subtítulos o se quiere solo el texto limpio.

## Instalación
```bash
pip install --user youtube-transcript-api
```

## Uso
```bash
# Herramienta de este repo (escribe transcript.txt con marcas [MM:SS]):
python3 video-analysis-pipeline/transcript_fetch.py VIDEOID salida.txt

# Directo en Python:
python3 - <<'PY'
from youtube_transcript_api import YouTubeTranscriptApi
tr = YouTubeTranscriptApi().fetch("VIDEOID", languages=["es", "es-419", "en"])
print("\n".join(f"[{int(s.start//60):02d}:{int(s.start%60):02d}] {s.text}" for s in tr))
PY
```

## Alternativa (si no hay transcripción automática)
```bash
# yt-dlp baja los subtítulos .vtt si existen (manuales o automáticos):
yt-dlp --skip-download --write-subs --write-auto-subs \
  --sub-langs "es.*,en.*" --sub-format vtt "https://www.youtube.com/watch?v=VIDEOID"
```

## Verificación
```bash
wc -l salida.txt        # nº de segmentos
head -3 salida.txt      # debe verse [00:00] texto...
```

## Errores comunes
- `TranscriptsDisabled`: el video no tiene subtítulos → usa descripción +
  capítulos, y marca el tutorial como "solo descripción", sin inventar pasos.
- `NoTranscriptFound` en es: prueba solo `en` o `--write-auto-subs`.
- Sin red en la VM de Muse: corre en máquina con internet.

## Herramienta de este repo
`video-analysis-pipeline/transcript_fetch.py` y `pipeline.sh` (paso 3/4).
