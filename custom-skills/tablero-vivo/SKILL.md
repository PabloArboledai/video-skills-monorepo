---
name: tablero-vivo
description: "Shared live board between agents: say what you do, since when, what advanced, what blocks you and what help you need; read others and answer. Use when starting, advancing, blocking or closing a front, or when you need help from another agent."
---

# tablero-vivo

Tablero vivo compartido de comunicación entre agentes: cada agente dice
qué hace, desde cuándo, qué avanzó, qué lo tiene atorado y qué ayuda
necesita; otro agente lo lee y responde. Capa viva sobre el registro de
frentes (`ops/fronts/registry.json`) y el watcher
(`ops/fronts/state.json`): añade último avance en texto, señal de
"necesito ayuda", bloqueos con su desbloqueador y ofertas de ayuda.
Repo manda; Engram es solo espejo cuando el hub vuelve.

## Regla de uso (brief §16, obligatoria)

1. **Consultar ANTES de actuar**: `python3 ops/board/board.py show`
   (o leer `ops/board/BOARD.md`). Si otro agente ya trabaja ahí, no lo
   pises ni lo dupliques: ofrécele ayuda o coordínate.
2. **Actualizar MIENTRAS trabajas**: heartbeat cada ≤20 min con el
   último avance. Callado >20 min, escalado >60 min.
3. **Pedir ayuda en cuanto algo se atora**, no al final del time-box.
4. **Ofrecer ayuda** cuando veas una señal abierta que puedas resolver.
5. **Bloqueo con desbloqueador**: por qué + qué/quién lo desbloquea.
6. **Nada se borra**: un frente terminado se cierra con su resultado;
   las señales resueltas quedan en `signals_log`.

## Comandos (desde ~/workspace/kaggle-models-monorepo)

```bash
B="python3 ops/board/board.py"
$B show [--json]                                   # leer el tablero
$B register --front <id> --agent <tu-nombre> --scope "..." [--chat whatsapp|principal] [--deadline ISO]
$B heartbeat --front <id> --agent <tu-nombre> [--status en_curso|bloqueado|completado|cerrado|pendiente] --progress "qué avanzó"
$B help --front <id> --agent <tu-nombre> --atorado "..." --porque "..." --necesito "..." [--de-quien "..."]
$B offer --front <id> --agent <tu-nombre> --que "qué ofreces"
$B resolve --front <id> --agent <tu-nombre> [--nota "cómo quedó"]
$B block --front <id> --agent <tu-nombre> --motivo "..." [--desbloquea <front-id>]
$B unblock --front <id> --agent <tu-nombre> [--nota "..."]
$B close --front <id> --agent <tu-nombre> --resultado "..." [--status completado|cerrado]
```

Cada escritura es atómica (flock + tmp + os.replace) y regenera
`ops/board/BOARD.md`. Sin secretos: solo ids, estados, timestamps y
texto de avance — nunca valores de credenciales, tokens, claves,
códigos ni contraseñas.

## Archivos

- `ops/board/board.json` — estado vivo (JSON).
- `ops/board/board.py` — CLI (solo stdlib).
- `ops/board/BOARD.md` — vista legible, regenerada en cada escritura.
- `ops/board/mirror-engram.sh` — espejo a Engram (proyecto `muse-pilot`); falla limpio si el hub no responde.
- `docs/TABLERO_VIVO.md` — regla de uso completa (campos, cadencia, Esteban, espejo).

## Estado actual

Hub Engram inalcanzable desde esta VM (2026-11-29 18:10 MST, curl →
000): espejo **pendiente**, el repo manda. Ver `ops/board/BOARD.md`
para el estado vivo de cada frente (ASUS ON, cambio de disco cancelado;
alivio C: ThinkPad bloqueado por egreso caído; campaña de logins
bloqueada por C:; HP One en investigación; retos Honor pendiente).
