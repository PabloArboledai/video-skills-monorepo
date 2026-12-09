#!/usr/bin/env bash
# video-analysis-pipeline / pipeline.sh
# Reproduce TODO el análisis de un video o playlist de YouTube:
#   metadata + descripción + capítulos + transcripción + tutorial base + skill base.
# Uso:
#   pipeline.sh <URL-video-o-playlist> [directorio-salida]
#   pipeline.sh https://www.youtube.com/playlist?list=PLxxxx
#   pipeline.sh https://youtu.be/VIDEOID
# Requisitos: yt-dlp, python3 + youtube-transcript-api, jq (opcional).
# En la VM de Muse la salida directa a internet está bloqueada: correr en una
# máquina con internet (Lenovo/ASUS/HP One/fleet) o donde yt-dlp funcione.
set -euo pipefail

URL="${1:-}"
OUT="${2:-./out}"
if [ -z "$URL" ]; then echo "Uso: $0 <url-video-o-playlist> [salida]"; exit 2; fi
command -v yt-dlp >/dev/null || { echo "FALTA yt-dlp: pip install --user yt-dlp"; exit 1; }
mkdir -p "$OUT"

echo "== 1/4 lista (flat-playlist) =="
yt-dlp --flat-playlist --print "%(id)s\t%(title)s\t%(duration)s\t%(uploader)s\t%(webpage_url)s" \
  "$URL" > "$OUT/playlist.tsv" || true
echo "videos listados: $(wc -l < "$OUT/playlist.tsv")"

echo "== 2/4 metadata + descripción + capítulos por video =="
while IFS=$'\t' read -r id title dur uploader pageurl; do
  [ -z "$id" ] && continue
  d="$OUT/$id"; mkdir -p "$d"
  yt-dlp --skip-download --write-info-json --write-description --write-subs \
    --write-auto-subs --sub-langs "es.*,en.*" --sub-format "vtt/best" \
    --output "$d/%(id)s" "$pageurl" 2>"$d/yt-dlp.err" || echo "WARN $id: ver $d/yt-dlp.err"
  # capítulos a JSON legible
  if [ -f "$d/$id.info.json" ]; then
    python3 - "$d/$id.info.json" <<'PY' 2>/dev/null || true
import json,sys
p=sys.argv[1]
d=json.load(open(p))
print(json.dumps({"id":d.get("id"),"title":d.get("title"),"uploader":d.get("uploader"),
 "duration":d.get("duration"),"upload_date":d.get("upload_date"),
 "webpage_url":d.get("webpage_url"),"chapters":d.get("chapters") or [],
 "description":d.get("description") or ""},ensure_ascii=False,indent=2))
PY
  fi
done < "$OUT/playlist.tsv"

echo "== 3/4 transcripciones (youtube-transcript-api) =="
if python3 -c "import youtube_transcript_api" 2>/dev/null; then
  while IFS=$'\t' read -r id title dur uploader pageurl; do
    [ -z "$id" ] && continue
    python3 "$(dirname "$0")/transcript_fetch.py" "$id" "$OUT/$id/transcript.txt" 2>/dev/null \
      || echo "WARN sin transcripción: $id"
  done < "$OUT/playlist.tsv"
else
  echo "WARN youtube-transcript-api no instalado: pip install --user youtube-transcript-api"
fi

echo "== 4/4 índice =="
python3 "$(dirname "$0")/build_index.py" "$OUT" || true
echo "OK salida en $OUT"
