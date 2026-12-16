#!/usr/bin/env python3
"""Verifica pipeline Seerr->Radarr/Sonarr->Prowlarr->qBittorrent en HP One.
Lee API keys de config.xml local, nunca las imprime. Salida JSON sin secretos."""
import json, re, sqlite3, urllib.request, os, sys
HOME=os.path.expanduser('~')
def key(app):
    t=open(f'{HOME}/civerplay-arr/config/{app}/config.xml').read()
    return re.search(r'<ApiKey>([^<]+)</ApiKey>',t).group(1)
def get(url, k=None):
    r=urllib.request.Request(url, headers={'X-Api-Key':k} if k else {})
    with urllib.request.urlopen(r, timeout=30) as x:
        return x.status, json.load(x)
out={}
# Seerr settings + requests DB
s=json.load(open(f'{HOME}/jellyseerr/config/settings.json'))
out['seerr']={'radarr':[{x.get('name'): {'hostname':x.get('hostname'),'port':x.get('port'),'isDefault':x.get('isDefault'),'preventSearch':x.get('preventSearch'),'activeDirectory':x.get('activeDirectory')}} for x in s.get('radarr',[])],
 'sonarr':[{x.get('name'): {'hostname':x.get('hostname'),'port':x.get('port'),'isDefault':x.get('isDefault'),'preventSearch':x.get('preventSearch'),'activeDirectory':x.get('activeDirectory'),'activeAnimeDirectory':x.get('activeAnimeDirectory')}} for x in s.get('sonarr',[])],
 'jellyfin':{k:s.get('jellyfin',{}).get(k) for k in ('hostname','port','serverId','name') if k!='serverId'}}
db=f'{HOME}/jellyseerr/config/db/db.sqlite3'
con=sqlite3.connect(f'file:{db}?mode=ro',uri=True); con.row_factory=sqlite3.Row
tabs=[r[0] for r in con.execute("select name from sqlite_master where type='table'")]
out['seerr_db_tables']=tabs
for t in ('media_request','media','user'):
    if t in tabs:
        cols=[r[1] for r in con.execute(f'pragma table_info({t})')]
        out[f'seerr_{t}_cols']=cols
        rows=con.execute(f'select * from {t} order by id desc limit 40').fetchall()
        keep=[]
        for r in rows:
            d=dict(r); keep.append({k:d.get(k) for k in cols if k in ('id','status','type','mediaId','requestedById','is4k','seasons','createdAt','tmdbId','tvdbId','mediaType','ratingKey','title','email','displayName','permissions','jellyfinUserId')})
        out[f'seerr_{t}']=keep
# Radarr / Sonarr / Prowlarr
for app,port,ver in [('radarr',7878,'v3'),('sonarr',8989,'v3'),('prowlarr',9696,'v1')]:
    k=key(app); base=f'http://127.0.0.1:{port}/api/{ver}'
    d={}
    try:
        _,st=get(base+'/system/status',k); d['version']=st.get('version')
    except Exception as e: d['status_error']=str(e)
    if app in ('radarr','sonarr'):
        _,items=get(base+('/movie' if app=='radarr' else '/series'),k)
        d['total']=len(items)
        d['buscados']=[{kk:i.get(kk) for kk in ('id','title','year','monitored','hasFile','path','rootFolderPath','qualityProfileId','tmdbId','tvdbId','status','sizeOnDisk','episodeFileCount','episodeCount') if kk in i} for i in items if 'club de la lucha' in (i.get('title') or '').lower() or 'fight club' in (i.get('title') or '').lower() or 'mentalist' in (i.get('title') or '').lower()]
        _,q=get(base+'/queue?pageSize=50',k); d['queue']=[{kk:i.get(kk) for kk in ('title','status','trackedDownloadState','trackedDownloadStatus','size','sizeleft','errorMessage','downloadClient')} for i in q.get('records',[])]
        _,dc=get(base+'/downloadclient',k); d['downloadclients']=[{kk:i.get(kk) for kk in ('name','enable','protocol','implementation')} for i in dc]
        _,rf=get(base+'/rootfolder',k); d['rootfolders']=[{kk:i.get(kk) for kk in ('path','accessible','freeSpace')} for i in rf]
        _,ix=get(base+'/indexer',k); d['indexers']=[{kk:i.get(kk) for kk in ('name','enable','protocol','implementation')} for i in ix]
        _,nt=get(base+'/notification',k); d['notifications']=[{kk:i.get(kk) for kk in ('name','implementation','onDownload','onUpgrade','onGrab','onHealthIssue')} for i in nt]
        _,h=get(base+'/health',k); d['health']=[{kk:i.get(kk) for kk in ('source','type','message')} for i in h]
    else:
        _,ix=get(base+'/indexer',k); d['indexers']=[{kk:i.get(kk) for kk in ('name','enable','protocol','implementation','privacy')} for i in ix]
        _,ap=get(base+'/applications',k); d['applications']=[{kk:i.get(kk) for kk in ('name','implementation','syncLevel','enableRss','enableAutomaticSearch','enableInteractiveSearch')} for i in ap]
        _,h=get(base+'/health',k); d['health']=[{kk:i.get(kk) for kk in ('source','type','message')} for i in h]
    out[app]=d
# qBittorrent version endpoint sin auth local puede fallar
try:
    r=urllib.request.Request('http://127.0.0.1:8080/api/v2/app/version')
    with urllib.request.urlopen(r,timeout=15) as x: out['qbittorrent']={'status':x.status,'version':x.read().decode()[:50]}
except Exception as e: out['qbittorrent']={'error':str(e)}
# CiverPlay public info
try:
    _,info=get('http://192.168.1.86:8096/System/Info/Public'); out['civerplay']={k:info.get(k) for k in ('ServerName','Version','ProductName')}
except Exception as e: out['civerplay']={'error':str(e)}
print(json.dumps(out,ensure_ascii=False,indent=1))
