---
name: cosecha-c1-c11
description: "Harvest the conversations of containers c1–c11 (Muse sessions): fresh twin-state, send to the exact thread, real streaming, session/OTP handling, and KillMode — never restart muse-ctl if it would kill the live Chromes. Use when reading, capturing or messaging any c1–c11 container."
---

# Cosecha c1–c11

## Objetivo

Leer las conversaciones de los 11 contenedores Muse (c1–c11) como
las tiene el agente, al milisegundo, aunque no se abra el contenedor
en días/meses; enviar cada mensaje al hilo exacto; y capturar las
sesiones sin matar nunca los Chromes vivos.

Origen: inventario de agentes y acciones 2026-12-10 01:07 MST
(`~/workspace/.reports/inventario-agentes-acciones-2026-12-10.md`,
patrón 4). Ninguna skill existente cubría este patrón.

## Cuándo usarla

- Cosechar hilos/mensajes de c1–c11 (twin-state, panel, sesiones).
- Enviar un mensaje a un hilo concreto de un contenedor.
- Capturar/exportar las 11 sesiones (respaldo, rehidratación).
- Decidir si se puede reiniciar `muse-ctl` o el panel (ver KillMode).
- Diagnosticar un contenedor wedged o con sesión caída (c4/c5 OTP,
  c7 wedged, c1 logged_out).

## Conceptos

- **Twin-state:** copia espejo del estado de cada contenedor
  (hilos, mensajes, frescura). El panel lo sirve desde caché:
  render instantáneo desde caché + indicador "N mensajes nuevos
  cargando" + streaming en vivo. Nunca pantalla vacía de
  "Cargando historial...".
- **Cosecha:** lectura en segundo plano de los 11 contenedores,
  siempre corriendo; si hace falta, en otro servidor.
- **Hilo exacto:** cada hilo tiene su sección para escribir; el
  mensaje se envía a ese hilo exactamente, nunca a main ni a otro.
- **KillMode:** modo de terminación de `muse-ctl`. Si los Chromes
  vivos son hijos del servicio, reiniciarlo los mata.

## Reglas duras

1. **Tiempo real verdadero:** el panel muestra cada conversación
   como la tiene el agente, al milisegundo. Render instantáneo
   desde caché + streaming en vivo.
2. **NUNCA reiniciar `muse-ctl` si mataría los Chromes vivos.**
   Condición doble antes de cualquier reinicio: (1) captura de las
   11 sesiones verificada y (2) verificación KillMode/árbol de
   procesos que pruebe que los Chromes vivos sobreviven. Si alguna
   falla, NO se reinicia.
3. **A GitHub solo historia portable** (mensajes/hilos), nunca
   cookies/tokens en claro; lo sensible solo a S3/bóveda cifrado
   (`.age`).
4. **Nunca parar lo que corre:** la cosecha corre siempre en
   segundo plano para los 11.
5. **Automatización con control manual:** todo lo automatizado
   existe también como control manual en el perfil/Configuración
   del contenedor (disparar la acción, ver logs, configurar y
   DESACTIVAR la automatización). Preventivo + reactivo. El logging
   explica POR QUÉ sucede.

## Pasos exactos

### 1. Verificar frescura del twin-state

```bash
# Edad del twin-state por contenedor (ejemplo de rutas del panel):
ls -l --time-style=full-iso ~/workspace/<ruta-panel>/twin-state/c*-threads.json
# Un twin con >1 h sin actualizar mientras el contenedor tiene
# actividad es STALE: incidente c1 main atorado en "Cargando
# historial..." 5:41 PM con twin fresco pero c1-threads.json 13 h
# (orden tiempo-real, Rubén 2026-12-07 17:48 MST).
```

- Fresco = actualizado hace minutos. Si el panel sirve data más
  vieja que la fuente, es FAIL (el tablero sirvió data de 00:10:33
  a las 00:37 mientras Lenovo tenía data.json de 00:32:00,
  2026-12-10 — `~/MEMORY.md`).

### 2. Cosechar un contenedor

1. Leer el twin-state / export del contenedor (hilos + mensajes).
2. Comparar con la cosecha anterior: solo lo nuevo se procesa.
3. Anotar por contenedor: nº de hilos, nº de mensajes, último
   mensaje (hora MST), sesión (viva / logged_out / OTP).
4. Evidencia real: captura 11/11 sesiones verificada, 97 hilos /
   64.104 mensajes / 246 media validada 12/12, 2026-12-08 04:08 MST
   — informe `~/workspace/.reports/captura-sesiones-c7-2026-12-08.md`.
   Cosechas m1000-c2/c3/c4/c9/c10, 2026-12-09 00:33–03:24 MST
   (`~/memory/2026-12-09.md`). Cambio detectado por cosecha:
   m1000-c1-sesion CAMBIO: c1 logged_out, 2026-12-10 00:59 MST.

