#!/usr/bin/env python3
"""Verifica/renombra indexer Fuentes / Indexers: Prowlarr -> Radarr/Sonarr sync + busqueda.
Corre en HP One. Claves *arr por ruta config.xml, nunca impresas.
Uso: python3 tools/puente-verificar.py [consulta]
"""
import json, sys, urllib.parse, urllib.request, xml.etree.ElementTree as ET, os
ARR = "/home/miguel/civerplay-arr/config"
NOMBRE = "Fuentes / Indexers"
Q = sys.argv[1] if len(sys.argv) > 1 else "Night"

def key(app):
    return ET.parse(os.path.join(ARR, app, "config.xml")).getroot().findtext("ApiKey")

def req(app, port, ver, path, method="GET", body=None):
    r = urllib.request.Request(f"http://127.0.0.1:{port}/api/{ver}{path}",
        method=method, data=json.dumps(body).encode() if body is not None else None,
        headers={"X-Api-Key": key(app), "Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=60) as resp:
        raw = resp.read().decode("utf-8", "replace")
        return resp.status, json.loads(raw) if raw.strip() else {}

out = {}
# 1) Renombrar en Prowlarr (reversible: PUT con mismo objeto)
_, idx = req("prowlarr", 9696, "v1", "/indexer")
nuestro = [i for i in idx if "18797" in json.dumps(i) or "Fuentes" in i.get("name", "")]
out["prowlarr_indexers"] = [i["name"] for i in idx]
if nuestro:
    i = nuestro[0]
    cambio = i["name"] != NOMBRE
    i["name"] = NOMBRE
    for f in i.get("fields", []):
        if f.get("name") in ("baseUrl", "baseURL", "url") and "18797" in str(f.get("value")):
            if f["value"] != "http://192.168.1.134:18797/":
                f["value"] = "http://192.168.1.134:18797/"; cambio = True
    out["base_url"] = [f.get("value") for f in i.get("fields", []) if "18797" in str(f.get("value"))]
    if cambio:
        st, _ = req("prowlarr", 9696, "v1", f"/indexer/{i['id']}?forceSave=true", "PUT", i)
        out["renombrado_http"] = st
    out["prowlarr_id"] = i["id"]
    out["prowlarr_nombre"] = NOMBRE
    # 2) Sync a aplicaciones (Radarr/Sonarr)
    try:
        st, _ = req("prowlarr", 9696, "v1", "/command", "POST",
                    {"name": "ApplicationIndexerSync"})
        out["sync_http"] = st
    except Exception as e:
        out["sync_error"] = f"{type(e).__name__}: {e}"[:160]
    # 3) Busqueda de prueba en Prowlarr solo este indexer
    q = urllib.parse.urlencode({"query": Q, "indexerIds": i["id"], "type": "search", "limit": 20})
    try:
        st, res = req("prowlarr", 9696, "v1", f"/search?{q}")
        out["busqueda_prowlarr"] = {"http": st, "q": Q, "resultados": len(res),
            "titulos": [r.get("title") for r in res[:5]]}
    except Exception as e:
        out["busqueda_prowlarr"] = {"error": f"{type(e).__name__}: {e}"[:200]}
# 4) Radarr/Sonarr: indexer presente tras sync
for app, port in (("radarr", 7878), ("sonarr", 8989)):
    _, idx = req(app, port, "v3", "/indexer")
    for i in idx:
        if "Fuentes" in i.get("name", "") and i["name"] != NOMBRE:
            i["name"] = NOMBRE
            try:
                st, _ = req(app, port, "v3", f"/indexer/{i['id']}?forceSave=true", "PUT", i)
                out[app + "_renombrado_http"] = st
            except Exception as e:
                out[app + "_renombrado_error"] = f"{type(e).__name__}: {e}"[:160]
    _, idx = req(app, port, "v3", "/indexer")
    out[app] = [i["name"] for i in idx]
print(json.dumps(out, ensure_ascii=False, indent=1))
