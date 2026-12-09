#!/usr/bin/env python3
"""MCP server: jellyfin (sin dependencias, solo stdlib).

Habla con la API de un servidor Jellyfin (por defecto CiverPlay en Lenovo).
Config por entorno: JELLYFIN_URL, JELLYFIN_API_KEY (nunca en el repo).

Herramientas:
  - server_status(): /System/Info + versión
  - list_libraries(): bibliotecas virtuales y sus rutas
  - search(query): búsqueda en la biblioteca
  - refresh_library(library_id=None): re-escaneo (todas o una)
  - list_users(): usuarios (sin contraseñas ni datos sensibles)
  - scheduled_tasks(): tareas programadas y su último resultado

Uso (Muse/CiverCode):
  {"command": "python3", "args": ["<repo>/mcp-servers/jellyfin/server.py"],
   "env": {"JELLYFIN_URL": "http://192.168.1.86:8096", "JELLYFIN_API_KEY": "<key>"}}
"""
import json
import os
import sys
import urllib.request
import urllib.parse

BASE = os.environ.get("JELLYFIN_URL", "http://192.168.1.86:8096").rstrip("/")
KEY = os.environ.get("JELLYFIN_API_KEY", "")


def call(path, method="GET", body=None):
    if not KEY:
        return {"error": "falta JELLYFIN_API_KEY (variable de entorno)"}
    url = BASE + path
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    # Jellyfin 12: X-Emby-Token da 401; el header válido es
    # Authorization: MediaBrowser Token="<key>" (verificado 2026-09-13,
    # confirmado por el frente API 2026-12-09). Se envían ambos: el nuevo
    # manda, el legacy queda por compatibilidad con 10.x.
    req.add_header("Authorization", f'MediaBrowser Token="{KEY}"')
    req.add_header("X-Emby-Token", KEY)
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read().decode("utf-8", "replace")
            return json.loads(raw) if raw else {"ok": True, "status": r.status}
    except urllib.error.HTTPError as e:
        return {"error": f"HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:300]}"}
    except Exception as e:  # noqa: BLE001
        return {"error": f"{type(e).__name__}: {e}"}


def t_status(_):
    return call("/System/Info")


def t_libraries(_):
    libs = call("/Library/VirtualFolders")
    if isinstance(libs, list):
        return [{"name": l.get("Name"), "item_id": l.get("ItemId"),
                 "locations": l.get("Locations")} for l in libs]
    return libs


def t_search(a):
    q = a.get("query", "")
    if not q:
        return {"error": "falta query"}
    r = call("/Search/Hints?" + urllib.parse.urlencode({"searchTerm": q, "limit": 20}))
    if isinstance(r, dict) and "SearchHints" in r:
        return [{"name": h.get("Name"), "type": h.get("Type"),
                 "id": h.get("Id")} for h in r["SearchHints"]]
    return r


def t_refresh(a):
    lib = a.get("library_id")
    if lib:
        return call(f"/Library/Media/Updated?libraryId={urllib.parse.quote(lib)}", method="POST")
    return call("/Library/Refresh", method="POST")


def t_users(_):
    users = call("/Users")
    if isinstance(users, list):
        return [{"name": u.get("Name"), "id": u.get("Id"),
                 "is_admin": (u.get("Policy") or {}).get("IsAdministrator")} for u in users]
    return users


def t_tasks(_):
    tasks = call("/ScheduledTasks")
    if isinstance(tasks, list):
        return [{"name": t.get("Name"), "state": t.get("State"),
                 "last_run": (t.get("LastExecutionResult") or {}).get("EndTimeUtc")}
                for t in tasks]
    return tasks


TOOLS = {
    "server_status": (t_status, "Estado y versión del servidor Jellyfin.", {"type": "object", "properties": {}}),
    "list_libraries": (t_libraries, "Bibliotecas virtuales y sus rutas.", {"type": "object", "properties": {}}),
    "search": (t_search, "Busca en la biblioteca de Jellyfin.", {"type": "object", "properties": {"query": {"type": "string"}}}),
    "refresh_library": (t_refresh, "Re-escanea bibliotecas (todas, o una por library_id).", {"type": "object", "properties": {"library_id": {"type": "string"}}}),
    "list_users": (t_users, "Usuarios del servidor (nombre, id, admin).", {"type": "object", "properties": {}}),
    "scheduled_tasks": (t_tasks, "Tareas programadas y último resultado.", {"type": "object", "properties": {}}),
}


def handle(msg):
    method = msg.get("method", "")
    mid = msg.get("id")
    if method == "initialize":
        return {"jsonrpc": "2.0", "id": mid, "result": {
            "protocolVersion": "2024-11-05", "capabilities": {"tools": {}},
            "serverInfo": {"name": "jellyfin", "version": "1.0.0"}}}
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
