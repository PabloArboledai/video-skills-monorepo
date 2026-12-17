#!/usr/bin/env python3
import json,urllib.request
d=json.load(open('sources/fuentes-1000-verificadas.json'))
urls=[f['url'] for f in d['fuentes'] if f['activo']]
print('activas',len(urls),flush=True)
for i in range(0,len(urls),50):
 lote=urls[i:i+50]
 req=urllib.request.Request('http://127.0.0.1:18798/api/fuentes',data=json.dumps({'urls':lote}).encode(),headers={'Content-Type':'application/json'})
 try:
  with urllib.request.urlopen(req,timeout=600) as r: print(i,r.status,r.read()[:200],flush=True)
 except Exception as e: print(i,'ERROR',e,flush=True)
print('FIN',flush=True)