### 3. Enviar al hilo exacto

1. Identificar el hilo por su id real (nunca adivinar el id).
2. Escribir en la sección de ese hilo; verificar que el mensaje
   quedó en ese hilo y no en main ni en otro.
3. Verificación independiente del `result`: verificar el chat por
   captura UI o `conv.export` con id real antes de enviar; un
   `forwarded` no es confirmación de entrega en la UI; no
   re-enviar a ciegas.

### 4. Capturar las 11 sesiones (respaldo)

1. Exportar por contenedor: hilos + mensajes + media (texto puro,
   sin secretos). 11 zips por contenedor SÍ caben en GitHub
   (16,2 MB total, mayor c3 9,6 MB); zip de flota (77,9 MB) NO
   recomendado; nunca `.age` en GitHub.
2. Verificar la captura: conteo de hilos/mensajes por contenedor,
   7 golden, copia en fleet-5.
3. Guardar copia en S3/bóveda cifrado si lleva material sensible
   (nunca cookies/tokens en claro en GitHub).
4. Registrar: informe en `~/workspace/.reports/` con fecha MST.

### 5. KillMode: decidir si se puede reiniciar muse-ctl

```bash
# Árbol de procesos: ¿los Chromes vivos son hijos de muse-ctl?
ps -ef --forest | grep -E 'muse-ctl|chrome' | head -n 40
systemctl show muse-ctl.service -p MainPID,ControlGroup 2>/dev/null
# Si los Chromes cuelgan de bun <PID> en /system.slice/muse-ctl.service,
# reiniciar los mata: NO REINICIAR.
```

- Veredicto real 2026-12-08 04:08 MST (agente `64364088`):
  NO reiniciar muse-ctl. Condición doble solo a medias:
  (1) captura SÍ verificada 11/11, 7 golden, copia fleet-5,
  exportación fresca 97 hilos / 64.104 mensajes / 246 media
  validada 12/12; (2) KillMode=control-group prueba lo contrario:
  restart mataría los 9 Chrome vivos, hijos de bun 3074735 en
  `/system.slice/muse-ctl.service`, 118 procesos; c4/c5 sin Chrome.
  Nada reiniciado, nada parado, c4/c5 ni OTP tocados.
- c7 queda wedged pero ya no es ciego (el monitor reporta FALLO en:
  c3, c4, c5, c7; la plataforma lo ve por gemelo CDP).
- Correcciones repo-only 1-2 del diagnóstico c7 aplicadas y
  pusheadas 2026-12-08 03:39 MST (commit `065d07c6d`, rama
  `feature/otp-tool-c6-c10`, recibo verificado).

### 6. Contenedor con sesión caída (OTP / logged_out)

- c4/c5: sin Chrome, sesión OTP. No tocar OTP a ciegas; verificar
  estado por gemelo CDP / monitor antes de actuar.
- c1 logged_out (2026-12-10 00:59 MST): reportar el cambio con
  hora y evidencia de la cosecha; el re-login lo hace el dueño o
  el frente de sesiones, nunca por un atajo no verificado.

## Qué NO hacer

- No reiniciar `muse-ctl`, el panel-server ni el gateway sin la
  condición doble verificada (captura 11/11 + KillMode que pruebe
  supervivencia de los Chromes).
- No enviar un mensaje a main ni a otro hilo: siempre al hilo exacto.
- No dar un envío por entregado con solo `forwarded` o `result`:
  verificar por captura UI o `conv.export` con id real.
- No subir cookies/tokens en claro a GitHub; lo sensible solo a
  S3/bóveda cifrado (`.age`).
- No afirmar que un contenedor está bien por el heartbeat: verificar
  frescura del twin-state y última actividad real.
- No parar la cosecha en segundo plano.
- No copiar valores de credenciales en informes ni logs.

## Evidencia esperada

Tabla por contenedor, con hora MST:

| Cont. | Sesión | Hilos | Mensajes | Últ. mensaje | Twin fresco |
|---|---|---|---|---|---|
| c1 | logged_out | 12 | 8.431 | 00:59 | sí (4 min) |
| c3 | viva | 9 | 9.102 | 01:05 | sí (1 min) |
| c7 | wedged | … | … | … | no (13 h) |

- Para capturas: 11/11, hilos/mensajes/media por contenedor,
  verificación (golden, copia fleet-5).
- Para KillMode: veredicto + árbol de procesos citado + captura
  verificada (sí/no). Si es NO, no se reinicia y se reporta así.
