---
name: auditoria-crons
description: "Auditar y desatorar crons: verificar runs en cola, corridas coalesced, watchdogs, reintentos y fallos consecutivos, clasificar cada job en MANTENER / LIMPIAR / REVISAR, y borrar solo con respaldo y evidencia. Nunca dejar un cron atorado sin registrar. Use cuando la cola de crons crece, un job no dispara o hay cientos de jobs sin revisar."
---

# Auditoría y desatoro de crons

## Objetivo

Saber exactamente qué crons existen, cuáles corren, cuáles están
atorados y cuáles sobran — y dejar constancia escrita de cada uno.
Ningún cron atorado queda sin registrar ni clasificar.

Evidencia base: auditoría de crons 2026-12-09 17:26 MST, informe
`~/workspace/.reports/auditoria-crons-2026-12-09.md`: 1.186 jobs
auditados en 8 lotes — 1.036 MANTENER, 18 LIMPIAR, 131 REVISAR.
1.053 de 1.186 jobs con cadencia de 1 minuto; cola de 1.166 runs,
20 corriendo; 437 jobs con ≥1 fallo consecutivo; 23 jobs nunca con
éxito. Frente `crons-monitoreo` activo (m1000 2026-12-10 00:27 MST).
Antecedente: el 2026-12-07 la cola llegó a 1.139 runs en espera /
1.185 jobs activos y el turno del chat principal quedó atorado
buscando en memoria sin responder — los handoffs de crons inundan el
turno si no se resumen.

## Cuándo usarla

- La cola de runs crece o hay corridas `scheduled_occurrence_coalesced`
  (el cron no corre porque la ocurrencia anterior sigue en cola).
- Un watchdog (por ejemplo `herder-watchdog-5min`) no corre: sus
  corridas 2026-12-07 22:05–22:35 fueron todas CANCELLED por
  coalescing y la última exitosa fue 22:00.
- Hay jobs con fallos consecutivos o que nunca tuvieron éxito.
- Se acerca una auditoría periódica de los ~1.000 jobs `m1000-*`
  (cada 1 minuto, creados 2026-12-07, informe
  `~/workspace/.reports/automatizaciones-1000-2026-12-07.md`).

## Pasos exactos

### 1. Inventariar sin cron.view por job

No abrir cada job con `cron.view`: con 1.186 jobs es inviable.
Leer la base de datos del scheduler y las definiciones en disco, en
lotes (la auditoría 2026-12-09 usó 8 lotes). Por lote, anotar por job:

- id / nombre del job
- cadencia (cada 1 min, cada 5 min, etc.)
- último estado: éxito, fallo, nunca corrido, coalesced
- fallos consecutivos
- última corrida exitosa (fecha y hora MST)

Herramientas: `cron.list` y lectura del historial de corridas del
scheduler. Si un job no aparece ni en la DB ni en disco, se anota
como huérfano, no se inventa su estado.

### 2. Medir la cola y el atraso

```bash
# Números que hay que sacar en cada auditoría:
# - runs en cola (en espera)
# - runs corriendo ahora
# - runs coalesced (cancelados por atraso) en la última hora
# - jobs con ≥1 fallo consecutivo
# - jobs que nunca tuvieron éxito
```

Referencia 2026-12-09 17:26 MST: cola 1.166 runs, 20 corriendo,
437 jobs con ≥1 fallo consecutivo, 23 nunca con éxito. Si la cola
lleva >5 min de atraso, un chequeo anti-atoro dentro de un cron de
5 min es inútil: se coalesce antes de arrancar (verificado
2026-12-07 22:40–22:45 MST). En ese caso el chequeo primario pasa a
un vigilante vivo fuera de la cola del scheduler.

### 3. Clasificar cada job

| Clase | Criterio |
|---|---|
| MANTENER | Corre, tiene éxito reciente, cadencia justificada |
| LIMPIAR | Duplicado, obsoleto, frente cerrado, o nunca con éxito sin dueño |
| REVISAR | Fallos consecutivos, coalesced frecuente, o sin éxito pero con frente en_curso |

