# run-lenovo-transcripts.ps1 — transcripciones de YouTube vía IP residencial (Lenovo)
# Corre EN Lenovo (Windows, PowerShell), NO en esta VM ni en fleet-1 (AWS está
# bloqueado por YouTube: "Sign in to confirm you're not a bot" / RequestBlocked).
# Sin cookies, sin credenciales de YouTube, sin secretos.
#
# Qué hace:
#   1. Enumera la playlist con yt-dlp --flat-playlist (saca los 42 video IDs).
#   2. Por cada ID baja la transcripción (es, es-419, en) con youtube-transcript-api.
#   3. Guarda cada una en C:\Users\Usuario\yt-transcripts\<video_id>.txt
#      (luego se traen a esta VM con: mesh.py ssh lenovo 'type <archivo>' > videos/<slug>/transcript.txt)
#
# Requisitos previos en Lenovo (ya instalados 2026-12-09 15:49 MST):
#   python -m pip install --user yt-dlp youtube-transcript-api
#   (yt-dlp.exe queda fuera del PATH: se usa siempre python -m yt_dlp)
#
# Uso en Lenovo (desde esta VM, por mesh):
#   mesh.py ssh lenovo 'powershell -File C:\Users\Usuario\run-lenovo-transcripts.ps1'
#   (primero subir este archivo: ver NOTA-SCP abajo)
#
# NOTA-SCP: mesh.py scp NO funciona a Lenovo (banner timeout / cuelgue 90 s,
# verificado 2026-12-09 15:50 MST). Para subir este .ps1 a Lenovo hay dos vías
# que SÍ funcionan: (a) pegar su contenido por mesh ssh con powershell
# Set-Content, o (b) reintentar scp en oleada buena. La bajada de resultados
# usa SIEMPRE stdout: mesh.py ssh lenovo 'type <archivo>' > local.txt
# (verificado byte-exacto 2026-12-09: 3.258 y 29.777 B idénticos).
#
# Estado 2026-12-09 15:50 MST: 2/43 transcripciones ya sacadas por esta vía
# (#35 s3ad_aCwsbw, 79 segmentos; #43 _byYjHgJo8U, 647 segmentos).
# Este script cubre los 42 de la playlist; los 2 ya hechos se saltan si el
# .txt existe.

$ErrorActionPreference = "Continue"
$OutDir = "C:\Users\Usuario\yt-transcripts"
$Fetcher = "C:\Users\Usuario\transcript_fetch.py"
$Playlist = "https://www.youtube.com/playlist?list=PL9k8nMt_92os2wsIqGTqHtXgT2m_bo6Qm"

New-Item -ItemType Directory -Force -Path $OutDir | Out-Null

# 1/3 — fetcher (misma lógica que video-analysis-pipeline/transcript_fetch.py)
if (-not (Test-Path $Fetcher)) {
    @'
import sys
from youtube_transcript_api import YouTubeTranscriptApi
vid, out = sys.argv[1], sys.argv[2]
try:
    api = YouTubeTranscriptApi()
    tr = api.fetch(vid, languages=["es", "es-419", "en"])
    lines = []
    for seg in tr:
        t = seg.start
        lines.append(f"[{int(t//60):02d}:{int(t%60):02d}] {seg.text}")
    open(out, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print(f"OK {vid}: {len(lines)} segmentos -> {out}")
except Exception as e:
    print(f"SIN transcripcion {vid}: {type(e).__name__}: {e}", file=sys.stderr)
    sys.exit(1)
'@ | Set-Content -Path $Fetcher -Encoding UTF8
}

# 2/3 — enumerar playlist (IDs, uno por línea)
$idsFile = Join-Path $OutDir "playlist-ids.txt"
python -m yt_dlp --flat-playlist --print "%(id)s" $Playlist > $idsFile
$ids = Get-Content $idsFile | Where-Object { $_ -match '^[A-Za-z0-9_-]{11}$' }
Write-Host "IDs en playlist: $($ids.Count)"

# 3/3 — transcripción por video (salta las que ya existen)
$ok = 0; $fail = 0
foreach ($id in $ids) {
    $dest = Join-Path $OutDir "$id.txt"
    if (Test-Path $dest) { Write-Host "YA $id"; $ok++; continue }
    python $Fetcher $id $dest
    if ($LASTEXITCODE -eq 0) { $ok++ } else { $fail++; Write-Host "FALLO $id" }
}
Write-Host "RESUMEN ok=$ok fallo=$fail total=$($ids.Count) dir=$OutDir"
