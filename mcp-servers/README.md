# MCP servers

Dos servidores MCP sin dependencias (Python 3, solo stdlib, JSON-RPC por stdio).
Probados 2026-12-09: `initialize` + `tools/list` responden; `server_status`
sin key responde error claro en vez de inventar.

## video-analysis (`mcp-servers/video-analysis/server.py`)

| Herramienta | Qué hace |
|---|---|
| `get_video_metadata(url)` | Metadata de un video (yt-dlp --dump-json, sin descargar) |
| `get_transcript(video_id)` | Transcripción (youtube-transcript-api, es/en) |
| `analyze_playlist(url)` | Lista plana de una playlist (id, título, duración, canal, URL) |
| `list_video_files(dir)` | Qué hay ya analizado en un directorio |

## jellyfin (`mcp-servers/jellyfin/server.py`)

Habla con CiverPlay (`http://192.168.1.86:8096` por defecto).
Config por entorno: `JELLYFIN_URL`, `JELLYFIN_API_KEY` (nunca en el repo).

| Herramienta | Qué hace |
|---|---|
| `server_status()` | /System/Info + versión |
| `list_libraries()` | Bibliotecas virtuales y rutas |
| `search(query)` | Búsqueda en la biblioteca |
| `refresh_library(library_id?)` | Re-escaneo (todas o una) |
| `list_users()` | Usuarios (nombre, id, admin) |
| `scheduled_tasks()` | Tareas programadas y último resultado |

## jellyfin-docs (`mcp-servers/jellyfin-docs/server.py`)

No habla con el servidor vivo ni hace red: solo lee los docs locales
del repo (skills, docs, `jellyfin-plugins-skins/`, kit CiverPlay).
Sin dependencias, solo stdlib. Excluye `.git` siempre.

| Herramienta | Qué hace |
|---|---|
| `buscar-doc(query, max_results?)` | Archivos y líneas que mencionan la consulta |
| `leer-seccion(file, heading)` | Sección de un doc bajo un encabezado |
| `listar-endpoints(filter?)` | Endpoints de la API Jellyfin 12 (27, tabla curada; auth 12.x: `Authorization: MediaBrowser Token="<key>"`) |

Probado 2026-12-09: `initialize` + `tools/list` responden; las 3
herramientas devuelven datos reales (buscar-doc, leer-seccion,
listar-endpoints con 27 filas).

## Config para Muse / CiverCode

```json
{
  "mcpServers": {
    "video-analysis": {"command": "python3", "args": ["<repo>/mcp-servers/video-analysis/server.py"]},
    "jellyfin": {"command": "python3", "args": ["<repo>/mcp-servers/jellyfin/server.py"],
      "env": {"JELLYFIN_URL": "http://192.168.1.86:8096", "JELLYFIN_API_KEY": "<tu-key>"}},
    "jellyfin-docs": {"command": "python3", "args": ["<repo>/mcp-servers/jellyfin-docs/server.py"]}
  }
}
```

`bootstrap/install.sh` deja este JSON en `~/.config/muse/mcp-video-skills.json`
(solo falta poner la key real).

## Probar a mano

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' \
  '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}' \
  | python3 mcp-servers/video-analysis/server.py
```
