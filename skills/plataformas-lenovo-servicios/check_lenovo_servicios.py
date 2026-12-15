#!/usr/bin/env python3
"""Verificación solo-lectura de las 12 filas Lenovo servicios/correo/bóveda/malla.

Sin secretos en salida: nunca imprime cuerpos de respuesta ni valores de
credenciales. La bóveda solo se sondea por viveza (HEAD :9876, GET
:9877/api/health, estado HTTP público). Mesh-control: si existe el token en
~/.config/mesh-control/tokens/lenovo, hace UN GET /health autenticado en
memoria y reporta solo el código HTTP.
Uso: check_lenovo_servicios.py [--json salida.json] [--md salida.md] [--timeout 6]
Vías públicas: directo y SOCKS 127.0.0.1:1080 (egress VM intermitente: un
000/530 por una vía no prueba origen caído; se contrastan vías).
"""
import argparse, concurrent.futures, datetime, json, os, socket, subprocess, sys, urllib.request, urllib.error

LAN, TS = "192.168.1.86", "100.74.186.103"
# (plataforma, vía, url, método, nota/gate esperado)
P = []
def add(plat, via, url, method="GET", nota=""):
    P.append(dict(plataforma=plat, via=via, url=url, metodo=method, nota=nota))

for plat, port, pub, extra in [
    ("Mail-service (envío)", 20133, "https://send.inea.mx/", "/health"),
    ("Mail-control / máscaras", 20130, "https://mail.inea.mx/", None),
]:
    add(plat, "HTTPS público directo", pub, "GET", "sin login en inventario")
    add(plat, "HTTPS público SOCKS :1080", pub, "GET", "contraste egress")
    add(plat, "LAN", f"http://{LAN}:{port}/")
    add(plat, "Tailscale", f"http://{TS}:{port}/")
    if extra:
        add(plat, "LAN health", f"http://{LAN}:{port}{extra}", "GET", "health")
        add(plat, "Tailscale health", f"http://{TS}:{port}{extra}", "GET", "health")

add("Helper Honor / phone_ui", "LAN", f"http://{LAN}:20198/", "GET", "gate 401 esperado")
add("Helper Honor / phone_ui", "Tailscale", f"http://{TS}:20198/", "GET", "gate 401 esperado")
add("gRPC sidecar CiverPlayRemote", "LAN", f"http://{LAN}:50051/", "GET", "gRPC: 400 HTTP esperado")
add("gRPC sidecar CiverPlayRemote", "Tailscale", f"http://{TS}:50051/", "GET", "gRPC: 400 HTTP esperado")
add("Panel volumen / control remoto", "LAN", f"http://{LAN}:18796/")
add("Panel volumen / control remoto", "Tailscale", f"http://{TS}:18796/")
add("Panel volumen / control remoto", "HTTPS quick-tunnel efímero",
    "https://leo-sacred-became-adrian.trycloudflare.com/", "GET", "efímero 13 dic, puede haber caducado")
for plat, port, pubs in [
    ("OmniRouter / OmniRoute (Lenovo) — parada, no levantar", 20128,
     ["https://omniroute.inea.mx/", "https://omnirouter.civer.cloud/"]),
    ("OpenClaw (Lenovo) — parada, no levantar", 18789, ["https://openclaw.inea.mx/"]),
]:
    for u in pubs:
        add(plat, "HTTPS público directo", u, "GET", "502 conocido si origen parado")
        add(plat, "HTTPS público SOCKS :1080", u, "GET", "contraste egress")
    add(plat, "LAN", f"http://{LAN}:{port}/", "GET", "parada esperada")
    add(plat, "Tailscale", f"http://{TS}:{port}/", "GET", "parada esperada")

# Bóveda: SOLO viveza, jamás leer credenciales ni cuerpos.
add("Vault credenciales (Lenovo)", "LAN HEAD :9876", f"http://{LAN}:9876/", "HEAD", "solo viveza")
add("Vault credenciales (Lenovo)", "Tailscale HEAD :9876", f"http://{TS}:9876/", "HEAD", "solo viveza")
add("Vault credenciales (Lenovo)", "LAN GET :9877/api/health", f"http://{LAN}:9877/api/health", "GET", "solo viveza")
add("Vault credenciales (Lenovo)", "Tailscale GET :9877/api/health", f"http://{TS}:9877/api/health", "GET", "solo viveza")
add("Vault credenciales (Lenovo)", "HTTPS público directo", "https://vault.inea.mx/", "HEAD", "401 gate / 530 túnel")
add("Vault credenciales (Lenovo)", "HTTPS público SOCKS :1080", "https://vault.inea.mx/", "HEAD", "contraste egress")

add("Mesh-control agent (Lenovo)", "LAN /health sin auth", f"http://{LAN}:20199/health", "GET", "Bearer por diseño")
add("Mesh-control agent (Lenovo)", "Tailscale /health sin auth", f"http://{TS}:20199/health", "GET", "Bearer por diseño")
for port in (18991, 18992, 8222, 18081, 18139):
    add("Mesh-exec / NATS / comms (Lenovo)", f"LAN :{port}", f"http://{LAN}:{port}/")
    add("Mesh-exec / NATS / comms (Lenovo)", f"Tailscale :{port}", f"http://{TS}:{port}/")
