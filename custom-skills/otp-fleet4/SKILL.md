---
name: otp-fleet4
description: "Re-trigger + submit + verificación de OTP de contenedores Muse en fleet-4 en un solo comando, con medición de tiempos. Use when Rubén pasa correos o códigos OTP para contenedores c1–c10 y hay que pedir los códigos frescos, meterlos y dejar los contenedores logueados y persistidos, cada vez más rápido."
---

# OTP Fleet-4

Herramienta de un solo comando para el ciclo completo de login OTP de los
contenedores Muse en fleet-4 (muse-ctl :18779 v1.3.0-linux.3). Fuente de verdad:
`ops/containers-fleet4/otp-fleet4.cjs` + `otp-fleet4.sh` en el repo (rama
`feature/otp-tool-c6-c10`, luego hotfix/omniroute-live). fleet-4 lo consume
desde el repo en cada corrida; la copia estable en
`/var/lib/muse-ctl/otp-tool/otp-fleet4.cjs` es solo un espejo.

## Comandos (desde el worktree hotfix)

```bash
# Meter los códigos que Rubén pasa en el chat — VÍA RÁPIDA (L570, canónica):
# un solo salto SSH, CDP directo, envío <5 s (sin POST /otp ni /login-state).
# Por archivo (canónico) o por stdin (el bug del heredoc ya está corregido):
ops/containers-fleet4/otp-fleet4.sh submit-fast --codes-file codes.json
echo '{"c9":"123456","c10":"654321"}' | ops/containers-fleet4/otp-fleet4.sh submit-fast

# Vía clásica (API): solo si hace falta el camino del servidor. NO baja de ~37 s
# (el POST /otp pollea 30 s en el servidor) + 4 s de /login-state por contenedor.
ops/containers-fleet4/otp-fleet4.sh submit --codes-file codes.json

# Pedir códigos frescos (re-trigger) para los contenedores dados:
ops/containers-fleet4/otp-fleet4.sh retrigger --emails 'c6=a@b.com,c7=b@c.com'
ops/containers-fleet4/otp-fleet4.sh retrigger --emails-file emails-c6-c10.json

# Estado de todos los contenedores (sin pedir códigos):
ops/containers-fleet4/otp-fleet4.sh status
ops/containers-fleet4/otp-fleet4.sh dry-run   # solo sondas, mide el overhead de la herramienta

# Instalar la copia estable en fleet-4:
ops/containers-fleet4/otp-fleet4.sh install
```

## Reglas duras

- **L551: ningún agente lee códigos OTP de ninguna bandeja.** Rubén los lee de
  sus Gmails y los pasa en el chat. La herramienta solo los recibe por stdin o
  archivo temporal, nunca los imprime y el archivo de params se borra en fleet-4
  al final de la corrida (y el temporal local se destruye con `shred`).
- El token de muse-ctl vive en `/var/lib/muse-ctl/token.txt` (600) y se lee
  solo en memoria dentro del script; nunca se imprime ni se guarda.
- Contenedores c4/c5: la API da 403 (`BLOCKED_SEND_CONTAINERS=[4,5]`); usan el
  camino CDP directo. c1–c3 y c6–c10 usan la API.
- La pantalla OTP es de **UNA sola caja** (el código completo en ella).
- Prueba canónica de login en fleet-4: `GET /login-state` = `logged_in` +
  `hasComposer` **y** CDP `hasComposer: true`, `hasOtp: false`.
  `session_state.json` NO existe aquí (el servidor solo lo lee, nunca lo escribe)
  y NO es prueba canónica.
- Nunca tocar c1–c5 cuando se trabaja c6–c10, nunca reiniciar muse-ctl,
  nunca tocar nada de CiverCode. Ruta: esta VM → mux HP One → fleet-4
  (el directo por Tailscale da `Operation not permitted`; no matar el master mux).

## Cómo funciona (lecciones del re-trigger c1–c5, 2026-12-06)

1. Header `X-Muse-Ctl-Token` (NO `Authorization: Bearer`).
2. Subir el script y correrlo en llamadas SSH **separadas** (stdin de un solo uso);
   la redirección `<` va **fuera** de las comillas SSH.
