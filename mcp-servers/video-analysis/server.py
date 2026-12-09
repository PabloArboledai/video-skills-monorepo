#!/usr/bin/env python3
"""MCP server: video-analysis (sin dependencias, solo stdlib).

Protocolo MCP por JSON-RPC sobre stdio. Herramientas:
  - get_video_metadata(url): metadata vía yt-dlp --dump-json (sin descargar)
  - get_transcript(video_id): transcripción vía youtube-transcript-api
  - analyze_playlist(url): lista plana de la playlist vía yt-dlp --flat-playlist
  - list_video_files(dir): lista lo ya analizado en un directorio

Uso (Muse/CiverCode):
  {"command": "python3", "args": ["<repo>/mcp-servers/video-analysis/server.py"]}

Requiere yt-dlp y youtube-transcript-api instalados para las herramientas
que los usan; si faltan, la herramienta responde con error claro, no inventa.
"""
import json
import os
import subprocess
import sys


def run(cmd, timeout=120):
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    return p.returncode, p.stdout, p.stderr


def tool_get_video_metadata(args):
    url = args.get("url", "")
    if not url:
        return {"error": "falta url"}
    rc, out, err = run(["yt-dlp", "--skip-download", "--dump-json", url])
    if rc != 0:
        return {"error": f"yt-dlp falló: {err.strip()[:500]}"}
    try:
        d = json.loads(out)
    except json.JSONDecodeError:
        return {"error": "yt-dlp no devolvió JSON válido"}
    return {"id": d.get("id"), "title": d.get("title"), "uploader": d.get("uploader"),
            "duration": d.get("duration"), "upload_date": d.get("upload_date"),
            "webpage_url": d.get("webpage_url"),
            "description": (d.get("description") or "")[:4000],
            "chapters": d.get("chapters") or []}


def tool_get_transcript(args):
    vid = args.get("video_id", "")
    if not vid:
        return {"error": "falta video_id"}
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "..", "..", "video-analysis-pipeline"))
    try:
        from youtube_transcript_api import YouTubeTranscriptApi
    except ImportError:
        return {"error": "falta youtube-transcript-api: pip install youtube-transcript-api"}
    try:
        api = YouTubeTranscriptApi()
        tr = api.fetch(vid, languages=["es", "es-419", "en"])
        return {"video_id": vid, "segments": len(tr),
                "text": "\n".join(f"[{int(s.start//60):02d}:{int(s.start%60):02d}] {s.text}" for s in tr)}
    except Exception as e:  # noqa: BLE001
        return {"error": f"sin transcripción: {type(e).__name__}: {e}"}


def tool_analyze_playlist(args):
    url = args.get("url", "")
    if not url:
        return {"error": "falta url"}
    rc, out, err = run(["yt-dlp", "--flat-playlist", "--print",
                        "%(id)s\t%(title)s\t%(duration)s\t%(uploader)s\t%(webpage_url)s", url])
    if rc != 0:
        return {"error": f"yt-dlp falló: {err.strip()[:500]}"}
    videos = []
    for line in out.strip().splitlines():
        parts = line.split("\t")
        if len(parts) >= 5:
            videos.append({"id": parts[0], "title": parts[1], "duration": parts[2],
                           "uploader": parts[3], "url": parts[4]})
    return {"count": len(videos), "videos": videos}


def tool_list_video_files(args):
    d = args.get("dir", "")
    if not d or not os.path.isdir(d):
        return {"error": "dir no existe"}
    return {"dir": d, "entries": sorted(os.listdir(d))}


TOOLS = {
    "get_video_metadata": (tool_get_video_metadata, "Metadata de un video de YouTube sin descargarlo (yt-dlp).",
                           {"type": "object", "properties": {"url": {"type": "string"}}}),
    "get_transcript": (tool_get_transcript, "Transcripción de un video de YouTube por su ID.",
                       {"type": "object", "properties": {"video_id": {"type": "string"}}}),
    "analyze_playlist": (tool_analyze_playlist, "Lista todos los videos de una playlist de YouTube.",
                         {"type": "object", "properties": {"url": {"type": "string"}}}),
    "list_video_files": (tool_list_video_files, "Lista archivos ya analizados en un directorio.",
                         {"type": "object", "properties": {"dir": {"type": "string"}}}),
}


def handle(msg):
    method = msg.get("method", "")
    mid = msg.get("id")
    if method == "initialize":
        return {"jsonrpc": "2.0", "id": mid, "result": {
            "protocolVersion": "2024-11-05",
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "video-analysis", "version": "1.0.0"}}}
    if method == "notifications/initialized":
        return None
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": mid, "result": {"tools": [
            {"name": n, "description": d, "inputSchema": s} for n, (_, d, s) in TOOLS.items()]}}
    if method == "tools/call":
        name = msg.get("params", {}).get("name", "")
        args = msg.get("params", {}).get("arguments", {}) or {}
        fn = TOOLS.get(name)
        if not fn:
            result = {"error": f"herramienta desconocida: {name}"}
        else:
            try:
                result = fn[0](args)
            except Exception as e:  # noqa: BLE001
                result = {"error": f"{type(e).__name__}: {e}"}
        return {"jsonrpc": "2.0", "id": mid, "result": {"content": [
            {"type": "text", "text": json.dumps(result, ensure_ascii=False, indent=2)}]}}
    return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"método no soportado: {method}"}}


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        resp = handle(msg)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
