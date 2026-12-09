#!/usr/bin/env python3
"""MCP server: jellyfin-docs (sin dependencias, solo stdlib).

Busca en la documentación local de Jellyfin del repo y responde qué
endpoint de la API hace qué. No habla con el servidor vivo ni hace red:
solo lee archivos .md/.txt/.css/.sh/.py del repo.

Config por entorno (opcional):
  JELLYFIN_DOCS_ROOTS  raíces separadas por ':' (por defecto las del repo)

Herramientas:
  - buscar-doc(query, max_results=10): archivos y líneas que mencionan la consulta
  - leer-seccion(file, heading): sección de un doc bajo un encabezado
  - listar-endpoints(filter=""): endpoints de la API Jellyfin 12 (tabla curada)

Uso (Muse/CiverCode):
  {"command": "python3", "args": ["<repo>/mcp-servers/jellyfin-docs/server.py"]}
"""
import json
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
KIT = os.path.expanduser("~/workspace/your_files/civerplay-jellyfin-kit")

DEFAULT_ROOTS = [
    os.path.join(REPO, "skills"),
    os.path.join(REPO, "docs"),
    os.path.join(REPO, "tutorials"),
    os.path.join(REPO, "jellyfin"),
    os.path.join(REPO, "jellyfin-docs"),
    os.path.join(REPO, "jellyfin-plugins-skins"),
    KIT,
]

ROOTS = [r for r in os.environ.get("JELLYFIN_DOCS_ROOTS", "").split(":") if r] or DEFAULT_ROOTS
INDEXABLE = (".md", ".txt", ".css", ".sh", ".py")
SKIP_DIRS = {".git", "__pycache__", "node_modules", "upstream"}  # upstream: copias prístinas, no duplicar resultados (igual que search-docs.py)

# Tabla curada de la API Jellyfin 12 (fuente canónica: OpenAPI oficial
# https://api.jellyfin.org/openapi/jellyfin-openapi-stable.json).
# Auth 12.x: Authorization: MediaBrowser Token="<key>" (X-Emby-Token da 401).
ENDPOINTS = [
    ("GET", "/System/Info", "Versión, nombre y estado del servidor."),
    ("GET", "/System/Info/Public", "Info pública del servidor (sin key)."),
    ("GET", "/health", "Salud del servidor."),
    ("GET", "/Users", "Usuarios (sin contraseñas ni datos sensibles)."),
    ("GET", "/Users/{userId}", "Un usuario por id."),
    ("GET", "/Library/VirtualFolders", "Bibliotecas virtuales y sus rutas."),
    ("GET", "/Library/Media/Updated", "Ver estado de actualización (con libraryId)."),
    ("POST", "/Library/Refresh", "Re-escanea todas las bibliotecas."),
    ("POST", "/Library/Media/Updated?libraryId={id}", "Re-escanea una biblioteca."),
    ("GET", "/Search/Hints?searchTerm={q}&limit=20", "Búsqueda (pistas)."),
    ("GET", "/Items", "Listar media (parentId, recursive, includeItemTypes...; sin anyProviderIdEquals)."),
    ("GET", "/Items/{itemId}", "Un ítem por id."),
    ("POST", "/Items/{itemId}", "Actualizar un ítem (BaseItemDto completo)."),
    ("POST", "/Items/{itemId}/Images/{imageType}", "Subir imagen (body en base64, no bytes crudos)."),
    ("GET", "/Plugins", "Plugins instalados."),
    ("GET", "/ScheduledTasks", "Tareas programadas y último resultado."),
    ("POST", "/ScheduledTasks/Running/{taskId}", "Lanzar una tarea programada."),
    ("GET", "/Branding/Configuration", "Configuración de branding."),
    ("GET", "/Auth/Keys", "Listar API keys (admin)."),
    ("POST", "/Auth/Keys", "Crear API key (admin)."),
    ("DELETE", "/Auth/Keys/{key}", "Borrar API key (admin)."),
    ("GET", "/Sessions", "Sesiones activas."),
    ("POST", "/Sessions/{sessionId}/Playing", "Reportar reproducción en curso."),
    ("GET", "/Videos/{itemId}/stream", "Stream de vídeo."),
    ("GET", "/Audio/{itemId}/stream", "Stream de audio."),
    ("GET", "/Library/Genres", "Géneros de la biblioteca."),
    ("GET", "/Shows/NextUp", "Próximos episodios."),
]


