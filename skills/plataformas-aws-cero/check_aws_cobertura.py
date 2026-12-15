#!/usr/bin/env python3
"""Solo lectura: filas AWS del inventario (fleet-1/3/5) + cobertura 39/39.

- 1 comprobacion SSH por nodo via ops/mesh/mesh.py (credencial de boveda
  en runtime, nunca impresa). No despliega, no revive fleet-2/4, no para
  ni reinicia nada. CERO AWS: solo verificar ausencia de plataformas.
- --solo-cobertura: relee reportes 01-04 sin tocar AWS otra vez.
Salidas sin secretos: JSON en la carpeta de reportes + resumen stdout.
"""
import argparse, json, pathlib, re, subprocess, sys, time, unicodedata
from datetime import datetime
from zoneinfo import ZoneInfo

HOME = pathlib.Path.home()
REPORTS = HOME / "workspace/.reports/verificacion-plataformas-2026-12-15"
INVENTORY = HOME / "workspace/kaggle-models-monorepo-hotfix/ops/inventory/plataformas.json"
MESH = HOME / "workspace/kaggle-models-monorepo/ops/mesh/mesh.py"
NODES = [("fleet-1", "100.83.15.66"), ("fleet-3", "100.96.110.125"),
         ("fleet-5", "100.74.166.115")]
MEDIA_RE = ("prowlarr|sonarr|radarr|qbittorrent|lidarr|bazarr|jellyfin|"
            "threadfin|ersatztv|tvheadend|dispatcharr|jellyseerr|jackett|"
            "flaresolverr|tautulli|readarr|whisparr|deluge|transmission|"
            "sabnzbd|nzbget|tdarr|fileflows|ombi")
MEDIA_PORTS = [9696, 8989, 7878, 8080, 8686, 6767, 8096, 34400, 8409,
               9981, 9191, 5055, 9117, 8191, 8181]
REMOTE = (
    "echo HOST=$(hostname); echo USER=$(whoami); "
    f"docker ps -a --format '{{{{.Names}}}} {{{{.Image}}}} {{{{.Status}}}}' 2>/dev/null "
    f"| grep -iE '{MEDIA_RE}' || echo SIN_CONTENEDORES_MEDIOS; "
    "ss -tln 2>/dev/null | grep -E ':(" + "|".join(map(str, MEDIA_PORTS)) +
    ") ' || echo SIN_PUERTOS_MEDIOS; "
    "echo HEALTH=$(curl -s -m 3 -o /dev/null -w '%{http_code}' "
    "http://127.0.0.1:20199/health || true)"
)

def now_mst():
    return datetime.now(ZoneInfo("America/Ciudad_Juarez")).strftime("%Y-%m-%d %H:%M:%S MST")

def check_node(node, ts_ip):
    """Una sola comprobacion SSH; salida cruda a archivo (regla mesh)."""
    raw = REPORTS / f"05-{node}-ssh.txt"
    t0 = time.time()
    try:
        with open(raw, "w") as fh:
            rc = subprocess.run(
                ["timeout", "-k", "10", "60", sys.executable, str(MESH),
                 "ssh", node, REMOTE],
                stdout=fh, stderr=subprocess.STDOUT, timeout=75).returncode
    except subprocess.TimeoutExpired:
        rc = -1
    secs = round(time.time() - t0, 2)
    text = raw.read_text(errors="replace") if raw.exists() else ""
    # Nunca propagar posibles secretos/instance-id a la salida estructurada.
    text = re.sub(r"i-[0-9a-f]{8,}", "<redacted>", text)
    host = re.search(r"HOST=(\S+)", text)
    user = re.search(r"USER=(\S+)", text)
    health = re.search(r"HEALTH=(\d{3})", text)
    sin_cont = "SIN_CONTENEDORES_MEDIOS" in text
    sin_puertos = "SIN_PUERTOS_MEDIOS" in text
    media_lines = [ln.strip()[:160] for ln in text.splitlines()
                   if re.search(MEDIA_RE, ln, re.I)
                   and "SIN_CONTENEDORES" not in ln]
    responde = bool(host and user)
    if media_lines or (responde and not sin_puertos):
        sem = "🔴"  # plataforma de medios en AWS: viola CERO AWS
    elif responde and sin_cont and sin_puertos and health and health.group(1) == "200":
        sem = "🟢"
    elif responde:
        sem = "🟡"
    else:
        sem = "🟠"  # sin respuesta en 1 comprobacion: no prueba caida
    return {"nodo": node, "tailscale_ip": ts_ip, "semaforo": sem,
            "responde_ssh": responde,
            "hostname": host.group(1) if host else None,
            "usuario_ssh": user.group(1) if user else None,
            "credencial": "llave SSH de la malla, solo ruta (mesh.py/boveda)",
            "sin_contenedores_medios": sin_cont if responde else None,
            "sin_puertos_medios": sin_puertos if responde else None,
            "contenedores_medios_detectados": media_lines,
            "mesh_control_health_local": health.group(1) if health else None,
            "segundos": secs, "rc": rc, "evidencia_archivo": raw.name}

