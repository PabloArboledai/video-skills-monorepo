#!/usr/bin/env python3
"""Descubrir filtrado: solo titulos disponibles en Fuentes/Indexers, espanol primero.
Uso: python3 tools/descubrir-espanol.py [--cosechar]  (cosecha Archive.org CC/PD spa via red)
"""
import json, os, sys, urllib.parse, urllib.request
RAIZ=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SALIDA=os.path.join(RAIZ,"sources","descubrir-espanol.json")
def cosechar(rows=80):
    q='mediatype:movies AND language:spa AND licenseurl:*creativecommons* AND (collection:feature_films OR collection:prelinger OR collection:classic_tv OR subject:(pelicula OR cine OR film))'
    p=urllib.parse.urlencode({"q":q,"rows":rows,"page":1,"output":"json","sort[]":"downloads desc"})
    for f in ["identifier","title","year","language","licenseurl","downloads","collection"]:
        p+=f"&fl[]={f}"
    with urllib.request.urlopen("https://archive.org/advancedsearch.php?"+p,timeout=40) as r:
        docs=json.load(r)["response"]["docs"]
    items=[]
    for d in docs:
        items.append({"id":d["identifier"],"titulo":d.get("title",""),"ano":d.get("year"),
          "idioma":"es","audio_espanol":True,"audio_verificado":"metadata language=spa (no pista)",
          "derechos_verificados":False,"audio_pista_verificada":False,
          "licencia":d.get("licenseurl",""),"fuente":"Internet Archive",
          "url":f"https://archive.org/details/{d['identifier']}","disponible":True,
          "seerr":f"https://jellyseerr-hp.inea.mx/search?query={urllib.parse.quote(d.get('title',''))}"})
    json.dump({"items":items,"total":len(items)},open(SALIDA,"w"),ensure_ascii=False,indent=1)
    return items
if __name__=="__main__":
    items=cosechar() if "--cosechar" in sys.argv else json.load(open(SALIDA))["items"]
    print(len(items)); [print(i["titulo"],i["ano"],i["url"]) for i in items[:50]]