def _iter_files():
    for root in ROOTS:
        if not os.path.isdir(root):
            continue
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
            for fn in filenames:
                if fn.endswith(INDEXABLE):
                    yield os.path.join(dirpath, fn)


def t_buscar_doc(a):
    q = (a.get("query") or "").strip()
    if not q:
        return {"error": "falta query"}
    try:
        max_results = int(a.get("max_results", 10))
    except (TypeError, ValueError):
        max_results = 10
    q_low = q.lower()
    out = []
    for path in _iter_files():
        try:
            with open(path, encoding="utf-8", errors="replace") as f:
                for i, line in enumerate(f, 1):
                    if q_low in line.lower():
                        out.append({"file": os.path.relpath(path, REPO),
                                    "line": i, "text": line.strip()[:300]})
                        if len(out) >= max_results:
                            return out
        except OSError:
            continue
    return out or {"note": f"sin resultados locales para: {q}"}


def t_leer_seccion(a):
    rel = (a.get("file") or "").strip()
    heading = (a.get("heading") or "").strip()
    if not rel or not heading:
        return {"error": "faltan file y heading"}
    path = rel if os.path.isabs(rel) else os.path.join(REPO, rel)
    allowed = [os.path.abspath(r) for r in ROOTS] + [os.path.abspath(REPO)]
    apath = os.path.abspath(path)
    if not any(apath == r or apath.startswith(r + os.sep) for r in allowed):
        return {"error": "file fuera de las raíces de docs permitidas"}
    try:
        with open(apath, encoding="utf-8", errors="replace") as f:
            lines = f.readlines()
    except OSError as e:
        return {"error": f"no se pudo leer {rel}: {e}"}
    h_low = heading.lower()
    start = None
    level = None
    for i, line in enumerate(lines):
        m = re.match(r"^(#{1,6})\s+(.*)", line.rstrip("\n"))
        if m and h_low in m.group(2).lower():
            start, level = i, len(m.group(1))
            break
    if start is None:
        return {"error": f"encabezado no encontrado: {heading} (en {rel})"}
    out = []
    for line in lines[start + 1:]:
        m = re.match(r"^(#{1,6})\s+", line.rstrip("\n"))
        if m and len(m.group(1)) <= level:
            break
        out.append(line.rstrip("\n"))
    return {"file": rel, "heading": lines[start].strip(),
            "text": "\n".join(out).strip()[:8000]}


def t_listar_endpoints(a):
    f = (a.get("filter") or "").strip().lower()
    rows = [{"method": m, "path": p, "description": d}
            for m, p, d in ENDPOINTS
            if not f or f in (m + " " + p + " " + d).lower()]
    return {"count": len(rows), "auth_12x": 'Authorization: MediaBrowser Token="<key>"',
            "spec": "https://api.jellyfin.org/openapi/jellyfin-openapi-stable.json",
            "endpoints": rows}


TOOLS = {
    "buscar-doc": (t_buscar_doc, "Busca texto en los docs locales de Jellyfin del repo (archivo, línea, fragmento).",
                   {"type": "object", "properties": {"query": {"type": "string"}, "max_results": {"type": "integer"}}}),
    "leer-seccion": (t_leer_seccion, "Lee la sección de un doc bajo un encabezado.",
                     {"type": "object", "properties": {"file": {"type": "string"}, "heading": {"type": "string"}}}),
    "listar-endpoints": (t_listar_endpoints, "Endpoints de la API Jellyfin 12 (método, ruta, descripción); filtra por palabra.",
                         {"type": "object", "properties": {"filter": {"type": "string"}}}),
}


def handle(msg):
    method = msg.get("method", "")
    mid = msg.get("id")
    if method == "initialize":
        return {"jsonrpc": "2.0", "id": mid, "result": {
            "protocolVersion": "2024-11-05", "capabilities": {"tools": {}},
            "serverInfo": {"name": "jellyfin-docs", "version": "1.0.0"}}}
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
