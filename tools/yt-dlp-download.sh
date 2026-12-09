#!/usr/bin/env bash
# tools/yt-dlp-download.sh — descarga un video/audio de YouTube con yt-dlp.
# Uso:
#   yt-dlp-download.sh <url> [dir] [--audio|--video]
#   yt-dlp-download.sh "https://www.youtube.com/watch?v=VIDEOID" ~/Videos
set -euo pipefail
URL="${1:-}"; DIR="${2:-.}"; MODE="${3:---video}"
[ -n "$URL" ] || { echo "Uso: $0 <url> [dir] [--audio|--video]"; exit 2; }
command -v yt-dlp >/dev/null || { echo "FALTA yt-dlp: pip install --user yt-dlp"; exit 1; }
mkdir -p "$DIR"
if [ "$MODE" = "--audio" ]; then
  yt-dlp -x --audio-format mp3 -o "$DIR/%(title)s.%(ext)s" "$URL"
else
  yt-dlp -f "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]" -o "$DIR/%(title)s.%(ext)s" "$URL"
fi
echo "OK en $DIR"
