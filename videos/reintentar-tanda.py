#!/usr/bin/env python3
"""reintentar-tanda.py — espera desbloqueo IP y baja la tanda completa.

Uso: python reintentar-tanda.py salida.txt 21:id 22:id ...
Prueba el primer video cada 300 s (máx 36 intentos ~3 h); cuando pasa,
baja todos con pausa 6 s y escribe bloques base64 en salida.txt.
"""
import base64
import subprocess
import sys
import time

salida, pares = sys.argv[1], sys.argv[2:]
for intento in range(36):
    r = subprocess.run(
        [sys.executable, "/home/miguel/bajar-transcripciones-stdout.py",
         pares[0]], capture_output=True, text=True)
    print(time.strftime("%H:%M:%S"), "intento", intento,
          r.stdout.splitlines()[0] if r.stdout else r.stderr[:120],
          flush=True)
    if "ERROR" not in r.stdout:
        break
    time.sleep(300)
else:
    print("sin desbloqueo tras 36 intentos")
    raise SystemExit(1)
r = subprocess.run(
    [sys.executable, "/home/miguel/bajar-transcripciones-stdout.py"] + pares,
    capture_output=True, text=True)
open(salida, "w").write(r.stdout)
print("salida escrita", salida, len(r.stdout))
print("\n".join(l for l in r.stdout.splitlines() if l.startswith("===")))
