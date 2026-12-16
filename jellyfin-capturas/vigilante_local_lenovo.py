#!/usr/bin/env python3
"""Vigilante LOCAL de Lenovo: prueba pelicula por pelicula sin agentes ni VM.

Corre en la propia Lenovo (D:\\civerplay-prueba-reproduccion), lanzado por
tarea programada de Windows al iniciar sesion y con relanzamiento si muere.
Lee RAM libre local, respeta GATE_RAM >= 1.85 GB en 2 lecturas seguidas,
respeta el lock unico del probador (probador.lock, 1/1: jamas duplica),
lanza lote15 p3 sin-ui via ambas y registra todo en D: (resultados,
capturas y cola de reparacion los escribe el propio probador).

Control manual:
  Disparar ahora : schtasks /Run /TN CiverPlay-PruebaReproduccion-Vigilante
  Ver log        : D:\\civerplay-prueba-reproduccion\\logs\\vigilante-local.log
  Estado         : D:\\civerplay-prueba-reproduccion\\estado-autonomia.json
  Configurar gate: editar config-autonomia.json (gate_ram_gb) y reiniciar tarea
  Desactivar     : schtasks /Change /TN CiverPlay-PruebaReproduccion-Vigilante /DISABLE
  Desinstalar    : schtasks /Delete /TN CiverPlay-PruebaReproduccion-Vigilante /F
                   y borrar D:\\civerplay-prueba-reproduccion\\autonomia\\
"""
import argparse, ctypes, json, os, subprocess, sys, time
from datetime import datetime

BASE = r"D:\civerplay-prueba-reproduccion"
CODIGO = os.path.join(BASE, "codigo")
LOGDIR = os.path.join(BASE, "logs")
LOG = os.path.join(LOGDIR, "vigilante-local.log")
ESTADO = os.path.join(BASE, "estado-autonomia.json")
CONFIG = os.path.join(BASE, "config-autonomia.json")
LOCK_PROBADOR = os.path.join(BASE, "probador.lock")
LOCK_VIGILANTE = os.path.join(BASE, "vigilante-local.lock")
PYTHON = r"C:\Python314\python.exe"
DEFECTO = {"gate_ram_gb": 1.85, "lecturas_buenas": 2, "cantidad": 15,
           "paralelo": 3, "espera_bajo_gate_s": 45, "espera_buena_s": 15,
           "log_max_bytes": 5_000_000}


def ahora():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def log(msg):
    os.makedirs(LOGDIR, exist_ok=True)
    try:
        if os.path.exists(LOG) and os.path.getsize(LOG) > DEFECTO["log_max_bytes"]:
            os.replace(LOG, LOG + ".1")
    except OSError:
        pass
    linea = f"{ahora()} {msg}"
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(linea + "\n")
    print(linea, flush=True)


def ram_libre_gb():
    class MS(ctypes.Structure):
        _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
    ms = MS(); ms.dwLength = ctypes.sizeof(MS)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(ms)):
        return None
    return round(ms.ullAvailPhys / 1e9, 2)


def config():
    cfg = dict(DEFECTO)
    try:
        with open(CONFIG, encoding="utf-8") as f:
            cfg.update(json.load(f))
    except (OSError, ValueError):
        pass
    return cfg


def pid_vivo(pid):
    try:
        out = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"],
                             capture_output=True, text=True, timeout=30).stdout
        # PID puede reusarse (p.ej. sshd): solo vivo si es python
        return str(pid) in out and "python" in out.lower()
    except Exception:
        return False


def lock_unico():
    """True si este proceso es el unico vigilante; lock rancio se retira."""
    if os.path.exists(LOCK_VIGILANTE):
        try:
            pid = int(open(LOCK_VIGILANTE).read().strip())
            if pid != os.getpid() and pid_vivo(pid):
                return False
            log(f"lock vigilante rancio pid={pid}: retirado")
        except (OSError, ValueError):
            pass
    with open(LOCK_VIGILANTE, "w") as f:
        f.write(str(os.getpid()))
    return True


def guardar_estado(datos):
    datos["actualizado"] = ahora()
    tmp = ESTADO + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
    os.replace(tmp, ESTADO)


def contar_filas(nombre):
    ruta = os.path.join(BASE, nombre)
    try:
        with open(ruta, "rb") as f:
            return sum(1 for _ in f)
    except OSError:
        return None


def lanzar_lote(cfg):
    cmd = [PYTHON, "-u", "prueba_reproduccion.py", "--lote",
           "--cantidad", str(cfg["cantidad"]), "--sin-ui", "--via", "ambas",
           "--paralelo", str(cfg["paralelo"]), "--salida", BASE]
    log("lanzando lote: " + " ".join(cmd))
    r = subprocess.run(cmd, cwd=CODIGO, capture_output=True, text=True,
                       errors="replace", timeout=1800)
    cola = (r.stdout or "")[-2000:] + (r.stderr or "")[-500:]
    log(f"lote rc={r.returncode} salida_cola={cola!r}")
    return r.returncode


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--una-vez", action="store_true", help="una lectura y salir")
    ap.add_argument("--sin-lanzar", action="store_true", help="nunca lanzar lote")
    args = ap.parse_args()
    if not lock_unico():
        log("otro vigilante local vivo: salgo sin duplicar")
        return 0
    cfg = config()
    log(f"vigilante local arranca pid={os.getpid()} gate={cfg['gate_ram_gb']}GB "
        f"x{cfg['lecturas_buenas']} lote={cfg['cantidad']} p{cfg['paralelo']}")
    buenas = 0; lotes = 0; filas = {}; filas_t = 0
    while True:
        cfg = config()
        ram = ram_libre_gb()
        lock = os.path.exists(LOCK_PROBADOR)
        log(f"RAM={ram} GB buenas={buenas} probador_lock={lock} lotes={lotes}")
        if lotes and time.time() - filas_t > 600:  # contar solo tras lote, cache 10 min
            filas = {"resultados_filas": contar_filas("resultados.jsonl"),
                     "cola_reparacion_filas": contar_filas("cola-reparacion.jsonl")}
            filas_t = time.time()
        guardar_estado({"pid": os.getpid(), "ram_libre_gb": ram,
                        "gate_ram_gb": cfg["gate_ram_gb"], "buenas": buenas,
                        "probador_lock": lock, "lotes_en_corrida": lotes, **filas})
        if args.una_vez:
            return 0
        if ram is not None and ram >= cfg["gate_ram_gb"] and not lock:
            buenas += 1
            if buenas >= cfg["lecturas_buenas"]:
                if args.sin_lanzar:
                    log("gate pasa pero --sin-lanzar: no lanzo")
                else:
                    try:
                        lanzar_lote(cfg); lotes += 1
                    except Exception as e:
                        log(f"error lanzando lote: {e!r}")
                buenas = 0
                time.sleep(10); continue
            time.sleep(cfg["espera_buena_s"]); continue
        buenas = 0
        time.sleep(cfg["espera_bajo_gate_s"])


if __name__ == "__main__":
    sys.exit(main())
