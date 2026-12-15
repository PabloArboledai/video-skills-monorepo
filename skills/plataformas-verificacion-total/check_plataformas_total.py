#!/usr/bin/env python3
"""Consolidador 39/39 de plataformas HP One / Lenovo / AWS (solo lectura).

Corre (con --run-tools) las 5 tools de grupo en
~/workspace/custom-skills/plataformas-{hp-arr,hp-tv,lenovo-civerplay,
lenovo-servicios,aws-cero}/check_*.py SIN flags de login (cada tool decide
su sonda segura por defecto; el login de 1 intento lo hace el agente dueño
de cada grupo) e ingiere los reportes 01-05 de
~/workspace/.reports/verificacion-plataformas-2026-12-15/.
Cruza contra el inventario ops/inventory/plataformas.json (39 filas) y
emite matriz MD+JSON con semáforo por presencia de evidencia.
Sin secretos: nunca lee credenciales ni imprime cuerpos; solo nombres,
códigos HTTP ya registrados y rutas de evidencia.

Uso:
  check_plataformas_total.py [--run-tools] [--timeout 240]
                             [--reports DIR] [--inventory JSON]
                             [--out-md F] [--out-json F]
"""
import argparse, glob, json, os, re, subprocess, sys, unicodedata
from datetime import datetime
try:
    from zoneinfo import ZoneInfo; TZ = ZoneInfo("America/Ciudad_Juarez")
except Exception:
    TZ = None

HOME = os.path.expanduser("~")
GROUPS = ["hp-arr", "hp-tv", "lenovo-civerplay", "lenovo-servicios", "aws-cero"]
# grupo -> filas del inventario que le pertenecen (por nodo/orden de tabla)
GROUP_OF = {}
def assign(names, group):
    for n in names: GROUP_OF[n] = group
assign(["Prowlarr","Sonarr","Radarr","qBittorrent","Lidarr","Bazarr",
        "Readarr/Whisparr/Deluge/Transmission/SABnzbd/NZBGet/Jellyseerr/Jackett/FlareSolverr/Tautulli/Tdarr/FileFlows/Ombi (ausentes HP)"], "hp-arr")
assign(["Threadfin","ErsatzTV","Tvheadend","Dispatcharr",
        "Jellyfin (viejo HP, NO producción)","Sonarr/Radarr viejos HP"], "hp-tv")
assign(["Jellyfin / CiverPlay","Perfiles API / cuentas","Bridge perfiles post-login",
        "Registro Jellyfin","Avatares","Inventario CiverPlay / tablero",
        "Catálogo CiverPlay","Receptores inventario (anti-dup/salud/idioma/resolver-strm)",
        "rclone mounts (9 read-only)",
        "*arr/qBittorrent/TV en Lenovo (Sonarr/Radarr/Prowlarr/Bazarr/Tvheadend/ErsatzTV/Threadfin/Dispatcharr)"], "lenovo-civerplay")
assign(["Mail-service (envío)","Mail-control / máscaras","Helper Honor / phone_ui",
        "gRPC sidecar CiverPlayRemote","Panel volumen / control remoto",
        "OmniRouter / OmniRoute (Lenovo)","OpenClaw (Lenovo)",
        "Vault credenciales (Lenovo)","Mesh-control agent (Lenovo)",
        "Mesh-exec / NATS / comms (Lenovo)","Descargas / Syncthing / UMS / Docker (Lenovo)",
        "Cloudflared túneles Lenovo (soberano+mail)"], "lenovo-servicios")
# AWS: resto (4 filas)

def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()

def discover_tools():
    tools = {}
    for g in GROUPS:
        cands = sorted(glob.glob(os.path.join(HOME, "workspace/custom-skills",
                                              f"plataformas-{g}", "check_*.py")))
        tools[g] = cands[0] if cands else None
    return tools