3. Re-trigger y submit en **paralelo** (antes secuencial: 91,8 s solo de envío).
   Pre-chequeo de estado: si ya está `logged_in`, no se pide código.
4. Submit API: **un solo** `POST /otp`. Si devuelve 502 `sesion-no-verificada`
   con `hasComposer: true`, la sesión está activa: verificar por `/login-state`
   y persistir; NO re-postear el código (el reintento viejo costaba ~37 s + 10 s).
   `codigo-incorrecto` o `failed` = código malo: pedir otro, no reintentar.
5. Submit CDP: poll hasta `hasComposer && !hasOtp` (30 s), **sin romper** en el
   estado intermedio `!hasOtp && !hasComposer` (bug viejo que reportaba
   `verified: false` con el login ya hecho).
6. Persistencia: réplica exacta de `muse-ctl-server.js:1405+1408`
   (`accounts.json` → `active` + `lastVerifiedAt`; manifiesto → `sessionActive`,
   `AUTHENTICATED`, `authenticatedAt`), con copias `.bak-20261206-otp`.
7. Códigos por edad: el submit procesa primero los más viejos (el llamador
   ordena el params por edad descendente).

## submit-fast — el envío en <5 s (L570, 2026-12-06 23:00Z, medido)

Orden de Rubén 15:48 MST Dec 6: no pasa los códigos de c9/c10 hasta que el
envío mida <5 s en un solo comando oneshot. **Corrección importante:** el
12,2 s de v1.2 era el gate de **re-trigger** de 1 contenedor, NO el submit.
El submit por API mide ~37–38 s (POST /otp: el servidor pollea 30 s por
`threadCount>=1`, que nunca se cumple — leído en `muse-ctl-server.js:1396–1428`
— y devuelve 502) + ~4 s de `/login-state` por contenedor + overhead del
wrapper (2 saltos SSH + linger de node, medido 9,8–22,1 s). **Por API es
imposible bajar de ~37 s; el <5 s exige bypassear el servidor.**

`submit-fast` (canónico desde L570) hace exactamente eso, en UN solo salto SSH:
params por stdin (sin archivo remoto), CDP directo en paralelo (sin token, sin
API), fill+click del código, poll de 200 ms hasta composer, persistencia
inmediata. El script registra `tSentMs` (tras fill+click) y `tComposerMs`
(composer presente) por separado: el gate mide el **envío**.

Medido 2026-12-06 23:01Z (código dummy en c7/c11 ya logueados — el POST no
se ejercita, pero sí todo el transporte + CDP + persistencia):
**submit-fast: 1,8 / 2,5 / 2,1 / 2,2 / 3,2 s (min/mediana/max de 5 corridas,
mediana 2,2 s)**; por stdin 2,0 s; en paralelo c7+c11 2,3 s (max, no suma).
Trabajo remoto: 67–147 ms (CDP open 80–154 ms + evals 2–14 ms). El resto es
SSH (master cálido ~1,0 s; frío ~2,0 s). El fill en caja viva no se pudo medir
sin código real (quemaría un intento en c9/c10): acotado a ~15 ms por las
mediciones de eval en las pantallas reales de c9/c10 (1 caja, hasOtp:true).
**Proyección real: t_sent ~2,0–3,4 s (<5 s con margen).** La confirmación de
sesión (t_composer) depende de que Muse establezca la sesión tras el clic
(estimación 1–5 s, sin medir con código real): si aparece en ≤~1,5–3 s, el
comando completo queda <5 s; si tarda más, el envío igual ocurrió a ~2–3 s y
el log lo prueba con timestamps. La confirmación canónica por API
(`/login-state`, 4 s) se hace después, en un comando aparte.

Dos bugs corregidos en la misma pasada (medidos, no supuestos):
- **Linger de node (~10 s):** el WebSocket CDP deja handles vivos y node
  tardaba ~11 s en salir solo (wall 11,1 s con 0,28 s de trabajo). Ahora
  `process.exit(0)` explícito tras drenar 100 ms — aplica a todos los comandos
  (explica gran parte del overhead 17,8 s del wrapper clásico medido antes).
