#!/usr/bin/env python3
"""Verificación SOLO LECTURA de las 10 filas Lenovo CiverPlay.

Vías: HTTPS público (directo sin proxy + SOCKS 127.0.0.1:1080), LAN
192.168.1.86 y Tailscale 100.74.186.103 desde esta VM, y sonda local en
Lenovo vía mesh (localhost/LAN/TS, procesos rclone, junctions C:\\media,
puertos *arr ausentes). Credencial: 1 login con cuenta de AGENTE
(agente-tipo-minina) leída en Lenovo desde
F:\\civerplay-quitar-colecciones-2026-12-15\\credenciales-agentes.json;
el valor y el token nunca salen de Lenovo ni se imprimen.
Nunca para/reinicia nada, no crea cuentas, no cambia perfiles/permisos.
Salida: JSON en stdout. Uso: python3 check_lenovo_civerplay.py [--sin-mesh] [--sin-login]
"""
import base64, json, subprocess, sys, time, zlib
from datetime import datetime, timezone, timedelta

MST = timezone(timedelta(hours=-7))
LAN, TS = "192.168.1.86", "100.74.186.103"

PUBLIC = [
    ("Jellyfin/CiverPlay", "https://civerplay.com/System/Info/Public"),
    ("Jellyfin/CiverPlay", "https://civerplay.com/web/"),
    ("Jellyfin/CiverPlay", "https://www.civerplay.com/System/Info/Public"),
    ("Jellyfin/CiverPlay", "https://civerplay.inea.mx/System/Info/Public"),
    ("Jellyfin/CiverPlay", "https://cyberplay.inea.mx/System/Info/Public"),
    ("Avatares", "https://avatares.civerplay.com/"),
]
# (plataforma, puerto, path) — LAN/TS desde VM (suelen no rutear: no prueba caída)
PORTS = [
    ("Jellyfin/CiverPlay", 8096, "/System/Info/Public"),
    ("Perfiles API", 20142, "/"), ("Bridge perfiles", 20144, "/"),
    ("Registro", 20141, "/"), ("Avatares", 8097, "/"),
    ("Inventario/tablero", 18790, "/"), ("Catálogo", 18797, "/"),
    ("Receptores", 18792, "/"), ("Receptores", 18795, "/"),
    ("Receptores", 18810, "/"), ("Receptores", 18793, "/"),
    ("Receptores", 18794, "/"),
]
ARR = [8989, 7878, 9696, 6767, 8080, 9981, 8409, 34400]

def curl(url, via, timeout=12):
    cmd = ["curl", "-sS", "-o", "/dev/null", "-w", "%{http_code} %{time_total}",
           "--max-time", str(timeout)]
    if via == "socks":
        cmd += ["--socks5-hostname", "127.0.0.1:1080"]
    elif via == "directo":
        cmd += ["--noproxy", "*"]
    cmd.append(url)
    t = time.time()
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout + 5)
        parts = r.stdout.split()
        return {"via": via, "url": url, "http": int(parts[0]) if parts else 0,
                "secs": round(float(parts[1]), 3) if len(parts) > 1 else round(time.time() - t, 3),
                "curl_exit": r.returncode,
                "error": (r.stderr.strip()[:160] or None)}
    except Exception as e:
        return {"via": via, "url": url, "http": 0, "secs": round(time.time() - t, 3),
                "curl_exit": None, "error": f"{type(e).__name__}: {e}"[:160]}

