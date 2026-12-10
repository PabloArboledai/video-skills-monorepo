---
name: memory-write
description: "The discipline that makes Engram shared long-term memory actually get used: search memory before starting a task, write 1-3 observations when one finishes. Use at the start and end of every task."
---

# memory-write

## What this is

The discipline that makes Engram (our shared long-term memory) actually
get used: **every task that finishes writes 1–3 observations**, and every
task that starts searches memory first. Engram is installed (v3.7.2,
`~/.local/bin/engram`, hub `muse-pilot` on HP One :18443) but was nearly
empty (5 observations, 1 session on 2026-11-29) — the software was not the
problem, the discipline was.

This skill is Fase 0 of the memory plan (`docs/AGENTIC_SYSTEMS/research/01-memoria-largo-plazo.md`
§13, `docs/AGENTIC_SYSTEMS/sintesis.md` #4–5). It costs $0 and installs
nothing.

## When to use it

- **Before starting a task:** search Engram for the project + topic.
- **After finishing a task (or a front):** write 1–3 observations.
- **When you learn a durable fact** (a decision, a fix, a discovery, a
  constraint, a convention): write it the same day, not "later".

## How memory is organized

| Layer | Where | What goes there |
|---|---|---|
| Working / index | `~/MEMORY.md` (≤200 líneas / 25 KB) | One line per topic + link to the topic file |
| Topic files | `~/memory/topics/<tema>.md` | Verified facts + date + source; no narrative |
| Raw logs | `~/memory/<fecha>.md` (daily) | Append-only, never rewritten |
| Shared memory | **Engram**, project `muse-pilot` | Observations (below); syncs to the hub |
| Procedural | `SOUL.md` / `AGENTS.md` | Rules that rewrite behavior (versioned) |

## Observation schema

Every observation has a **type**, a **topic_key** (stable per topic, so
updates merge instead of piling up), and a **project** (repo/server).

| Type | When to use it | Example |
|---|---|---|
| `decision` | A decision was taken (with reason + date) | "OmniRoute = 3.8.54, always the most updated version (Rubén 2026-11-29)" |
| `fix` | A bug/failure was fixed (cause + fix + evidence) | "tcp-relay timeout 5 s → 30 s; egress takes ~16 s per request" |
| `discovery` | Something was learned about the system | "Kaggle CLI broke because PYTHONNOUSERSITE=1; fix = user-site tree in dist-packages" |
| `constraint` | A hard limit (never re-discover it) | "Kaggle: 12 h sessions, ~30 h GPU/week, no inbound" |
| `convention` | A working rule or pattern | "Never stop what's running; new methods apply only to pending work" |

Rules for the text of an observation:
- **One fact per observation.** If it needs "and also", it is two
  observations.
- **Verifiable:** include the evidence (command output, HTTP code, file
  path, date). No "I think it works".
- **Dated:** every observation carries its date (UTC or MST, always the
  same format in one project).
- **No secrets, ever:** never a credential VALUE — only the path where it
  lives (`~/.kaggle/kaggle.json`, chmod 600). Same rule as the repo.

## Commands

Engram CLI is at `~/.local/bin/engram` (v3.7.2). The MCP server runs
over stdio with profiles (`agent` = 23 tools, `admin` = 6, `all` = 27):

```bash
# Start the MCP server for an agent session (project-scoped)
engram mcp --tools=agent --project muse-pilot

# Daemon status / logs (local store)
engram ps
engram logs
```

Use the **MCP tools** when they are available in your agent surface
(search/write/list by project + topic). Use the **CLI** when they are
not. Either way, the schema above is the same.

### Before a task (search first)

1. Identify the project (repo/server) and the topic (kaggle, mesh,
   omniroute, cuentas, honor-auto-auth, …).
2. Search Engram for `project + topic` and read the top results.
3. If memory already answers the question, **use it and do not
   re-discover it**. If it contradicts what you see live, trust the live
   evidence and write a correction observation.

### After a task (write 1–3 observations)

1. Pick the 1–3 most durable facts (not everything that happened).
2. Give each its type, topic_key and project.
3. Write them before closing the task / coordinator report.
4. Sync to the hub when the session ends:
   `engram sync --cloud --project muse-pilot`
   (if the hub :18443 is down, Engram local + Git is the fallback; the
   observations are not lost — the local store is the source of truth
   until the sync succeeds).

## Metric

- Observations in the hub: **5 → 200+ in 2 weeks** after this skill
  lands. If it does not grow, the skill is not being applied — say so
  in the next report instead of silently skipping it.

## What NOT to do

- Do not write raw logs, chat transcripts or secrets into Engram.
- Do not write an observation for every micro-step (noise). 1–3 per
  finished task is the rate.
- Do not rewrite history: if a fact changed, write a NEW observation
  with the new date (the old one stays as history) or update the same
  `topic_key` so it merges.
- Do not use Engram as a transport for agent-to-agent messages (that is
  `ops/comms/` / the relay). Engram is memory, not a mailbox.
