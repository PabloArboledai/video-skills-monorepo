#!/usr/bin/env python3
"""transcript_fetch.py — baja la transcripción de un video de YouTube.

Uso: transcript_fetch.py <video_id> [salida.txt]
Intenta es, es-419, en y auto. Si no hay transcripción, exit 1 y mensaje claro.
Requiere: pip install youtube-transcript-api
"""
import sys

def main():
    vid = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else f"{vid}.transcript.txt"
    try:
        from youtube_transcript_api import YouTubeTranscriptApi
    except ImportError:
        print("FALTA youtube-transcript-api: pip install youtube-transcript-api", file=sys.stderr)
        return 2
    try:
        api = YouTubeTranscriptApi()
        tr = api.fetch(vid, languages=["es", "es-419", "en"])
        lines = []
        for seg in tr:
            t = seg.start
            lines.append(f"[{int(t//60):02d}:{int(t%60):02d}] {seg.text}")
        open(out, "w", encoding="utf-8").write("\n".join(lines) + "\n")
        print(f"OK {vid}: {len(lines)} segmentos -> {out}")
        return 0
    except Exception as e:  # noqa: BLE001 - el motivo exacto importa
        print(f"SIN transcripción {vid}: {type(e).__name__}: {e}", file=sys.stderr)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
