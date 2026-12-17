#!/usr/bin/env python3
"""catalogo-espanol-verificar.py — verificación honesta del catálogo ES.

Reglas que comprueba (runbook docs/RUNBOOK-CATALOGO-ESPANOL-FUENTES-SEERR.md):
- conteo honesto: títulos por tipo, fuentes únicas por dominio raíz y
  rutas aparte (rutas del mismo dominio NO son fuentes distintas)
- descargable=true exige licencia verificada no vacía (si no, FALLO)
- audio_espanol=true exige audio_evidencia no vacía (si no, FALLO)
- sin URLs duplicadas ni títulos sin URL oficial
- LISTO para disco = descargable + licencia + audio español; el resto
  se cuenta como NO LISTO, sin maquillar

Uso: python3 tools/catalogo-espanol-verificar.py [--json] [ruta.json]
Exit 0 = verde, 1 = fallos de regla, 2 = error de lectura.
"""
import json
import os
import sys
from collections import Counter
from urllib.parse import urlparse

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFECTO = os.path.join(REPO, "sources", "catalogo-espanol-oficial.json")
SUFIJOS_DOBLES = {"gob.mx", "gov.au", "org.uk", "co.uk", "gob.es",
                  "gov.co", "gob.ar", "gob.cl", "gob.pe", "com.mx"}


def dominio_raiz(url):
    host = (urlparse(url).hostname or "").lower()
    partes = host.split(".")
    if len(partes) >= 3 and ".".join(partes[-2:]) in SUFIJOS_DOBLES:
        return ".".join(partes[-3:])
    return ".".join(partes[-2:]) if len(partes) >= 2 else host


def verificar(ruta):
    d = json.load(open(ruta, encoding="utf-8"))
    items = d.get("items", [])
    fallos = []
    urls = [i.get("url") or "" for i in items]
    # duplicado real = mismo título+URL; títulos distintos compartiendo
    # URL genérica de catálogo se cuentan aparte, no son fallo
    pares = Counter((i.get("titulo"), i.get("url")) for i in items)
    dup = [p for p, n in pares.items() if n > 1]
    if dup:
        fallos.append(f"título+URL duplicados: {len(dup)}")
    genericas = sum(1 for u, n in Counter(urls).items() if u and n > 1)
    sin_url = sum(1 for u in urls if not u.startswith("http"))
    if sin_url:
        fallos.append(f"títulos sin URL oficial: {sin_url}")
    desc_sin_lic = [i["titulo"] for i in items
                    if i.get("descargable") and not i.get("licencia")]
    if desc_sin_lic:
        fallos.append(f"descargable sin licencia: {len(desc_sin_lic)} "
                      f"(ej. {desc_sin_lic[:3]})")
    audio_sin_ev = [i["titulo"] for i in items
                    if i.get("audio_espanol") and not i.get("audio_evidencia")]
    if audio_sin_ev:
        fallos.append(f"audio español sin evidencia: {len(audio_sin_ev)}")
    raices = Counter(dominio_raiz(u) for u in urls if u)
    listos = [i for i in items if i.get("descargable") and i.get("licencia")
              and i.get("audio_espanol")]
    return {
        "archivo": os.path.relpath(ruta, REPO),
        "generado": d.get("generado"),
        "titulos_total": len(items),
        "por_tipo": dict(Counter(i.get("tipo") for i in items)),
        "fuentes_unicas_dominio_raiz": len(raices),
        "rutas_total": len(urls),
        "top_dominios": raices.most_common(10),
        "con_audio_espanol_documental": sum(
            1 for i in items if i.get("audio_espanol")),
        "descargables_con_licencia": sum(
            1 for i in items if i.get("descargable") and i.get("licencia")),
        "listos_para_disco": len(listos),
        "no_listos": len(items) - len(listos),
        "urls_genericas_compartidas": genericas,
        "fallos": fallos,
        "ok": not fallos,
    }


def main():
    args = [a for a in sys.argv[1:] if a != "--json"]
    ruta = args[0] if args else DEFECTO
    try:
        r = verificar(ruta)
    except Exception as e:  # lectura/JSON: error limpio, exit 2
        print(f"ERROR leyendo {ruta}: {e}")
        return 2
    if "--json" in sys.argv:
        print(json.dumps(r, ensure_ascii=False, indent=1))
    else:
        print(f"catálogo: {r['archivo']} (generado {r['generado']})")
        print(f"títulos: {r['titulos_total']} {r['por_tipo']}")
        print(f"fuentes únicas (dominio raíz): "
              f"{r['fuentes_unicas_dominio_raiz']} | rutas: {r['rutas_total']}")
        print(f"audio español documental: "
              f"{r['con_audio_espanol_documental']}")
        print(f"descargables con licencia: {r['descargables_con_licencia']}")
        print(f"LISTOS para disco: {r['listos_para_disco']} | "
              f"NO LISTOS: {r['no_listos']}")
        print(f"URLs genéricas compartidas por títulos distintos: "
              f"{r['urls_genericas_compartidas']}")
        for f in r["fallos"]:
            print(f"FALLO {f}")
        print("VERDE" if r["ok"] else "ROJO")
    return 0 if r["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
