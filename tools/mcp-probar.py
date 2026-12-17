#!/usr/bin/env python3
"""mcp-probar.py — prueba E2E de los MCP del monorepo.

Por servidor: initialize, tools/list y tools/call seguros (solo lectura,
sin red salvo jellyfin/server_status que debe responder error limpio si
no hay servidor). Exit 0 = todos verdes. Uso en CI local y GitHub.
"""
import json
import os
import subprocess
import sys
import time

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# tools/call seguros por servidor: (tool, argumentos, texto esperado)
CALLS = {
    "jellyfin-catalogo": [
        ("resumen", {}, "total"),
        ("buscar", {"q": "netflix"}, "id"),
    ],
    "jellyfin-docs": [
        ("buscar-doc", {"q": "backup"}, ""),
        ("listar-endpoints", {}, ""),
    ],
    "jellyfin": [
        # sin servidor vivo debe devolver error limpio, no colgar ni crashear
        ("server_status", {}, ""),
    ],
    "video-analysis": [
        ("list_video_files", {}, ""),
    ],
    "catalogo-espanol": [
        ("resumen", {}, "titulos_total"),
        ("verificar", {}, "ok"),
    ],
}


def rpc(proc, rid, method, params=None):
    req = {"jsonrpc": "2.0", "id": rid, "method": method}
    if params is not None:
        req["params"] = params
    proc.stdin.write(json.dumps(req) + "\n")
    proc.stdin.flush()
    linea = proc.stdout.readline()
    if not linea:
        raise RuntimeError(f"sin respuesta a {method}")
    return json.loads(linea)


def probar(nombre):
    ruta = os.path.join(REPO, "mcp-servers", nombre, "server.py")
    t0 = time.time()
    proc = subprocess.Popen(
        [sys.executable, ruta], stdin=subprocess.PIPE,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        init = rpc(proc, 1, "initialize", {})
        assert init["result"]["serverInfo"]["name"], "initialize sin serverInfo"
        lista = rpc(proc, 2, "tools/list")
        tools = [t["name"] for t in lista["result"]["tools"]]
        assert tools, "tools/list vacío"
        hechos = []
        for i, (tool, args, esperado) in enumerate(CALLS.get(nombre, [])):
            assert tool in tools, f"{tool} no está en tools/list {tools}"
            res = rpc(proc, 10 + i, "tools/call",
                      {"name": tool, "arguments": args})
            texto = json.dumps(res.get("result", {}), ensure_ascii=False)
            assert len(texto) > 10, f"{tool} respuesta vacía"
            if esperado:
                assert esperado in texto, f"{tool} sin '{esperado}': {texto[:200]}"
            hechos.append(tool)
        ms = int((time.time() - t0) * 1000)
        print(f"OK   {nombre}: {len(tools)} tools, call {hechos}, {ms} ms")
        return True
    except Exception as e:
        print(f"FAIL {nombre}: {type(e).__name__}: {e}")
        return False
    finally:
        proc.kill()


def main():
    servidores = sorted(os.listdir(os.path.join(REPO, "mcp-servers")))
    servidores = [s for s in servidores
                  if os.path.exists(os.path.join(REPO, "mcp-servers", s, "server.py"))]
    resultados = [probar(s) for s in servidores]
    print(f"MCP probados: {sum(resultados)}/{len(servidores)} verdes")
    sys.exit(0 if all(resultados) else 1)


if __name__ == "__main__":
    main()
