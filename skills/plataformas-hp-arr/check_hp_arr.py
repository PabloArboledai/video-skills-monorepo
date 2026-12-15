#!/usr/bin/env python3
"""Verificacion solo-lectura HP One *arr + qBittorrent (agente 1/6).
Nunca imprime valores de credenciales ni cookies: solo codigos HTTP,
tiempos, presencia de cookie y booleanos de login.
Uso: check_hp_arr.py [--login] [--json salida.json] [--md salida.md]
--login hace MAXIMO 1 intento por plataforma viva (Admin, ruta de
credencial ~/.config/plataformas-hp/credenciales.txt, 600).
Sin --login no toca credenciales.
"""
import argparse, concurrent.futures, datetime, json, os, socket
import subprocess, sys, urllib.parse

TZ = datetime.timezone(datetime.timedelta(hours=-7), "MST")
LAN, TS = "192.168.1.134", "100.104.166.73"
LIVE = [
    # nombre, puerto, subdominio, api_health_path
    ("Prowlarr", 9696, "prowlarr-hp.inea.mx", "/api/v1/system/status"),
    ("Sonarr", 8989, "sonarr-hp.inea.mx", "/api/v3/system/status"),
    ("Radarr", 7878, "radarr-hp.inea.mx", "/api/v3/system/status"),
    ("qBittorrent", 8080, "qbittorrent-hp.inea.mx", "/api/v2/app/version"),
]
STOPPED = [("Lidarr", 8686), ("Bazarr", 6767)]
ABSENT = [("Readarr",8787),("Whisparr",6969),("Deluge",8112),
    ("Transmission",9091),("SABnzbd",8085),("NZBGet",6789),
    ("Jellyseerr",5055),("Jackett",9117),("FlareSolverr",8191),
    ("Tautulli",8181),("Tdarr",8265),("FileFlows",19200),("Ombi",3579)]

def now():
    return datetime.datetime.now(TZ).strftime("%Y-%m-%d %H:%M:%S MST")

def curl(url, timeout=8, proxy=None, data=None, headers=()):
    cmd = ["curl","-s","-o","-","-D","-","--max-time",str(timeout),
           "--noproxy","*","-w","\n__CODE__%{http_code} %{time_total}"]
    if proxy: cmd = ["curl","-s","-o","-","-D","-","--max-time",str(timeout),
                     "-x",proxy,"-w","\n__CODE__%{http_code} %{time_total}"]
    for h in headers: cmd += ["-H",h]
    if data is not None: cmd += ["--data-binary","@-"]
    cmd.append(url)
    try:
        r = subprocess.run(cmd, input=data, capture_output=True,
                           text=True, timeout=timeout+5)
        out = r.stdout or ""
        code, t = 0, None
        if "__CODE__" in out:
            tail = out.rsplit("__CODE__",1)[1].strip().split()
            if tail: code = int(tail[0])
            if len(tail)>1: t = float(tail[1])
            out = out.rsplit("\n__CODE__",1)[0]
        head, _, body = out.partition("\r\n\r\n")
        if not body: head, _, body = out.partition("\n\n")
        return {"http":code,"seg":t,"cookie":"set-cookie:" in head.lower(),
                "location":next((l.split(":",1)[1].strip()[:80] for l in
                    head.splitlines() if l.lower().startswith("location:")),None),
                "body_ok": body.strip()[:3]=="Ok.", "rc":r.returncode}
    except Exception as e:
        return {"http":0,"seg":None,"cookie":False,"location":None,
                "body_ok":False,"rc":-1,"error":type(e).__name__}

def tcp(host, port, timeout=2.5):
    try:
        with socket.create_connection((host,port),timeout=timeout):
            return True
    except Exception:
        return False

def mux_hp():
    """Evidencia en el propio HP One por master mux compartido (solo lectura)."""
    script = (
      "echo DOCKER; docker ps -a --format '{{.Names}}|{{.Status}}' 2>/dev/null | "
      "grep -Ei 'prowlarr|sonarr|radarr|qbittorrent|lidarr|bazarr' ; "
      "echo LISTEN; ss -tln 2>/dev/null | grep -E ':(9696|8989|7878|8080|8686|6767) ' ; "
      "echo LOCAL; for p in 9696 8989 7878 8080 8686 6767; do "
      "printf \"%s \" $p; curl -s -o /dev/null -w '%{http_code} %{time_total}\\n' "
      "--max-time 5 http://127.0.0.1:$p/ ; done; "
      "echo API; for u in 9696/api/v1/system/status 8989/api/v3/system/status "
      "7878/api/v3/system/status 8080/api/v2/app/version; do printf \"%s \" $u; "
      "curl -s -o /dev/null -w '%{http_code} %{time_total}\\n' --max-time 5 "
      "http://127.0.0.1:$u ; done; echo LOAD; uptime")
    try:
        r = subprocess.run(["ssh","-o","ControlPath="+os.path.expanduser("~/.ssh/mux/hp-one"),
            "-o","ControlMaster=no","-o","ConnectTimeout=8","-o","BatchMode=yes",
            "miguel@"+TS, script], capture_output=True, text=True, timeout=60)
        return {"rc":r.returncode,"salida":(r.stdout or "")[:3000],
                "error":(r.stderr or "")[:300]}
    except Exception as e:
        return {"rc":-1,"salida":"","error":type(e).__name__}

