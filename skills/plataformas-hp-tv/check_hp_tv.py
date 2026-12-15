#!/usr/bin/env python3
"""Sonda solo-lectura HP One TV (Threadfin/ErsatzTV/Tvheadend + paradas).
Sin secretos en salida. Login publico basic-auth solo con --login:
maximo 1 intento por plataforma, credencial leida de su ruta local 600,
nunca impresa. Uso: check_hp_tv.py [--login] [--json] [--via-mesh]
--via-mesh: sonda DESDE HP One via mesh.py (ruta canonica; desde la VM
LAN/TS/publico dan 000 por sandbox/egress, eso NO prueba caida). Con
--login la credencial se lee en HP One (~/.config/plataformas-hp/
credenciales.txt, 600) y nunca viaja ni se imprime."""
import argparse, base64, json, os, ssl, sys, time, urllib.request, urllib.error
from datetime import datetime
try:
    from zoneinfo import ZoneInfo; TZ=ZoneInfo("America/Ciudad_Juarez")
except Exception: TZ=None

PLATFORMS=[
 dict(name="Threadfin", port=34400, public="https://threadfin-hp.inea.mx/", stopped=False),
 dict(name="ErsatzTV", port=8409, public="https://ersatztv-hp.inea.mx/", stopped=False),
 dict(name="Tvheadend", port=9981, public="https://tvheadend-hp.inea.mx/", stopped=False),
 dict(name="Dispatcharr (parada)", port=9191, public=None, stopped=True),
 dict(name="Jellyfin viejo HP (parado, NO produccion)", port=8096, public=None, stopped=True),
 dict(name="Sonarr/Radarr viejos HP (parados; puertos 8989/7878 hoy del stack civerplay-* vivo, no sondear login)", port=None, public=None, stopped=True),
]
CRED=os.path.expanduser("~/.config/plataformas-hp/credenciales.txt")

def probe(url, auth=None, timeout=8):
    t=time.time(); req=urllib.request.Request(url, method="GET", headers={"User-Agent":"check-hp-tv/1.0"})
    if auth: req.add_header("Authorization","Basic "+base64.b64encode(auth).decode())
    ctx=ssl._create_unverified_context()
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as r:
            r.read(2048); return dict(url=url, http=r.status, secs=round(time.time()-t,2))
    except urllib.error.HTTPError as e:
        return dict(url=url, http=e.code, secs=round(time.time()-t,2))
    except Exception as e:
        return dict(url=url, http=0, secs=round(time.time()-t,2), error=type(e).__name__+": "+str(e)[:120])

def load_cred():
    d={}
    with open(CRED) as f:
        for line in f:
            if "=" in line:
                k,v=line.strip().split("=",1); d[k.strip()]=v.strip()
    return (d.get("usuario","Admin")+":"+d["contrasena"]).encode()