Ejemplo verificado: 1.036 MANTENER / 18 LIMPIAR / 131 REVISAR
(2026-12-09). La clasificación va en el informe con el id de cada
job; un job sin clasificar es un job sin auditar.

### 4. Borrar solo con respaldo y evidencia

- Antes de borrar un job LIMPIAR: guardar su definición completa
  (id, cadencia, body/instrucciones) en el informe o en un archivo
  de respaldo en `~/workspace/.reports/`.
- Borrar de uno en uno o en lotes pequeños, verificando después de
  cada lote que el resto de jobs sigue disparando.
- Nunca borrar un job REVISAR sin haber intentado antes desatorarlo
  (paso 5) y sin anotar el motivo.

### 5. Desatorar un job atorado

- Verificar si el job está atorado de verdad: leer su último run
  (inicio, estado, salida). Un job "sin líneas nuevas" no es lo
  mismo que un job atorado: el frente puede estar esperando (ver
  skill `orchestrator-ops`: ping a los 20 min, escalar a los 60).
- Si el run sigue en ejecución más allá de su duración normal:
  anotar en el informe (job, desde cuándo, qué hacía) y avisar al
  dueño del frente. No matar el run sin evidencia de que destruye
  datos o bloquea la cola.
- Si el job falla siempre con la misma causa: cambiar de estrategia
  al segundo fallo con la misma causa, no al sexto (regla de
  orquestación). Registrar la causa y el intento.
- Si el job depende de otro sistema caído (por ejemplo fleet-4
  caído desde 2026-12-07 17:39 MST): se marca BLOQUEADO con la
  dependencia, no se reintenta en bucle.

### 6. Watchdogs: verificar que el vigilante vigila

- El `herder-watchdog-5min` se verifica por sus corridas reales en
  el historial del scheduler, no por su definición. Si sus
  corridas son CANCELLED `scheduled_occurrence_coalesced`, el
  watchdog NO corre aunque exista.
- El anti-atoro (nudge si el turno del principal lleva >5 min sin
  responder) vive dentro de ese watchdog como respaldo; el chequeo
  primario es un vigilante vivo fuera de la cola (detalle en
  `~/workspace/ops/anti-atoro/README.md`). Verificar ambos.

### 7. Escribir el informe

Informe en `~/workspace/.reports/auditoria-crons-<FECHA>.md` con:

- Fecha y hora MST de la auditoría.
- Totales: jobs auditados, MANTENER / LIMPIAR / REVISAR, cola,
  corriendo, coalesced, fallos consecutivos, nunca con éxito.
- Lista de jobs LIMPIAR borrados (con respaldo de su definición).
- Lista de jobs REVISAR con motivo y siguiente paso.
- Jobs atorados sin resolver, con dueño y desde cuándo.

## Qué NO hacer

- **Nunca** auditar job por job con `cron.view`: con 1.186 jobs no
  termina nunca; usar la DB del scheduler + definiciones en disco,
  por lotes.
- **Nunca** borrar un job sin guardar antes su definición completa.
- **Nunca** dejar un cron atorado sin registrar: si no se puede
  desatorar, queda en el informe como REVISAR/BLOQUEADO con dueño
  y fecha.
- **Nunca** matar un run en curso solo porque tarda: solo se para
  algo en curso si seguir corriendo destruye datos.
- **Nunca** reintentar en bucle un job que falla por una dependencia
  caída: se marca BLOQUEADO y se espera a la dependencia.
- **Nunca** confiar en que un watchdog corre por existir: se
  verifica por sus corridas reales en el historial.
- **Nunca** procesar los handoffs de crons uno por uno dentro de un
  turno que debe responder a Rubén: se resumen.
- **Nunca** crear un cron nuevo para vigilar crons sin revisar
  primero si el watchdog existente ya lo cubre.

## Evidencia esperada

- Informe `~/workspace/.reports/auditoria-crons-<FECHA>.md` con los
  totales y las tres listas (MANTENER / LIMPIAR / REVISAR).
- Respaldo de la definición de cada job borrado.
- Verificación posterior: la cola baja o se mantiene estable y los
  jobs MANTENER siguen disparando con éxito.
- Jobs atorados sin resolver: registrados con dueño, desde cuándo y
  siguiente paso — nunca en silencio.