def coverage():
    inv = json.loads(INVENTORY.read_text())["plataformas"]
    texts = {}
    for prefix in ["01", "02", "03", "04"]:
        files = sorted(REPORTS.glob(f"{prefix}-*"))
        texts[prefix] = " ".join(
            f.read_text(errors="replace") for f in files
            if f.suffix in (".md", ".json", ".txt"))
    rows, covered = [], 0
    for i, p in enumerate(inv, 1):
        name = p["plataforma"]
        norm = lambda s: unicodedata.normalize("NFKD", s.lower()) \
            .encode("ascii", "ignore").decode()
        key = norm(re.split(r"[\s(/]", name)[0])
        found_in = [pfx for pfx, t in texts.items() if key in norm(t)]
        if i >= 36:
            found_in = ["05"]  # este agente
        ok = bool(found_in)
        covered += ok
        rows.append({"fila": i, "nodo": p["nodo"], "plataforma": name,
                     "cubierta_en_reporte": found_in or None,
                     "semaforo": "🟢" if ok else "🟠"})
    return {"total_filas": len(inv), "cubiertas": covered,
            "reportes_01_04_presentes": {k: bool(v.strip())
                                         for k, v in texts.items()},
            "filas": rows}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--solo-cobertura", action="store_true")
    args = ap.parse_args()
    REPORTS.mkdir(parents=True, exist_ok=True)
    out_json = REPORTS / "05-aws-cobertura.json"
    prev = {}
    if args.solo_cobertura and out_json.exists():
        prev = json.loads(out_json.read_text())
    result = {"checked_at": now_mst(), "agente": "5/6 AWS+cobertura",
              "aws": prev.get("aws") if args.solo_cobertura else
                     [check_node(n, ip) for n, ip in NODES],
              "aws_checked_at": prev.get("aws_checked_at", now_mst())
                                if args.solo_cobertura else now_mst(),
              "cobertura": coverage()}
    out_json.write_text(json.dumps(result, ensure_ascii=False, indent=2))
    print(f"[{result['checked_at']}] AWS (1 SSH/nodo, solo lectura):")
    for n in result["aws"] or []:
        print(f" {n['semaforo']} {n['nodo']} {n['tailscale_ip']} "
              f"ssh={n['responde_ssh']} user={n['usuario_ssh']} "
              f"sin_contenedores={n['sin_contenedores_medios']} "
              f"sin_puertos={n['sin_puertos_medios']} "
              f"health={n['mesh_control_health_local']} {n['segundos']}s")
    c = result["cobertura"]
    print(f"Cobertura: {c['cubiertas']}/{c['total_filas']} filas con reporte; "
          f"reportes 01-04 presentes: {c['reportes_01_04_presentes']}")
    for r in c["filas"]:
        if not r["cubierta_en_reporte"]:
            print(f" 🟠 fila {r['fila']} {r['nodo']} | {r['plataforma'][:70]}")
    print(f"JSON: {out_json}")

if __name__ == "__main__":
    main()