REMOTE = r'''
import json, os, socket, subprocess, urllib.request, urllib.error
def get(url, timeout=4):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "check-lenovo-civerplay"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read(65536)
            return {"url": url, "http": r.status, "bytes": len(body),
                    "location": r.headers.get("Location")}
    except urllib.error.HTTPError as e:
        return {"url": url, "http": e.code, "bytes": 0,
                "location": e.headers.get("Location") if e.headers else None}
    except Exception as e:
        return {"url": url, "http": 0, "error": f"{type(e).__name__}: {e}"[:140]}
class NoRedir(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k): return None
def get_noredir(url, timeout=4):
    try:
        op = urllib.request.build_opener(NoRedir)
        req = urllib.request.Request(url, headers={"User-Agent": "check-lenovo-civerplay"})
        with op.open(req, timeout=timeout) as r:
            return {"url": url, "http": r.status, "location": r.headers.get("Location")}
    except urllib.error.HTTPError as e:
        return {"url": url, "http": e.code,
                "location": e.headers.get("Location") if e.headers else None}
    except Exception as e:
        return {"url": url, "http": 0, "error": f"{type(e).__name__}: {e}"[:140]}
out = {"host": socket.gethostname(), "checks": []}
targets = [("Jellyfin/CiverPlay",8096,"/System/Info/Public"),("Jellyfin/CiverPlay",8096,"/web/"),
 ("Perfiles API",20142,"/"),("Bridge perfiles",20144,"/"),("Registro",20141,"/"),
 ("Avatares",8097,"/"),("Inventario/tablero",18790,"/"),("Catalogo",18797,"/"),
 ("Receptores",18792,"/"),("Receptores",18795,"/"),("Receptores",18810,"/"),
 ("Receptores",18793,"/"),("Receptores",18794,"/")]
for name, port, path in targets:
    for host, via in [("127.0.0.1","localhost"),("192.168.1.86","LAN"),("100.74.186.103","Tailscale")]:
        c = get_noredir(f"http://{host}:{port}{path}")
        c.update({"plataforma": name, "via": via, "puerto": port})
        out["checks"].append(c)
# System/Info/Public detalle (sin secretos)
try:
    with urllib.request.urlopen("http://127.0.0.1:8096/System/Info/Public", timeout=5) as r:
        info = json.loads(r.read().decode("utf-8", "replace"))
    out["jellyfin_public"] = {"ServerName": info.get("ServerName"),
        "Version": info.get("Version"), "Id_prefix": str(info.get("Id",""))[:8],
        "LocalAddress": info.get("LocalAddress")}
except Exception as e:
    out["jellyfin_public"] = {"error": f"{type(e).__name__}: {e}"[:140]}
# Publico desde Lenovo (contraste si el egress de la VM esta caido)
pub = {}
for url in ["https://civerplay.com/System/Info/Public","https://civerplay.com/web/",
            "https://www.civerplay.com/System/Info/Public","https://civerplay.inea.mx/System/Info/Public",
            "https://cyberplay.inea.mx/System/Info/Public","https://avatares.civerplay.com/"]:
    pub[url] = get(url, timeout=15)
out["publico_desde_lenovo"] = pub
# rclone + junctions
try:
    tl = subprocess.run(["tasklist","/FI","IMAGENAME eq rclone.exe","/FO","CSV","/NH"],
                        capture_output=True, text=True, timeout=30).stdout
    out["rclone_procesos"] = sum(1 for ln in tl.splitlines() if "rclone.exe" in ln.lower())
except Exception as e:
    out["rclone_procesos"] = None; out["rclone_error"] = str(e)[:140]
try:
    out["media_junctions"] = sorted(os.listdir(r"C:\media"))
except Exception as e:
    out["media_junctions"] = []; out["media_error"] = f"{type(e).__name__}: {e}"[:140]
# *arr ausentes: connect_ex localhost
arr = {}
for p in [8989,7878,9696,6767,8080,9981,8409,34400]:
    s = socket.socket(); s.settimeout(1.5)
    arr[str(p)] = (s.connect_ex(("127.0.0.1", p)) == 0); s.close()
out["arr_puertos_escuchando"] = arr
# Login agente (1 intento, valor nunca impreso)
login = {"cuenta": "agente-tipo-minina", "omitido": bool(globals().get("SIN_LOGIN")),
         "ruta_credencial": r"F:\civerplay-quitar-colecciones-2026-12-15\credenciales-agentes.json"}
try:
    if globals().get("SIN_LOGIN"): raise RuntimeError("login omitido por --sin-login")
    creds = json.load(open(login["ruta_credencial"], encoding="utf-8-sig"))
    entry = creds.get("agente-tipo-minina") or creds.get("frente-g-user")
    if isinstance(entry, dict):
        user = entry.get("username") or entry.get("user") or "agente-tipo-minina"
        pw = entry.get("password") or entry.get("pw") or entry.get("clave")
    else:
        user, pw = "agente-tipo-minina", entry
    login["cuenta"] = user
    if not pw:
        login.update({"http": 0, "error": "sin valor en ruta para la cuenta agente"})
    else:
        data = json.dumps({"Username": user, "Pw": pw}).encode()
        req = urllib.request.Request("http://127.0.0.1:8096/Users/AuthenticateByName",
            data=data, headers={"Content-Type": "application/json",
            "Authorization": 'MediaBrowser Client="check", Device="lenovo", DeviceId="check-lenovo-civerplay", Version="1.0"',
            "Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=8) as r:
                resp = json.loads(r.read().decode("utf-8", "replace"))
                token = resp.get("AccessToken")
                login.update({"http": r.status, "token_presente": bool(token),
                    "is_admin": bool((resp.get("User") or {}).get("Policy", {}).get("IsAdministrator"))})
                if token:
                    lo = urllib.request.Request("http://127.0.0.1:8096/Sessions/Logout",
                        data=b"", method="POST",
                        headers={"X-Emby-Token": token})
                    try:
                        with urllib.request.urlopen(lo, timeout=5) as lr:
                            login["logout_http"] = lr.status
                    except Exception as e:
                        login["logout_http"] = 0; login["logout_error"] = str(e)[:100]
        except urllib.error.HTTPError as e:
            login.update({"http": e.code, "token_presente": False})
except Exception as e:
    login.update({"http": 0, "error": f"{type(e).__name__}: {e}"[:160]})
out["login_agente"] = login
print(json.dumps(out))
'''