def leer_credencial():
    p = os.path.expanduser("~/.config/plataformas-hp/credenciales.txt")
    d = {}
    with open(p, errors="ignore") as f:
        for line in f:
            if "=" in line:
                k,v = line.split("=",1); d[k.strip().lower()] = v.strip()
    return d.get("usuario",""), d.get("contrasena","")

def login(nombre, sub, usuario, clave):
    """1 solo intento. Clave va por stdin de curl, nunca en argv/log."""
    if nombre == "qBittorrent":
        url = f"https://{sub}/api/v2/auth/login"
        data = urllib.parse.urlencode({"username":usuario,"password":clave})
        r = curl(url, timeout=12, proxy="socks5h://127.0.0.1:1080", data=data,
                 headers=[f"Referer: https://{sub}/",
                          "Content-Type: application/x-www-form-urlencoded"])
        r["login_ok"] = bool((r["http"]==200 and (r["body_ok"] or r["cookie"])) or (r["http"]==204 and r["cookie"]))  # qBit nuevo: 204+SID
    else:
        url = f"https://{sub}/login"
        data = urllib.parse.urlencode({"username":usuario,"password":clave,
                                       "rememberMe":"true"})
        r = curl(url, timeout=12, proxy="socks5h://127.0.0.1:1080", data=data,
                 headers=["Content-Type: application/x-www-form-urlencoded"])
        r["login_ok"] = bool(r["cookie"] and r["http"] in (200,302,303)
                             and not (r["location"] and "login" in r["location"].lower()))
    r.pop("body_ok",None)
    return r

HP_SCRIPT = r'''
import json, os, urllib.request, urllib.parse, urllib.error
class NoRedir(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a,**k): return None
op = urllib.request.build_opener(NoRedir)
def req(url, data=None, headers=None):
    r = urllib.request.Request(url, data=data, headers=headers or {})
    try:
        with op.open(r, timeout=15) as resp:
            body = resp.read(200).decode("utf-8","ignore")
            return {"http":resp.status,"cookie":bool(resp.headers.get("Set-Cookie")),
                    "location":(resp.headers.get("Location") or "")[:80],
                    "body_ok":body.strip()[:3]=="Ok."}
    except urllib.error.HTTPError as e:
        body = e.read(200).decode("utf-8","ignore")
        return {"http":e.code,"cookie":bool(e.headers.get("Set-Cookie")),
                "location":(e.headers.get("Location") or "")[:80],
                "body_ok":body.strip()[:3]=="Ok."}
    except Exception as e:
        return {"http":0,"cookie":False,"location":"","body_ok":False,
                "error":type(e).__name__}
cred = {}
p = os.path.expanduser("~/.config/plataformas-hp/credenciales.txt")
try:
    for line in open(p, errors="ignore"):
        if "=" in line:
            k,v = line.split("=",1); cred[k.strip().lower()] = v.strip()
except Exception:
    pass
usuario, clave = cred.get("usuario",""), cred.get("contrasena","")
out = {"credencial_en_hp": bool(usuario and clave), "plataformas":{}}
for nombre,puerto,sub in [("Prowlarr",9696,"prowlarr-hp.inea.mx"),
    ("Sonarr",8989,"sonarr-hp.inea.mx"),("Radarr",7878,"radarr-hp.inea.mx"),
    ("qBittorrent",8080,"qbittorrent-hp.inea.mx")]:
    e = {"https_get":req(f"https://{sub}/"),
         "lan_get":req(f"http://192.168.1.134:{puerto}/"),
         "ts_get":req(f"http://100.104.166.73:{puerto}/")}
    if usuario and clave:
        if nombre=="qBittorrent":
            data = urllib.parse.urlencode(
                {"username":usuario,"password":clave}).encode()
            r = req(f"https://{sub}/api/v2/auth/login", data,
                    {"Referer":f"https://{sub}/",
                     "Content-Type":"application/x-www-form-urlencoded"})
            r["login_ok"] = bool((r["http"]==200 and (r["body_ok"] or r["cookie"])) or (r["http"]==204 and r["cookie"]))  # qBit nuevo: 204+SID
        else:
            data = urllib.parse.urlencode(
                {"username":usuario,"password":clave,"rememberMe":"true"}).encode()
            r = req(f"https://{sub}/login", data,
                    {"Content-Type":"application/x-www-form-urlencoded"})
            r["login_ok"] = bool(r["cookie"] and r["http"] in (200,302,303)
                and "login" not in r["location"].lower())
        r.pop("body_ok",None); e["login_publico_1_intento"] = r
    for k in ("https_get","lan_get","ts_get"): e[k].pop("body_ok",None)
    out["plataformas"][nombre] = e
print(json.dumps(out))
'''

