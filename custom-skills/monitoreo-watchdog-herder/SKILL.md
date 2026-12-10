---
name: monitoreo-watchdog-herder
description: "Monitor, watchdog and herd agents: light checks every 1–5 minutes (alive, silence, freshness, errors), herder relief cycles, reanimate silent agents with what was already achieved, never stop what is already running. Use when watching fronts, containers, services or agents over time."
---

# Monitoreo / watchdog / herder / reanimar

## Objetivo

Que ningún agente, frente, contenedor o servicio se calle sin que
nadie lo note: chequeo ligero y frecuente, herder que releva, y
reanimación del que calla con lo ya logrado — sin parar jamás lo que
ya está corriendo.

Origen: inventario de agentes y acciones 2026-12-10 01:07 MST
(`~/workspace/.reports/inventario-agentes-acciones-2026-12-10.md`,
patrón 3). La skill `orchestrator-ops` cubre registro de frentes,
locks y health-checks, pero NO el watchdog, el herder ni la
reanimación; esta skill cubre esa parte.

## Cuándo usarla

- Vigilar frentes, agentes, contenedores c1–c11, servicios y crons.
- Montar un watchdog nuevo (por plataforma, por frente, por servicio).
- Relevar o reanimar a un agente que lleva callado o atorado.
- Auditar si el monitoreo actual está al día (frescura de heartbeats).

## Cadencias (órdenes de Rubén)

| Chequeo | Cada | Umbral de acción |
|---|---|---|
| Heartbeat / actividad del agente | ≤5 min | Sin línea nueva >5 min: preguntar qué hace |
| Monitoreo de agentes (orden 01:13 MST Dec 10) | **3 min** | >3 min callado: preguntar en el momento; nunca esperar el reporte de 30 min |
| Relay de líneas nuevas (todos los frentes) | 5 min | Frente sin líneas >10 min: marcarlo |
| STALE (frente sin actividad real) | — | >15 min sin avance: STALE, reanimar o relevar |
| Escalado por silencio | — | Silencio real verificado >60 min (`last_activity` en vivo, no heartbeat) |
| Sonda de salud por plataforma (Novita, nscale, Serper, etc.) | 30 min | Sin piloto si hay bloqueo |

- Orden Rubén 01:13 MST Dec 10: "No esperes nunca que reporten
  cada 30 minutos" + "Tiene que ser cada 3 minutos". Regla
  permanente: revisar a cada agente cada 3 min (actividad +
  evidencia en archivos/DB) y preguntarle en el momento si lleva
  >3 min callado.
- Orden Rubén 00:23 MST Dec 7: reporte cada 5 min como máximo;
  el relay cada 5 min retransmite líneas nuevas y marca frentes
  sin líneas en >10 min.

## Pasos exactos

### 1. Qué vigilar (checklist por objetivo)

Por cada frente/agente/servicio, anotar:

- **Vivo:** proceso/PID, puerto escuchando, última línea de log.
- **Silencio:** minutos desde la última línea nueva (no desde el
  heartbeat).
- **Frescura:** edad del dato que sirve (twin-state, data.json,
  contador). Dato viejo = FAIL aunque el proceso esté vivo.
- **Errores:** últimas líneas ERROR/FAIL del log.
- **Bloqueo:** qué lo tiene parado (captcha, cuota, RAM, malla caída).

### 2. Chequeo ligero (nunca pesado)

```bash
# Proceso vivo y su edad:
ps -o pid,etime,cmd -p <PID> 2>/dev/null || echo "MUERTO"
# Puerto escuchando:
ss -ltnp | grep -E ':<puerto>\b' || echo "PUERTO CERRADO"
# Frescura del dato (ejemplo: data.json):
stat -c '%y %s' ~/workspace/<ruta>/data.json
# Última actividad real (log):
tail -n 5 <ruta-del-log>
```

- El chequeo es ligero: no re-ejecuta el trabajo del agente, solo
  lee estado. Un watchdog pesado es peor que no tenerlo (la cola de
  1.139 runs en espera / 1.185 jobs activos de Dec 7 atascó el turno
  principal — ver Anti-atoro en `~/AGENTS.md`).

### 3. Clasificar el estado

- **VIVO:** proceso + puerto + dato fresco + líneas recientes.
- **CALLADO:** vivo pero sin línea nueva >3–5 min → preguntar qué
  hace (ping de estado). No asumir que está muerto.