def mesh_probe(sin_login=False):
    b64 = base64.b64encode(zlib.compress(REMOTE.encode(), 9)).decode()
    pre = "SIN_LOGIN=True;" if sin_login else ""
    remote_cmd = f'py -c "{pre}import base64;import zlib;exec(zlib.decompress(base64.b64decode(\'{b64}\')))"'
    cmd = ["timeout", "-k", "15", "240", "python3",
           "/home/hatch/workspace/kaggle-models-monorepo/ops/mesh/mesh.py",
           "ssh", "lenovo", remote_cmd]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=260,
                           cwd="/home/hatch/workspace/kaggle-models-monorepo")
        lines = [ln for ln in r.stdout.splitlines() if ln.strip().startswith("{")]
        if lines:
            return {"exit": r.returncode, "data": json.loads(lines[-1])}
        return {"exit": r.returncode, "data": None,
                "stdout_tail": r.stdout[-500:], "stderr_tail": r.stderr[-500:]}
    except Exception as e:
        return {"exit": None, "data": None, "error": f"{type(e).__name__}: {e}"[:200]}

def main():
    out = {"checked_at_mst": datetime.now(MST).strftime("%Y-%m-%d %H:%M:%S MST"),
           "publico": [], "vm_lan_ts": [], "mesh_lenovo": None}
    for name, url in PUBLIC:
        for via in ("directo", "socks"):
            c = curl(url, via); c["plataforma"] = name; out["publico"].append(c)
    for name, port, path in PORTS:
        for host, via in ((LAN, "LAN"), (TS, "Tailscale")):
            c = curl(f"http://{host}:{port}{path}", "directo", timeout=4)
            c.update({"plataforma": name, "via": via, "puerto": port})
            out["vm_lan_ts"].append(c)
    if "--sin-mesh" not in sys.argv:
        out["mesh_lenovo"] = mesh_probe(sin_login="--sin-login" in sys.argv)
    out["finished_at_mst"] = datetime.now(MST).strftime("%Y-%m-%d %H:%M:%S MST")
    print(json.dumps(out, indent=1, ensure_ascii=False))

if __name__ == "__main__":
    main()