add("Mesh-exec / NATS / comms (Lenovo)", "LAN TCP :4222 NATS", f"tcp://{LAN}:4222", "TCP", "NATS no es HTTP")
add("Mesh-exec / NATS / comms (Lenovo)", "Tailscale TCP :4222 NATS", f"tcp://{TS}:4222", "TCP", "NATS no es HTTP")
for port in (8384, 9001):
    add("Descargas / Syncthing / UMS / Docker (Lenovo)", f"LAN :{port}", f"http://{LAN}:{port}/", "GET", "nada corriendo 13 dic")
    add("Descargas / Syncthing / UMS / Docker (Lenovo)", f"Tailscale :{port}", f"http://{TS}:{port}/", "GET", "nada corriendo 13 dic")
for u in ("https://civerplay.com/", "https://send.inea.mx/", "https://mail.inea.mx/"):
    add("Cloudflared túneles Lenovo (soberano+mail)", "HTTPS público directo", u, "GET", "gate en cada app")
    add("Cloudflared túneles Lenovo (soberano+mail)", "HTTPS público SOCKS :1080", u, "GET", "contraste egress")

def probe(p, timeout):
    r = dict(p)
    if p["metodo"] == "TCP":
        host, port = p["url"][6:].rsplit(":", 1)
        try:
            with socket.create_connection((host, int(port)), timeout=timeout):
                r.update(codigo="TCP-abierto", curl_exit=0)
        except Exception as e:
            r.update(codigo="000", curl_exit=type(e).__name__)
        r["segundos"] = None
        return r
    cmd = ["curl", "-s", "-o", "/dev/null", "-w", "%{http_code} %{time_total}",
           "--max-time", str(timeout), "--connect-timeout", "3", "--noproxy", "*"]
    if "SOCKS" in p["via"]:
        cmd = ["curl", "-s", "-o", "/dev/null", "-w", "%{http_code} %{time_total}",
               "--max-time", str(timeout), "--connect-timeout", "3",
               "--proxy", "socks5h://127.0.0.1:1080"]
    if p["metodo"] == "HEAD":
        cmd.append("-I")
    cmd.append(p["url"])
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout + 5)
        parts = out.stdout.strip().split()
        r["codigo"] = parts[0] if parts else "000"
        r["segundos"] = float(parts[1]) if len(parts) > 1 else None
        r["curl_exit"] = out.returncode  # 7=refused 28=timeout 6=DNS
    except Exception as e:
        r.update(codigo="000", segundos=None, curl_exit=type(e).__name__)
    return r

def mesh_auth(timeout):
    """Un solo GET /health autenticado; token solo en memoria, nunca impreso."""
    path = os.path.expanduser("~/.config/mesh-control/tokens/lenovo")
    base = dict(plataforma="Mesh-control agent (Lenovo)",
                via="Tailscale /health Bearer (1 uso, token por ruta)",
                url=f"http://{TS}:20199/health", metodo="GET",
                nota="token ~/.config/mesh-control/tokens/lenovo (600), valor nunca impreso")
    if not os.path.exists(path):
        return dict(base, codigo="sin-token-en-ruta", segundos=None, curl_exit=None)
    try:
        token = open(path).read().strip()
        req = urllib.request.Request(base["url"], headers={"Authorization": "Bearer " + token})
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(req, timeout=timeout) as resp:
            code = resp.status
    except urllib.error.HTTPError as e:
        code = e.code
    except Exception as e:
        return dict(base, codigo="000", segundos=None, curl_exit=type(e).__name__)
    finally:
        token = None
    return dict(base, codigo=str(code), segundos=None, curl_exit=0)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json"); ap.add_argument("--md"); ap.add_argument("--timeout", type=int, default=6)
    a = ap.parse_args()
    ts = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-7))).strftime("%Y-%m-%d %H:%M:%S MST")
    with concurrent.futures.ThreadPoolExecutor(max_workers=16) as ex:
        results = list(ex.map(lambda p: probe(p, a.timeout), P))
    results.append(mesh_auth(a.timeout))
    order = {p["plataforma"]: i for i, p in enumerate(P)}
    results.sort(key=lambda r: order.get(r["plataforma"], 99))
    doc = dict(generado=ts, alcance="12 filas Lenovo servicios/correo/bóveda/malla",
               nota="solo códigos HTTP/TCP y tiempos; sin cuerpos ni valores de credenciales",
               resultados=results)
    md = [f"# Check Lenovo servicios — {ts}", "",
          "| Plataforma | Vía | URL | Código | s | curl_exit | Nota |",
          "|---|---|---|---|---|---|---|"]
    for r in results:
        md.append(f"| {r['plataforma']} | {r['via']} | {r['url']} | {r['codigo']} | "
                  f"{r['segundos'] if r['segundos'] is not None else '—'} | {r['curl_exit']} | {r['nota']} |")
    text = "\n".join(md) + "\n"
    if a.json:
        open(a.json, "w").write(json.dumps(doc, ensure_ascii=False, indent=2))
    if a.md:
        open(a.md, "w").write(text)
    print(text)
    return 0

if __name__ == "__main__":
    sys.exit(main())
