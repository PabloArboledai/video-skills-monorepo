#!/usr/bin/env python3
"""MCP server: jellyfin-catalogo (stdlib). Consulta la base de
personalización (261 entradas): buscar, ver, css, manifest, resumen.
Sin red, solo lee jellyfin-personalizacion/catalogo.json."""
import json, os, sys
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CAT = os.path.join(REPO, "jellyfin-personalizacion", "catalogo.json")
def entradas():
    return json.load(open(CAT, encoding="utf-8"))["entradas"]
TOOLS = [
 {"name": "resumen", "description": "Conteos del catálogo por tipo/manifest/css",
  "inputSchema": {"type": "object", "properties": {}}},
 {"name": "buscar", "description": "Buscar entradas por texto",
  "inputSchema": {"type": "object", "properties": {"q": {"type": "string"}}, "required": ["q"]}},
 {"name": "ver", "description": "Ver entrada por id",
  "inputSchema": {"type": "object", "properties": {"id": {"type": "string"}}, "required": ["id"]}},
]
def call(name, args):
    e = entradas()
    if name == "resumen":
        from collections import Counter
        return {"total": len(e), "por_tipo": dict(Counter(x["tipo"] for x in e)),
                "con_manifest": sum(1 for x in e if x.get("manifest_url")),
                "con_css": sum(1 for x in e if x.get("css_import"))}
    if name == "buscar":
        q = args["q"].lower()
        return [{"id": x["id"], "nombre": x["nombre"], "tipo": x["tipo"]}
                for x in e if q in (x["nombre"] + x["id"] + (x.get("descripcion") or "")).lower()][:30]
    if name == "ver":
        return next((x for x in e if x["id"] == args["id"]), {"error": "no existe"})
    return {"error": "tool desconocida"}
def main():
    for line in sys.stdin:
        if not line.strip():
            continue
        req = json.loads(line)
        method, rid = req.get("method"), req.get("id")
        if method == "tools/list":
            result = {"tools": TOOLS}
        elif method == "tools/call":
            p = req.get("params", {})
            out = call(p.get("name"), p.get("arguments", {}))
            result = {"content": [{"type": "text", "text": json.dumps(out, ensure_ascii=False)}]}
        elif method == "initialize":
            result = {"protocolVersion": "2024-11-05", "capabilities": {},
                      "serverInfo": {"name": "jellyfin-catalogo", "version": "1.0"}}
        else:
            result = {}
        if rid is not None:
            print(json.dumps({"jsonrpc": "2.0", "id": rid, "result": result}), flush=True)
if __name__ == "__main__":
    main()