- **STALE:** >15 min sin avance real → reanimar (paso 4) o relevar.
- **MUERTO:** proceso ausente o puerto cerrado → relevo en caliente
  (paso 5).
- **ATORADO:** proceso vivo pero sin avance y con el mismo error
  repetido → reorientar con lo ya logrado, nunca reiniciar a ciegas.

### 4. Reanimar (sin parar lo que corre)

1. Leer lo último que hizo el agente (informe, log, DB, commit).
2. Resumirle lo ya logrado: qué está hecho, qué falta, qué bloquea.
3. Darle el siguiente paso concreto, no "sigue".
4. Si no responde al ping en 20 min, ping de nuevo; a los 60 min,
   escalar o relevar.
5. **Nunca parar, reiniciar ni pivotar lo que corre.** El método
   nuevo se aplica SOLO a lo pendiente, nunca a lo en curso o
   terminado. Solo se para algo en curso si seguir corriendo
   destruye datos, y se documenta por qué.

Evidencia real: agente c2 Estebitan RECUPERADO 2026-12-10 00:44 MST
tras ~19 h muerto (`~/memory/2026-12-10.md` l.326). Herder ciclos
377→378, 2026-12-09 03:16 MST (`~/memory/2026-12-09.md`).

### 5. Relevo en caliente

- El relevo toma el mismo mapa y el mismo estado (brief, registro,
  último informe, archivos en `~/workspace/`).
- Un agente que retoma algo a medias: relee todo su contexto,
  verifica si otro agente ya lo terminó (si lo terminó, lo registra
  y cierra, NO lo rehace), verifica si lo dejado está roto o a
  medias, y completa las verificaciones E2E antes de darlo por
  terminado.
- Un agente = un frente; tarea nueva = agente nuevo; nunca
  interrumpir ni redirigir a un agente que trabaja.

### 6. Anti-atoro (turno del principal)

- Responder primero, buscar después: ante un mensaje de Rubén,
  responder en corto en <2 min aunque la verificación siga
  pendiente; nunca bloquear la respuesta por una búsqueda en memoria
  ni por un subagente (límite 2 min por búsqueda).
- Detalle y reversión: `~/workspace/ops/anti-atoro/README.md`.

### 7. Registrar

- Cada ciclo deja una línea con timestamp: qué se revisó, estado,
  acción tomada. Log en `~/workspace/.reports/` o en el log del
  watcher, nunca en `/tmp`.
- El relay cada 5 min retransmite líneas nuevas de todos los frentes
  y marca frentes sin líneas en >10 min.

## Qué NO hacer

- No parar, reiniciar ni pivotar lo que ya corre para "arreglarlo"
  (salvo que seguir destruya datos).
- No asumir que un agente está muerto por no reportar: verificar
  `last_activity` en vivo; el silencio se mide en actividad real,
  no en heartbeat.
- No montar un watchdog pesado que inunde la cola (1.000 jobs cada
  minuto ya saturaron el scheduler el 2026-12-07: corridas
  CANCELLED por `scheduled_occurrence_coalesced`).
- No reanimar a ciegas: siempre con el resumen de lo ya logrado.
- No relevar sin pasar el estado completo (brief + último informe).
- No reportar trabajo ajeno como propio: el informe del watchdog
  cita quién, en qué chat, cuándo y con qué evidencia
  (ver `orchestrator-ops` y el scope-check antes de reportar).
- No copiar valores de credenciales en informes ni logs.

## Evidencia esperada

Tabla por ciclo, con hora MST:

| Objetivo | Estado | Últ. actividad | Edad del dato | Acción |
|---|---|---|---|---|
| agente X | VIVO | 01:12 (hace 1 min) | 2 min | ninguna |
| frente Y | CALLADO 6 min | 01:07 | 6 min | ping enviado 01:13 |
| servicio Z | STALE 22 min | 00:51 | 25 min | reanimación con resumen |

Evidencia real de escala: 1.039 jobs `m1000-*` cada 1 min,
2026-12-07 (`~/workspace/.reports/automatizaciones-1000-2026-12-07.md`);
auditoría de crons 2026-12-09 17:26 MST: 1.186 jobs, 1.036 mantener,
18 limpiar, 131 revisar
(`~/workspace/.reports/auditoria-crons-2026-12-09.md`).
