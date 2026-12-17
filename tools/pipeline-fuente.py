#!/usr/bin/env python3
"""Pipeline de fuentes: inspecciona Prowlarr/Seerr en HP One sin imprimir claves."""
import json,re,urllib.request,os
HOME=os.path.expanduser('~')
def key(app):
    return re.search(r'<ApiKey>([^<]+)</ApiKey>',open(f'{HOME}/civerplay-arr/config/{app}/config.xml').read()).group(1)
def get(url,k):
    r=urllib.request.Request(url,headers={'X-Api-Key':k})
    with urllib.request.urlopen(r,timeout=60) as x: return json.load(x)
k=key('prowlarr')
schema=get('http://127.0.0.1:9696/api/v1/indexer/schema',k)
names=sorted({s.get('name','') for s in schema})
print('INDEXER_DEFS',len(names))
print([n for n in names if any(t in n.lower() for t in ('archive','public','gutenberg','legal'))])
ix=get('http://127.0.0.1:9696/api/v1/indexer',k)
print('INDEXERS_ACTUALES',[(i.get('name'),i.get('enable')) for i in ix])
s=json.load(open(f'{HOME}/jellyseerr/config/settings.json'))
print('SEERR preventSearch radarr',[x.get('preventSearch') for x in s.get('radarr',[])],'sonarr',[x.get('preventSearch') for x in s.get('sonarr',[])])
print('SEERR main keys',{kk:s.get('main',{}).get(kk) for kk in s.get('main',{}) if 'approv' in kk.lower() or 'request' in kk.lower()})
