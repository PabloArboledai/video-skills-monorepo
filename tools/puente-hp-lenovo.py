#!/usr/bin/env python3
"""puente-hp-lenovo.py — sync incremental HP One -> Lenovo (sin rsync en
Windows): manifiesto local tamaño/mtime, scp solo nuevos/cambiados,
verificación sha256 en destino, escaneo Jellyfin si hubo cambios.
Sin borrado en destino. Reversión: quitar cron en HP One."""
import hashlib
import json
import os
import subprocess
import sys

BASE = os.path.expanduser("~/civerplay-puente")
MANIFIESTO = os.path.join(BASE, "manifiesto.json")
LOG = os.path.join(BASE, "puente.log")
PARES = [("/home/miguel/civerplay-arr/movies", "F:/Peliculas"),
         ("/home/miguel/civerplay-arr/series", "I:/Series")]
SSH = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10",
       "Usuario@192.168.1.86"]


def log(msg):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(msg + "\n")
    print(msg)


def sha256(ruta):
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


def main():
    os.makedirs(BASE, exist_ok=True)
    manifiesto = {}
    if os.path.exists(MANIFIESTO):
        manifiesto = json.load(open(MANIFIESTO, encoding="utf-8"))
    cambios = 0
    for src, dst in PARES:
        for raiz, _dirs, archivos in os.walk(src):
            for nombre in archivos:
                ruta = os.path.join(raiz, nombre)
                rel = os.path.relpath(ruta, src)
                st = os.stat(ruta)
                clave = f"{src}|{rel}"
                previo = manifiesto.get(clave)
                if previo and previo["size"] == st.st_size and \
                        previo["mtime"] == int(st.st_mtime):
                    continue
                destino_dir = dst + "/" + os.path.dirname(rel).replace(
                    os.sep, "/")
                subprocess.run(SSH + [f'python -X utf8 -c "import os;'
                                      f"os.makedirs(r'{destino_dir}',"
                                      f'exist_ok=True)"'],
                               check=True, capture_output=True)
                destino = f"Usuario@192.168.1.86:/{dst}/{rel.replace(os.sep, '/')}"
                subprocess.run(["scp", "-o", "BatchMode=yes",
                                "-o", "ConnectTimeout=10", ruta, destino],
                               check=True, capture_output=True)
                local_hash = sha256(ruta)
                remoto = subprocess.run(
                    SSH + [f'python -X utf8 -c "import hashlib;'
                           f"print(hashlib.sha256(open(r'{dst}/"
                           f"{rel.replace(os.sep, '/')}',"
                           f"'rb').read()).hexdigest())\""],
                    check=True, capture_output=True, text=True)
                remoto_hash = remoto.stdout.strip().splitlines()[-1]
                if remoto_hash != local_hash:
                    log(f"ERROR hash {rel}: local {local_hash} "
                        f"remoto {remoto_hash}")
                    return 1
                manifiesto[clave] = {"size": st.st_size,
                                     "mtime": int(st.st_mtime),
                                     "sha256": local_hash}
                cambios += 1
                log(f"sync OK {rel} {st.st_size} B sha256 verificado")
    json.dump(manifiesto, open(MANIFIESTO, "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    log(f"puente fin cambios={cambios}")
    if cambios:
        r = subprocess.run(
            SSH + ["python -X utf8 -c \"import sqlite3,urllib.request; "
                   "db=sqlite3.connect(r'D:\\civer_media\\data\\data\\"
                   "jellyfin.db'); t=db.execute('select AccessToken from "
                   "ApiKeys limit 1').fetchone()[0]; "
                   "req=urllib.request.Request("
                   "'http://127.0.0.1:8096/Library/Refresh',data=b'',"
                   "headers={'Authorization':'MediaBrowser Token=\\\"'"
                   "+t+'\\\"'},method='POST'); "
                   "print(urllib.request.urlopen(req,timeout=30).status)\""],
            capture_output=True, text=True)
        log(f"escaneo Jellyfin rc={r.returncode} "
            f"{(r.stdout or r.stderr).strip().splitlines()[-1:]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
