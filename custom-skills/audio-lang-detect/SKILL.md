---
name: audio-lang-detect
description: "Detecta el idioma de audio de películas de CiverPlay/Jellyfin por película (muestras + faster-whisper, latino vs castellano) y clasifica para archivado. Usar cuando hay que saber en qué idioma está el audio de una o todas las películas, o proponer la lista de archivado."
---

# Audio Language Detect (CiverPlay)

## Qué hace

Clasifica el audio de cada película de Jellyfin "CiverPlay de Sherlyn"
(Lenovo) en: `es-latino`, `es-castellano`, `es-indeterminado`, `en`,
`otro:<lang>`, `indeterminado`, `sin-audio`, `error`. Solo clasifica y
propone archivado; **nunca borra ni mueve nada sin lista aprobada**.

## Módulo

`~/workspace/jellyfin-verify/audio_lang/` — paquete Python reutilizable
(venv en Lenovo: `D:\civer_media\jellyfin-verify\audio_lang\.venv`,
Python 3.12, faster-whisper tiny CPU int8; ffmpeg/ffprobe los de
Jellyfin en `D:\Jellyfin\jellyfin\`). Documentación completa:
`~/workspace/jellyfin-verify/README-AUDIO-LANG.md`. GPU: `docs/GPU_CLOUD.md`.

## Un solo comando

```bash
# UNA película (desde esta VM, vía mesh SSH a Lenovo):
~/workspace/jellyfin-verify/audio_lang/detect-one.sh "F:\Peliculas\Thor (2011)\Thor (2011).mp4"
~/workspace/jellyfin-verify/audio_lang/detect-one.sh --id <jellyfin-id>

# TODAS en paralelo (resume automático; --limit 500 para un bloque):
~/workspace/jellyfin-verify/audio_lang/detect-all.sh --limit 500 --workers 4
~/workspace/jellyfin-verify/audio_lang/detect-all.sh --only-prefix "F:\Peliculas"

# En Lenovo directo:
D:\civer_media\jellyfin-verify\audio_lang\run-one.bat "<ruta>"
D:\civer_media\jellyfin-verify\audio_lang\run-all.bat --limit 500 --workers 4
```

## Sincronizar cambios

Tras editar el módulo aquí: `~/workspace/jellyfin-verify/audio_lang/sync-to-lenovo.sh`
(sube el zip y lo expande en `D:\civer_media\jellyfin-verify\`).

## Resultados

- `~/workspace/jellyfin-verify/results/audio_lang_results.jsonl` (canónico)
  y `.csv` — clave `jellyfin_id` (o ruta si no hay Id), misma clave que
  `verification_results.csv` del frente de playback.
- `results/audio_lang_archive_proposal.csv/.md` — propuesta de archivado.
- Conteos: `python -m audio_lang counts` (en Lenovo, en el venv).

## Método (resumen)

ffprobe (pistas+duración) → ffmpeg 3×30 s (10%/45%/80%, 16 kHz mono) →
faster-whisper tiny detecta idioma por muestra + transcribe → dialecto
por marcadores léxicos latino vs castellano (margen <2 = indeterminado).
Pista default; `multi_track=true` si hay varias con idiomas distintos
(re-analizar con `--track N`).

## GPU (Kaggle/Colab)

`python -m audio_lang.kaggle_colab export-samples --limit 500 --out samples-500.zip`
en Lenovo; kernel/notebook `colab/AudioLangDetect_GPU.ipynb` con large-v3
cuda float16; `merge-results` mezcla GPU+Lenovo. Sin credenciales en el flujo.