def run_tools(tools, reports, timeout):
    ran = {}
    for g, path in tools.items():
        if not path:
            ran[g] = {"tool": None, "estado": "🟠 tool aún no existe (agente del grupo en curso)"}
            continue
        out_file = os.path.join(reports, f"tool-output-{g}.txt")
        try:
            p = subprocess.run([sys.executable, path], capture_output=True,
                               text=True, timeout=timeout)
            txt = (p.stdout or "") + (("\n[stderr]\n" + p.stderr) if p.stderr else "")
            estado = f"exit {p.returncode}"
        except subprocess.TimeoutExpired as e:
            txt = (e.stdout or b"").decode(errors="replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
            estado = f"🟡 timeout {timeout}s (salida parcial guardada)"
        with open(out_file, "w") as f: f.write(txt)
        ran[g] = {"tool": path, "estado": estado, "salida": out_file,
                  "bytes": len(txt)}
    return ran

def load_evidence(reports):
    """Texto de reportes 01-05 + salidas de tools, por grupo cuando se puede."""
    texts, files = {}, []
    for f in sorted(glob.glob(os.path.join(reports, "*"))):
        base = os.path.basename(f)
        if base.startswith("06-") or not os.path.isfile(f): continue
        if not re.search(r"\.(md|json|txt)$", base): continue
        try: txt = open(f, errors="replace").read()
        except Exception: continue
        files.append(base)
        m = re.match(r"0([1-5])-", base)
        g = GROUPS[int(m.group(1)) - 1] if m else None
        for gg in ([g] if g else GROUPS):
            texts.setdefault(gg, []).append((base, txt))
    return texts, files

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-tools", action="store_true",
                    help="ejecuta las 5 tools de grupo (sin flags de login)")
    ap.add_argument("--timeout", type=int, default=240)
    ap.add_argument("--reports", default=os.path.join(
        HOME, "workspace/.reports/verificacion-plataformas-2026-12-15"))
    ap.add_argument("--inventory", default=os.path.join(
        HOME, "workspace/kaggle-models-monorepo-hotfix/ops/inventory/plataformas.json"))
    ap.add_argument("--out-md"); ap.add_argument("--out-json")
    a = ap.parse_args()
    os.makedirs(a.reports, exist_ok=True)
    inv = json.load(open(a.inventory))
    items = inv.get("plataformas", inv) if isinstance(inv, dict) else inv
    tools = discover_tools()
    ran = run_tools(tools, a.reports, a.timeout) if a.run_tools else {
        g: {"tool": t, "estado": "no corrida (sin --run-tools)"} for g, t in tools.items()}
    texts, files = load_evidence(a.reports)
    rows = []
    for it in items:
        name = it.get("nombre") or it.get("plataforma") or it.get("name") or "?"
        group = GROUP_OF.get(name, "aws-cero")
        ev, cred = [], "no consta"
        ALIAS = {"Bridge perfiles post-login": "bridge perfiles",
                 "Inventario CiverPlay / tablero": "inventario tablero",
                 "Catálogo CiverPlay": "catalogo",
                 "Receptores inventario (anti-dup/salud/idioma/resolver-strm)": "receptores"}
        key = ALIAS.get(name, norm(name.split("(")[0].split("/")[0])[:28])
        for base, txt in texts.get(group, []):
            if key and key in norm(txt):
                ev.append(base)
                low = txt.lower()
                if "login_attempted\": true" in low or "login admin" in low or \
                   "credencial probada" in low or "login 1 intento" in low or \
                   "bearer (1 uso" in low:
                    cred = "sí (ver reporte del grupo)"
        rows.append(dict(plataforma=name, nodo=it.get("nodo"), grupo=group,
                         usuario=it.get("usuario"), evidencia=sorted(set(ev)),
                         credencial_probada=cred,
                         semaforo="🟢 con evidencia" if ev else "🟠 sin evidencia aún"))
    now = datetime.now(TZ).strftime("%Y-%m-%d %H:%M:%S MST") if TZ else datetime.now().isoformat()
    con = sum(1 for r in rows if r["evidencia"])
    result = dict(checked_at=now, total=len(rows), con_evidencia=con,
                  tools=ran, archivos_evidencia=files, filas=rows)
    md = [f"# Consolidado plataformas 39/39 — {now}", "",
          f"Evidencia localizada: **{con}/{len(rows)}** filas. "
          "Semáforo = presencia de evidencia del agente dueño; el veredicto "
          "vivo por plataforma vive en los reportes 01-05.", "",
          "| # | Plataforma | Nodo | Grupo | Usuario | Credencial probada | Evidencia | Semáforo |",
          "|---|---|---|---|---|---|---|---|"]
    for i, r in enumerate(rows, 1):
        md.append(f"| {i} | {r['plataforma']} | {r['nodo']} | {r['grupo']} | "
                  f"{r['usuario'] or '—'} | {r['credencial_probada']} | "
                  f"{', '.join(r['evidencia']) or '—'} | {r['semaforo']} |")
    md += ["", "## Tools de grupo", ""]
    for g in GROUPS:
        md.append(f"- plataformas-{g}: `{ran[g].get('tool') or '—'}` — {ran[g]['estado']}")
    out_md = a.out_md or os.path.join(a.reports, "06-consolidado-39.md")
    out_json = a.out_json or os.path.join(a.reports, "06-consolidado-39.json")
    open(out_md, "w").write("\n".join(md) + "\n")
    json.dump(result, open(out_json, "w"), indent=2, ensure_ascii=False)
    print(f"{now} evidencia {con}/{len(rows)} -> {out_md} , {out_json}")
    for g in GROUPS:
        print(f"  {g}: {ran[g].get('tool') or 'SIN TOOL'} [{ran[g]['estado']}]")

if __name__ == "__main__":
    main()
