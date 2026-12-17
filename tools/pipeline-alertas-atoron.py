#!/usr/bin/env python3
"""pipeline-alertas-atoron.py — alertas de atorón sobre /api/pipeline.

Archivo NUEVO (2026-12-17, cierre monitor): el monitor
tools/pipeline-monitor.py muestra estado/tiempos pero no alerta cuando
un título se queda en un paso. Este checker solo-lectura consume su API
(URL o JSON guardado), agrupa por paso para no inundar (hoy 31 títulos
en Radarr/Sonarr sin cola) y sale 2 si hay 🔴, 1 si solo 🟡, 0 si 🟢.
No se despliega solo: integrarlo al servicio/cron lo decide el dueño
del frente tras commit (en HP One se corre desde clon GitHub).

Uso:
  pipeline-alertas-atoron.py [--url http://127.0.0.1:18794/api/pipeline]
  pipeline-alertas-atoron.py --archivo ultimo.json
  pipeline-alertas-atoron.py --selftest
Umbrales (edad en el paso actual, sin cola): solicitado >30 min 🟡;
en_arr >6 h 🟡 / >24 h 🔴; descargando >6 h 🟡; importado >2 h 🟡;
puente >6 h 🟡. Fuente con http != 200 🔴. Sondeo generado hace
>5 min 🔴 (monitor caído o atorado). Marcas "1a vez observado" se
etiquetan: su edad es cota superior, no duración real del paso.
"""
import argparse, json, sys, urllib.request
from datetime import datetime, timezone

UMBRAL = {  # paso: (amarillo_s, rojo_s o None)
    "solicitado": (1800, None), "en_arr": (6 * 3600, 24 * 3600),
    "descargando": (6 * 3600, None), "descargado": (2 * 3600, None),
    "importado": (2 * 3600, None), "puente": (6 * 3600, None)}


def ts(v):
    if isinstance(v, (int, float)):
        return v
    try:
        return datetime.fromisoformat(str(v).replace("Z", "+00:00")).timestamp()
    except Exception:
        return None


def evaluar(d, ahora=None):
    ahora = ahora or datetime.now(timezone.utc).timestamp()
    alertas = []
    gen = ts(d.get("generado"))
    if gen and ahora - gen > 300:
        alertas.append(("🔴", "monitor", f"sondeo de hace {round((ahora-gen)/60)} min"))
    for nombre, f in (d.get("fuentes") or {}).items():
        if isinstance(f, dict) and f.get("http") not in (None, 200):
            alertas.append(("🔴", nombre, f"http={f.get('http')} {f.get('error','')}"))
    grupos = {}
    for t in d.get("titulos") or []:
        paso = t.get("paso_actual")
        if paso not in UMBRAL or t.get("en_cola"):
            continue
        ini = ts((t.get("marcas") or {}).get(paso))
        if not ini:
            continue
        edad = ahora - ini
        ama, rojo = UMBRAL[paso]
        if edad <= ama:
            continue
        nivel = "🔴" if rojo and edad > rojo else "🟡"
        obs = "1a vez observado" in ((t.get("fuente_marca") or {}).get(paso) or "")
        grupos.setdefault((nivel, paso), []).append(
            (edad, t.get("titulo", t.get("clave", "?")), obs))
    for (nivel, paso), items in sorted(grupos.items()):
        items.sort(reverse=True)
        ej = ", ".join(f"{n} ({round(e/3600,1)} h{'*' if o else ''})"
                       for e, n, o in items[:5])
        alertas.append((nivel, paso,
                        f"{len(items)} título(s) sin avanzar: {ej}"
                        + (" …" if len(items) > 5 else "")
                        + (" (*edad desde 1ª observación)" if any(o for _, _, o in items) else "")))
    return alertas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://127.0.0.1:18794/api/pipeline")
    ap.add_argument("--archivo")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        base = 1_800_000_000
        d = {"generado": datetime.fromtimestamp(base, timezone.utc).isoformat(),
             "fuentes": {"seerr": {"http": 500}},
             "titulos": [
                 {"titulo": "Vieja", "paso_actual": "en_arr", "en_cola": False,
                  "marcas": {"en_arr": base - 30 * 3600}, "fuente_marca": {}},
                 {"titulo": "Nueva", "paso_actual": "en_arr", "en_cola": False,
                  "marcas": {"en_arr": base - 60}, "fuente_marca": {}},
                 {"titulo": "EnCola", "paso_actual": "descargando", "en_cola": True,
                  "marcas": {"descargando": base - 99 * 3600}, "fuente_marca": {}}]}
        r = evaluar(d, ahora=base)
        assert len(r) == 2 and all(x[0] == "🔴" for x in r), r
        print("selftest OK: atorón agrupado + fuente caída, cola no alerta")
        return 0
    if a.archivo:
        d = json.load(open(a.archivo))
    else:
        with urllib.request.urlopen(a.url, timeout=15) as resp:
            d = json.load(resp)
    alertas = evaluar(d)
    if not alertas:
        print("🟢 sin atorón según umbrales")
        return 0
    for nivel, donde, msg in alertas:
        print(f"{nivel} {donde}: {msg}")
    return 2 if any(n == "🔴" for n, _, _ in alertas) else 1


if __name__ == "__main__":
    sys.exit(main())