- **stdin roto:** `echo '{...}' | otp-fleet4.sh submit` daba JSONDecodeError
  porque el heredoc `<<'PYEOF'` de `build_params` ocupaba el stdin. Ahora el
  stdin se vuelca primero a un temporal 600 y python lee el archivo.
  (El `.cjs` lee stdin por eventos con timeout de 10 s; `readFileSync(0)` daba
  `EAGAIN` por carrera — corregido tras verlo fallar 2 veces seguidas.)
- Master persistente HP One → fleet-4 (`ControlPersist=3600`, solo en la ruta
  `submit-fast`): salto cálido ~1,0 s vs frío ~2,0 s; si el socket queda
  rancio el wrapper reintenta 1 vez sin ControlPath (rc=255).

## Metas de tiempo (L568, medidas por versión, no estimadas)

Desde que Rubén pasa los 5 correos hasta que los 5 códigos quedan pedidos:
primero **<60 s**, luego **<30 s**, luego **<15 s**, al final **~1 s**.
Baseline a batir: 313,7 s hasta el último código (91,8 s de trabajo de envío);
total re-trigger+submit c1–c5: 1329 s. Cada corrida imprime su tabla de tiempos;
el benchmark medido vive en `ops/containers-fleet4/otp-tool-benchmark-2026-12-06.md`.

**L570 (2026-12-06 23:00Z): el envío de códigos ya mide <5 s** con
`submit-fast` (mediana 2,2 s, max 3,2 s en 5 corridas, ver § submit-fast).
Corrección al gate L569: el 12,2 s de v1.2 era re-trigger, no submit; el submit
por API nunca bajó de ~37 s. El ~1 s final sigue imposible como re-trigger
(depende del correo de Muse); como submit de códigos ya en mano, el piso es el
salto SSH (~1,0 s cálido) + CDP (~0,2 s) + establecimiento de sesión en Muse.

**Veredicto T3 (2026-12-06 22:16Z, medido):** la hipótesis del panel queda
**REFUTADA** — el selector de hilos está obsoleto (`button[aria-label="Más
acciones del hilo"]` da 0 botones; el botón de abrir el panel no existe en la
UI actual), `threadCount` es siempre 0 y el poll de 30 s de `/otp` no puede
resolverse nunca: cada intento quema los 30 s y termina en 502 aunque la sesión
ya esté establecida. El arreglo es de servidor (verificar solo composer).
**~1 s es IMPOSIBLE como re-trigger** (5 envíos de correo + transición de
pantalla; cota física de segundos); solo alcanzable como submit de códigos ya
en mano, con todo pre-calentado, por CDP directo en paralelo — la métrica hay
que redefinirla o pre-pedir los códigos. Detalle en
`ops/containers-fleet4/bottleneck-otp-2026-12-06.md`.
**L570 lo confirma y lo resuelve por el lado del cliente:** `submit-fast`
(CDP directo, § submit-fast) deja el envío en ~2,2 s de mediana sin tocar el
servidor. Queda pendiente la confirmación con código real (t_composer).

## Archivos

- `ops/containers-fleet4/otp-fleet4.cjs` — script consolidado (corre en fleet-4).
- `ops/containers-fleet4/otp-fleet4.sh` — wrapper de un solo comando (esta VM).
- `ops/containers-fleet4/retrigger-timing-2026-12-06.md` — informe del ciclo c1–c5.
- `ops/containers-fleet4/commands-otp-retrigger-2026-12-06.md` — log de 40 comandos.
- `ops/containers-fleet4/clone-informe-2026-12-06.md` — cómo se clonaron c1–c5.
- `ops/containers-fleet4/otp-tool-benchmark-2026-12-06.md` — benchmark medido por versión.
- `ops/containers-fleet4/readiness-c6-c10-2026-12-06.md` — readiness c6–c10.
- `ops/containers-fleet4/bottleneck-otp-2026-12-06.md` — cuellos de botella medidos.