REMOTE=r'''
import base64,json,os,ssl,subprocess,time,urllib.request,urllib.error
from datetime import datetime
PL=[("Threadfin",34400,"threadfin-hp.inea.mx",18091,"civerplay-tv-threadfin","http://192.168.1.134:34400/web/"),
("ErsatzTV",8409,"ersatztv-hp.inea.mx",18092,"civerplay-tv-ersatztv","http://192.168.1.134:8409/iptv/channels.m3u"),
("Tvheadend",9981,"tvheadend-hp.inea.mx",18093,"civerplay-tv-tvheadend","http://192.168.1.134:9981/api/serverinfo")]
STOP=[("Dispatcharr (parada, no levantar)",9191,"civerplay-tv-dispatcharr"),
("Jellyfin viejo HP (parado, NO produccion)",8096,"jellyfin"),
("Sonarr viejo HP (parado)",None,"sonarr"),("Radarr viejo HP (parado)",None,"radarr")]
def probe(url,auth=None,timeout=8):
 t=time.time(); req=urllib.request.Request(url,headers={"User-Agent":"check-hp-tv/1.0"})
 if auth: req.add_header("Authorization","Basic "+auth)
 try:
  with urllib.request.urlopen(req,timeout=timeout,context=ssl._create_unverified_context()) as r:
   r.read(2048); return {"url":url,"http":r.status,"secs":round(time.time()-t,2)}
 except urllib.error.HTTPError as e: return {"url":url,"http":e.code,"secs":round(time.time()-t,2)}
 except Exception as e: return {"url":url,"http":0,"secs":round(time.time()-t,2),"error":type(e).__name__}
def docker(names):
 try:
  o=subprocess.run(["docker","inspect","-f","{{.Name}} {{.State.Status}} health={{if .State.Health}}{{.State.Health.Status}}{{else}}sin-healthcheck{{end}} restarts={{.RestartCount}}"]+names,capture_output=True,text=True,timeout=20)
  return o.stdout.strip().splitlines()
 except Exception as e: return ["docker_error:"+type(e).__name__]
login=__LOGIN__
auth=None
if login:
 d={}
 for line in open(os.path.expanduser("~/.config/plataformas-hp/credenciales.txt")):
  if "=" in line:
   k,v=line.strip().split("=",1); d[k.strip()]=v.strip()
 auth=base64.b64encode((d.get("usuario","Admin")+":"+d["contrasena"]).encode()).decode()
out={"checked_at":datetime.now().strftime("%Y-%m-%d %H:%M:%S MST (reloj HP One)"),"via":"mesh ssh hp-one","login_attempted":login,"platforms":[]}
for name,port,host,proxy,cont,api in PL:
 r={"name":name,"stopped":False,"probes":{
  "lan_sin_auth":probe(f"http://192.168.1.134:{port}/",timeout=5),
  "tailscale_sin_auth":probe(f"http://100.104.166.73:{port}/",timeout=5),
  "authproxy_loopback_sin_auth":probe(f"http://127.0.0.1:{proxy}/",timeout=5),
  "api_health_lan":probe(api,timeout=6),
  "publico_sin_auth":probe(f"https://{host}/"),
  "publico_sin_auth_2a":probe(f"https://{host}/")}}
 if login: r["probes"]["publico_login_admin_1_intento"]=probe(f"https://{host}/",auth=auth,timeout=10)
 out["platforms"].append(r)
for name,port,cont in STOP:
 r={"name":name,"stopped":True,"probes":{}}
 if port: r["probes"]["lan"]=probe(f"http://192.168.1.134:{port}/",timeout=4)
 out["platforms"].append(r)
out["docker"]=docker([p[4] for p in PL]+[s[2] for s in STOP])
print(json.dumps(out,indent=2,ensure_ascii=False))
'''

def via_mesh(login):
    import subprocess
    mesh=os.path.expanduser("~/workspace/kaggle-models-monorepo/ops/mesh/mesh.py")
    remote="python3 - <<'PYEOF'\n"+REMOTE.replace("__LOGIN__","True" if login else "False")+"\nPYEOF"
    r=subprocess.run([sys.executable,mesh,"ssh","hp-one",remote],capture_output=True,text=True,timeout=180)
    sys.stdout.write(r.stdout); sys.stderr.write(r.stderr)
    return r.returncode

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--login",action="store_true",help="1 intento basic-auth publico por plataforma viva")
    ap.add_argument("--json",action="store_true"); ap.add_argument("--via-mesh",action="store_true",help="sondar desde HP One via mesh.py")
    a=ap.parse_args()
    if a.via_mesh: sys.exit(via_mesh(a.login))
    auth=load_cred() if a.login else None
    out=dict(checked_at=datetime.now(TZ).strftime("%Y-%m-%d %H:%M:%S MST") if TZ else datetime.now().isoformat(),
             login_attempted=bool(a.login), platforms=[])
    for p in PLATFORMS:
        r=dict(name=p["name"], stopped=p["stopped"], probes={})
        if p["public"]: r["probes"]["publico_sin_auth"]=probe(p["public"])
        if p["port"]:
            r["probes"]["lan"]=probe(f"http://192.168.1.134:{p['port']}/",timeout=5)
            r["probes"]["tailscale"]=probe(f"http://100.104.166.73:{p['port']}/",timeout=5)
        if a.login and p["public"] and not p["stopped"]:
            r["probes"]["publico_login_admin_1_intento"]=probe(p["public"],auth=auth)
        out["platforms"].append(r)
    print(json.dumps(out,indent=2,ensure_ascii=False))
if __name__=="__main__": main()
