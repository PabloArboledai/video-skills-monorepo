#!/usr/bin/env python3
import json,re,urllib.request,os,sqlite3
HOME=os.path.expanduser('~')
def key(app): return re.search(r'<ApiKey>([^<]+)</ApiKey>',open(f'{HOME}/civerplay-arr/config/{app}/config.xml').read()).group(1)
def get(url,k):
 r=urllib.request.Request(url,headers={'X-Api-Key':k})
 with urllib.request.urlopen(r,timeout=30) as x: return json.load(x)
for app,port,path in [('radarr',7878,'movie'),('sonarr',8989,'series')]:
 items=get(f'http://127.0.0.1:{port}/api/v3/{path}',key(app))
 print(app.upper(),len(items))
 for i in items: print(' ',i.get('id'),i.get('title'),i.get('year'),'hasFile',i.get('hasFile'),'eps',i.get('episodeFileCount'),'/',i.get('episodeCount'),'path',i.get('path'),'tmdb',i.get('tmdbId'),'tvdb',i.get('tvdbId'))
s=json.load(open(f'{HOME}/jellyseerr/config/settings.json'))
print('preventSearch',[x.get('preventSearch') for x in s.get('radarr',[])],[x.get('preventSearch') for x in s.get('sonarr',[])])
con=sqlite3.connect(f'file:{HOME}/jellyseerr/config/db/db.sqlite3?mode=ro',uri=True)
for r in con.execute("select mr.id,mr.status,m.mediaType,m.tmdbId,m.externalServiceId from media_request mr join media m on m.id=mr.mediaId order by mr.id desc limit 15"): print('REQ',r)
for r in con.execute("select id,email,permissions from user"): print('USER',r)
