---
name: orchestrator-ops
description: "Coordinate agents and services without collisions: registry and heartbeats, one-writer-per-area locks with fencing tokens, turns and windows, and real health checks. Use when registering an agent, taking a lock, or checking who owns an area."
---

# Orchestrator Ops

## What this is

The ecosystem orchestrator (`ops/orchestrator/orch.py`, stdlib only, no dependencies):
several agents and services working in parallel without stepping on each other.

- **Registry + heartbeat**: each agent registers on start and writes
  `ops/orchestrator/heartbeats/<agent>.json` every ≤5 min; no heartbeat >15 min → STALE.
  `mark-stale` marks old registry entries STALE without deleting them; a new heartbeat clears it.
- **One writer per area**: atomic claim per file + real flock. Areas: `repo-git`,
  `kaggle-main`, `kaggle-testing`, `omniroute-live`, `openclaw-live`, `mail-masks`,
  `ainative`, `audit` (one audit at a time: the monitor reports a second audit as a
  coordination violation).
- **Turns and windows**: `ops/orchestrator/windows.json` says which window is open now.
- **Health + restart**: real check (`systemctl is-active` + HTTP to
  127.0.0.1:20128/18789/20130/20131/20132 + `kaggle quota`). Restarts ONLY if the
  service has been down ≥2 consecutive cycles, keep-alive did not recover it, the
  restart genuinely fixes it, and `--auto-restart` is passed. NEVER restarts a live
  service. Reuses `ops/doctor.py` only with `--doctor`.
- **Push rule**: this script NEVER pushes (no token). `commit` commits locally and
  leaves `ops/orchestrator/pending-push.json` for the parent agent to push.

## Commands

```bash
python3 ops/orchestrator/orch.py status [--json]
python3 ops/orchestrator/orch.py register --agent <nombre> --area <area> [--chat ...] [--note ...]
python3 ops/orchestrator/orch.py heartbeat --agent <nombre> [--area ...] [--chat ...] [--note ...]
python3 ops/orchestrator/orch.py mark-stale [--json]
python3 ops/orchestrator/orch.py lock <area> --agent <nombre> [--ttl 1800]
python3 ops/orchestrator/orch.py lock <area> --agent <nombre> --hold 300
python3 ops/orchestrator/orch.py unlock <area> --agent <nombre> [--force]
python3 ops/orchestrator/orch.py run <area> --agent <nombre> -- <comando...>
python3 ops/orchestrator/orch.py windows [--json]
python3 ops/orchestrator/orch.py health [--json] [--auto-restart] [--doctor]
python3 ops/orchestrator/orch.py commit [-m "mensaje"] [rutas...]
```

`health` exits 0 whenever the check completed (verdict OK/DEGRADED goes in the output
and `health.json`, not the exit code); non-zero only if the check itself failed.
Env overrides (tests only): `ORCH_DIR`, `ORCH_REPO`, `ORCH_NOW`, `ORCH_SYSTEMCTL`,
`ORCH_KAGGLE_BIN`.

## Rules

- Every agent registers and heartbeats; ping a silent coordinator at 20 min,
  escalate at 60. Never leave a launched agent hanging in silence.
- Take the orchestrator lock before touching a shared area; never two pushes to
  the same Kaggle account at once. Live repair is ONLY the main chat's; verification
  is read-only (see `docs/WORK_DIVISION.md`).
- What is already running is NOT stopped, restarted or pivoted mid-way.
- Docs: `docs/ORCHESTRATOR.md`, `docs/COORDINATOR_BRIEF_TEMPLATE.md` (§14–15),
  `docs/WORK_DIVISION.md`. Inventory: `docs/AUTOMATION_INVENTORY.md` §7.
- MCP: `orch_status`, `orch_health` (read-only, WITHOUT `--auto-restart`) in
  `mcp/ops_tools.py`. `lock`/`unlock`/`run` are NOT MCP tools: the agent takes the
  lock via CLI.

## Inputs / outputs

- In: agent name, area, optional note/chat; commands as above.
- Out: `registry.json`, `heartbeats/<agent>.json`, `health.json`, `pending-push.json`.
