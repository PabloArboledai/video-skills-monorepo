#!/usr/bin/env python3
"""Monitor SOLO LECTURA de salud de plataformas e indexers (HP One).

Orden Ruben 2026-12-16: no romper su trabajo; los indexers que el ponga
manualmente se dejan intactos. Este monitor NO borra, NO desactiva, NO
configura, NO repara indexers y NO dispara busquedas ni descargas.
Solo reporta activo/inactivo por indexer y plataforma, para que el
sistema no contemple los inactivos. Salida JSON sin secretos.
"""
import json
import os
import re
import urllib.request

HOME = os.path.expanduser("~")
ARR = os.path.join(HOME, "civerplay-arr")


def key(app):
    txt = open(os.path.join(ARR, "config", app, "config.xml")).read()
    return re.search(r"<ApiKey>([^<]+)</ApiKey>", txt).group(1)


def get(url, k=None):
    req = urllib.request.Request(
        url, headers={"X-Api-Key": k} if k else {})
    with urllib.request.urlopen(req, timeout=30) as x:
        return x.status, json.load(x)


def salud_app(app, port, ver):
    k = key(app)
    base = f"http://127.0.0.1:{port}/api/{ver}"
    out = {"app": app}
    try:
        _, st = get(base + "/system/status", k)
        out["version"] = st.get("version")
        out["activo"] = True
    except Exception as e:
        out.update({"activo": False, "error": type(e).__name__})
        return out
    try:
        _, health = get(base + "/health", k)
        out["health"] = [{"source": h.get("source"), "type": h.get("type"),
                          "message": (h.get("message") or "")[:160]}
                         for h in health]
    except Exception as e:
        out["health_error"] = type(e).__name__
    if app in ("radarr", "sonarr", "prowlarr"):
        try:
            _, ix = get(base + "/indexer", k)
            caidos = " ".join(
                (h.get("message") or "") for h in out.get("health", []))
            out["indexers"] = [{
                "nombre": i.get("name"),
                "habilitado_por_usuario": bool(i.get("enable")),
                # activo = habilitado y sin aviso de salud que lo nombre
                "activo": bool(i.get("enable")) and
                          (i.get("name") or "") not in caidos,
                "protocolo": i.get("protocol"),
            } for i in ix]
        except Exception as e:
            out["indexers_error"] = type(e).__name__
    return out


def main():
    plataformas = [salud_app("radarr", 7878, "v3"),
                   salud_app("sonarr", 8989, "v3"),
                   salud_app("prowlarr", 9696, "v1")]
    for nombre, url in [("seerr", "http://127.0.0.1:5055/login"),
                        ("qbittorrent", "http://127.0.0.1:8080/"),
                        ("civerplay", "http://192.168.1.86:8096/"
                                      "System/Info/Public")]:
        try:
            req = urllib.request.Request(url)
            with urllib.request.urlopen(req, timeout=20) as x:
                plataformas.append({"app": nombre, "activo": x.status == 200,
                                    "http": x.status})
        except Exception as e:
            plataformas.append({"app": nombre, "activo": False,
                                "error": type(e).__name__})
    resumen = {
        "plataformas": plataformas,
        "indexers_activos": [i["nombre"] for p in plataformas
                             for i in p.get("indexers", []) if i["activo"]],
        "indexers_inactivos_no_contemplar": [
            i["nombre"] for p in plataformas
            for i in p.get("indexers", []) if not i["activo"]],
        "nota": "solo lectura: indexers manuales intactos, sin busquedas "
                "ni descargas disparadas por este monitor",
    }
    print(json.dumps(resumen, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
