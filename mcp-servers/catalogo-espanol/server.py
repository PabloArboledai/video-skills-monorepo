#!/usr/bin/env python3
"""MCP server: catalogo-espanol (stdlib, solo lectura, sin red).

Consulta sources/catalogo-espanol-oficial.json con las reglas del
runbook: conteo honesto por dominio raíz, audio español obligatorio
para LISTO, descargable solo con licencia verificada.
Tools: resumen, buscar, verificar.
"""
import json
import os
import sys
import unicodedata
from collections import Counter
from urllib.parse import urlparse

REPO = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
CAT = os.path.join(REPO, "sources", "catalogo-espanol-oficial.json")
SUFIJOS_DOBLES = {"gob.mx", "gov.au", "org.uk", "co.uk", "gob.es",
                  "gov.co", "gob.ar", "gob.cl", "gob.pe", "com.mx"}


def items():
    return json.load(open(CAT, encoding="utf-8")).get("items", [])


def raiz(url):
    host = (urlparse(url or "").hostname or "").lower()
    p = host.split(".")
    if len(p) >= 3 and ".".join(p[-2:]) in SUFIJOS_DOBLES:
        return ".".join(p[-3:])
    return ".".join(p[-2:]) if len(p) >= 2 else host


def sin_acentos(s):
    return "".join(c for c in unicodedata.normalize("NFD", s or "")
                   if unicodedata.category(c) != "Mn").lower()


def listo(i):
    return bool(i.get("descargable") and i.get("licencia")
                and i.get("audio_espanol"))


TOOLS = [
    {"name": "resumen",
     "description": "Conteo honesto: títulos por tipo, fuentes únicas "
                    "por dominio raíz, rutas, listos/no listos",
     "inputSchema": {"type": "object", "properties": {}}},
    {"name": "buscar",
     "description": "Buscar títulos en español (sin acentos); marca "
                    "audio, descargable y listo",
     "inputSchema": {"type": "object",
                     "properties": {"q": {"type": "string"}},
                     "required": ["q"]}},
    {"name": "verificar",
     "description": "Reglas duras: descargable sin licencia o audio "
                    "sin evidencia = fallo",
     "inputSchema": {"type": "object", "properties": {}}},
]


def call(name, args):
    it = items()
    if name == "resumen":
        raices = Counter(raiz(i.get("url")) for i in it)
        return {"titulos_total": len(it),
                "por_tipo": dict(Counter(i.get("tipo") for i in it)),
                "fuentes_unicas_dominio_raiz": len(raices),
                "rutas_total": len(it),
                "listos_para_disco": sum(1 for i in it if listo(i)),
                "no_listos": sum(1 for i in it if not listo(i))}
    if name == "buscar":
        q = sin_acentos(args.get("q", ""))
        return [{"titulo": i["titulo"], "tipo": i.get("tipo"),
                 "fuente": i.get("fuente"), "url": i.get("url"),
                 "audio_espanol": bool(i.get("audio_espanol")),
                 "descargable": bool(i.get("descargable")),
                 "listo": listo(i)}
                for i in it if q in sin_acentos(i["titulo"])][:30]
    if name == "verificar":
        fallos = []
        dsl = [i["titulo"] for i in it
               if i.get("descargable") and not i.get("licencia")]
        if dsl:
            fallos.append(f"descargable sin licencia: {len(dsl)}")
        ase = [i["titulo"] for i in it
               if i.get("audio_espanol") and not i.get("audio_evidencia")]
        if ase:
            fallos.append(f"audio español sin evidencia: {len(ase)}")
        return {"ok": not fallos, "fallos": fallos,
                "titulos_total": len(it)}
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
            result = {"content": [{"type": "text", "text": json.dumps(
                out, ensure_ascii=False)}]}
        elif method == "initialize":
            result = {"protocolVersion": "2024-11-05", "capabilities": {},
                      "serverInfo": {"name": "catalogo-espanol",
                                     "version": "1.0"}}
        else:
            result = {}
        if rid is not None:
            print(json.dumps({"jsonrpc": "2.0", "id": rid,
                              "result": result}), flush=True)


if __name__ == "__main__":
    main()