def login_via_hp():
    """Login publico ejecutado EN HP One (egress VM muerto): la clave se lee
    del espejo 600 en HP y nunca sale de ahi ni se imprime."""
    try:
        r = subprocess.run(["ssh","-o","ControlPath="+os.path.expanduser("~/.ssh/mux/hp-one"),
            "-o","ControlMaster=no","-o","ConnectTimeout=8","-o","BatchMode=yes",
            "miguel@"+TS,"python3 -"], input=HP_SCRIPT, capture_output=True,
            text=True, timeout=120)
        return {"rc":r.returncode,
                "resultado":json.loads(r.stdout.strip().splitlines()[-1])
                if r.stdout.strip() else None,
                "error":(r.stderr or "")[:300]}
    except Exception as e:
        return {"rc":-1,"resultado":None,"error":type(e).__name__}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--login",action="store_true")
    ap.add_argument("--login-via-hp",action="store_true",
                    help="1 intento/plataforma desde HP One (clave no sale de HP)")
    ap.add_argument("--json"); ap.add_argument("--md")
    a = ap.parse_args()
    res = {"generado":now(),"nodo":"HP One","lan":LAN,"tailscale":TS,
           "vivas":[],"paradas":[],"ausentes":[],"mux_hp":mux_hp()}
    if a.login_via_hp:
        res["desde_hp_one"] = login_via_hp()
    usuario = clave = ""
    if a.login:
        try: usuario, clave = leer_credencial()
        except Exception: usuario = clave = ""
    for nombre,puerto,sub,api in LIVE:
        e = {"plataforma":nombre,"puerto":puerto,"usuario":"Admin",
             "https":curl(f"https://{sub}/",12,"socks5h://127.0.0.1:1080"),
             "lan":curl(f"http://{LAN}:{puerto}/",4),
             "tailscale":curl(f"http://{TS}:{puerto}/",4),
             "api_lan":curl(f"http://{LAN}:{puerto}{api}",4)}
        for k in ("https","lan","tailscale","api_lan"):
            e[k].pop("body_ok",None)
        if a.login and usuario and clave:
            e["login_publico_1_intento"] = login(nombre,sub,usuario,clave)
        elif a.login:
            e["login_publico_1_intento"] = {"login_ok":False,"http":0,
                "nota":"credencial no legible por ruta; sin intento"}
        res["vivas"].append(e)
    clave = ""
    jobs = [(n,p,h) for n,p in STOPPED+ABSENT for h in (LAN,TS)]
    with concurrent.futures.ThreadPoolExecutor(16) as ex:
        vals = list(ex.map(lambda j: tcp(j[2],j[1]), jobs))
    abiertos = {(n,h):v for (n,p,h),v in zip(jobs,vals)}
    for nombre,puerto in STOPPED:
        res["paradas"].append({"plataforma":nombre,"puerto":puerto,
            "tcp_lan":abiertos[(nombre,LAN)],"tcp_ts":abiertos[(nombre,TS)]})
    for nombre,puerto in ABSENT:
        res["ausentes"].append({"plataforma":nombre,"puerto":puerto,
            "tcp_lan":abiertos[(nombre,LAN)],"tcp_ts":abiertos[(nombre,TS)]})
    txt = json.dumps(res,ensure_ascii=False,indent=1)
    if a.json:
        open(os.path.expanduser(a.json),"w").write(txt+"\n")
    if a.md:
        L=[f"# Salida tool HP One *arr — {res['generado']}","",
           "| Plataforma | HTTPS | LAN | Tailscale | API LAN | Login Admin (1 intento) |",
           "|---|---|---|---|---|---|"]
        for e in res["vivas"]:
            lg=e.get("login_publico_1_intento",{})
            L.append(f"| {e['plataforma']} :{e['puerto']} | {e['https']['http']} "
              f"({e['https']['seg']}s) | {e['lan']['http']} | {e['tailscale']['http']} "
              f"| {e['api_lan']['http']} | http={lg.get('http')} ok={lg.get('login_ok')} |")
        L += ["","Paradas (TCP abierto?): "+ ", ".join(
              f"{e['plataforma']} LAN={e['tcp_lan']} TS={e['tcp_ts']}" for e in res["paradas"]),
              "Ausentes (TCP abierto?): "+ ", ".join(
              f"{e['plataforma']} LAN={e['tcp_lan']} TS={e['tcp_ts']}" for e in res["ausentes"]),
              "","Desde HP One (HTTPS/LAN/TS + login 1 intento, clave sin salir de HP): "
              + json.dumps(res.get("desde_hp_one"),ensure_ascii=False),
              "","Mux HP One (rc=%s):"%res["mux_hp"]["rc"],"```",
              res["mux_hp"]["salida"].strip(),"```"]
        open(os.path.expanduser(a.md),"w").write("\n".join(L)+"\n")
    print(txt)
    return 0

if __name__ == "__main__":
    sys.exit(main())
