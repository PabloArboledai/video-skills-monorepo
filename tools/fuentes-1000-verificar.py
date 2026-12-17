#!/usr/bin/env python3
"""Verifica candidatas de fuentes peliculas/series: dedupe por dominio raiz,
HTTP concurrente, conteo honesto unicas vs rutas. Solo fuentes legitimas."""
import csv, json, sys, concurrent.futures, urllib.request, urllib.error
from urllib.parse import urlparse
from collections import Counter

def raiz(url):
    h = urlparse(url).netloc.lower().removeprefix("www.")
    p = h.split(".")
    if len(p) >= 3 and p[-2] in ("gob","gov","ac","co","org","edu") and len(p[-1]) == 2:
        return ".".join(p[-3:])
    return ".".join(p[-2:]) if len(p) >= 2 else h

def check(row):
    url = row["url"].strip()
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 CiverPlayFuentes/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=12) as r:
            return {**row, "http": r.status, "activo": 200 <= r.status < 400}
    except urllib.error.HTTPError as e:
        return {**row, "http": e.code, "activo": e.code in (401,403,429)}
    except Exception as e:
        return {**row, "http": 0, "activo": False, "error": str(e)[:80]}

rows=[]
for path in sys.argv[1:]:
    with open(path, encoding="utf-8") as f:
        cat="series-tv" if "tv-publica" in path else "peliculas"
        for r in csv.DictReader(f, delimiter="\t"):
            if r.get("url","").startswith("http"):
                rows.append({"nombre":r.get("nombre") or r.get("emisora_publica",""),"pais":r.get("pais",""),"url":r["url"],"espanol":r.get("espanol") or r.get("audio_espanol",""),"categoria":r.get("categoria") or cat})
seen={}
for r in rows: seen.setdefault(raiz(r["url"]), r)
uniq=list(seen.values())
with concurrent.futures.ThreadPoolExecutor(40) as ex:
    out=list(ex.map(check, uniq))
out.sort(key=lambda x:(not x["activo"], x["url"]))
res={"rutas_candidatas":len(rows),"fuentes_unicas":len(uniq),
     "activas":sum(x["activo"] for x in out),
     "por_categoria":dict(Counter(x.get("categoria","?") for x in out if x["activo"])),
     "espanol_si":sum(1 for x in out if x["activo"] and x.get("espanol","").lower().startswith("s")),
     "fuentes":out}
json.dump(res, open("sources/fuentes-1000-verificadas.json","w"), ensure_ascii=False, indent=1)
print(json.dumps({k:v for k,v in res.items() if k!="fuentes"}, ensure_ascii=False))
