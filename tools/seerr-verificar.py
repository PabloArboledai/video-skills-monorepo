#!/usr/bin/env python3
"""seerr-verificar.py — verifica Seerr migrado: login Admin, pedidos 5+5
migrados y búsqueda de los 10 títulos. Corre en HP One, clave solo ruta."""
import json, os, sys, urllib.request, urllib.parse, http.cookiejar
BASE="http://127.0.0.1:5055"
PEL=["Night of the Living Dead","Charade","His Girl Friday","The General","Nosferatu"]
SER=["The Adventures of Ozzie and Harriet","Bonanza","The Beverly Hillbillies","Dragnet","One Step Beyond"]
ruta=os.path.expanduser("~/.config/plataformas-hp/credenciales.txt")
clave=[l.strip().split("=",1)[1] for l in open(ruta) if l.startswith("contrasena=")][0]
jar=http.cookiejar.CookieJar(); op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
def api(r,datos=None):
    req=urllib.request.Request(BASE+"/api/v1"+r,data=json.dumps(datos).encode() if datos else None,headers={"Content-Type":"application/json"},method="POST" if datos else "GET")
    with op.open(req,timeout=90) as x: return x.status,json.loads(x.read() or b"{}")
print("status",api("/status")[1].get("version"))
print("login Admin",api("/auth/local",{"email":"capturas","password":clave})[0])
_,reqs=api("/request?take=50&skip=0")
lista=reqs.get("results",[])
print("pedidos totales",len(lista))
ok=0
for tipo,titulos in [("movie",PEL),("tv",SER)]:
    for t in titulos:
        _,b=api("/search?query="+urllib.parse.quote(t)+"&page=1")
        hits=[h for h in b.get("results",[]) if h.get("mediaType")==tipo]
        estado=hits[0].get("mediaInfo",{}).get("status") if hits else None
        print("|",tipo,"|",t,"| busqueda",bool(hits),"| mediaStatus",estado,"|")
        ok+=bool(hits)
print(f"OK busqueda {ok}/10 pedidos {len(lista)}")
