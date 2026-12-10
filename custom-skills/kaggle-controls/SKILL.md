---
name: kaggle-controls
description: "Control Ruben's Kaggle ecosystem through the Telegram bot @KaggleControlsbot, its CLI, MCP tools or HTTP control server: status, quota, kernels, served models, chat, benchmark and replication. Use when checking or acting on Kaggle, OmniRoute or OpenClaw state."
---

# Kaggle Controls

## What this is

Rubén's control bot for the Kaggle ecosystem: the Telegram bot
@KaggleControlsbot drives the same core as the MCP tools, the CLI and
the HTTP control server — one core, four doors. It reports Kaggle
status, lists kernels and served models, chats with a served model,
checks the public endpoints, benchmarks a model and replicates the
whole setup into a fresh Kaggle account.

## Live state (verified 2026-11-29 ~01:40 MST)

- `https://omniroute.inea.mx/v1/models` returns HTTP 200 with an empty
  list (`{"object":"list","data":[]}`): no model is registered yet
  because kernel 56 (Qwen) is still queued for GPU. Empty list is a
  real state, not an error.
- `https://openclaw.inea.mx` returns HTTP 200.
- `kaggle-controls/` (telegram_bot.py, control_server.py, cli.py) was
  still being built in parallel when this skill was written and the
  control server on 127.0.0.1:20131 was NOT alive yet. Until it is,
  every MCP tool returns an explicit "server not responding" error
  and never invents data. Do not work around that by guessing kernels,
  models or chat replies.
- Main Kaggle account: fernandocarrerar.

## Kaggle limits (hard, do not work around)

- Sessions last max 12 h; ~30 h GPU/week (resets Saturday 00:00 UTC),
  20 h TPU/week. No public IP, no inbound: Kaggle can only reach out
  (polling, tunnels). Serving models to the outside as a permanent
  public API is NOT viable (Kaggle bans server farming); the setup is
  an ephemeral prototype: OmniRoute on a VPS + kernel 56 gateway
  (FastAPI Qwen 7B Q4, /v1/chat/completions) + Cloudflare tunnel.
- Gated Llama/Gemma kernels (01, 03, 04, 06, 10, 13) stay 401 until
  Rubén personally accepts their licences on Kaggle Models; no agent
  can click that for him.
- Rubén's testing Kaggle accounts are for experimentation and
  development; he accepts the ban risk, so do not limit the work over
  it.

## Telegram commands (@KaggleControlsbot)

Contract shared with the MCP tools, the CLI and the HTTP server. If a
command does not answer yet, the bot is still being built — use the
MCP or CLI instead of guessing a reply.

- `/start` — resume if paused + show help. Any free text also gets the
  real help message. The bot never stays silent.
- `/stop` — pause: stops executing control actions. Polling stays
  alive; `/start` resumes.
- `/status` — bot, control service and Kaggle status (account, quota,
  kernels).
- `/kernels [account]` — kernels of an account (default fernandocarrerar).
- `/models` — models served right now (empty while kernel 56 is queued).
- `/chat <message>` — chat with a served model (needs kernel 56 running
  and a registered model).
- `/endpoints` — public endpoints omniroute.inea.mx and openclaw.inea.mx.
- `/benchmark [model]` — latency / tokens per second of a served model.
- `/replicate <source>` — replicate the setup into another Kaggle
  account. Asks for confirmation first; without it, nothing replicates.
- `/help` — help.

## Control from outside: HTTP, MCP and CLI (same operations)

- HTTP control server: `kaggle-controls/control_server.py`, port
  20131, 127.0.0.1 only by default. `GET /health`, `GET /status`,
  `GET /kernels?account=`, `GET /models`, `POST /chat`, `GET
  /endpoints`, `POST /benchmark`, `POST /replicate`, `POST /start`,
  `POST /stop`. Optional Bearer auth with `KAGGLECONTROLS_TOKEN`.
  To expose it outside the VM, put it behind a Cloudflare tunnel or
  reverse proxy with TLS; never expose it directly without auth.
- MCP: `mcp/kagglecontrols_server.py` +
  `mcp/kagglecontrols_tools.py`, tools `kagglecontrols_status`,
  `kagglecontrols_list_kernels`, `kagglecontrols_list_models`,
  `kagglecontrols_chat`, `kagglecontrols_endpoints`,
  `kagglecontrols_benchmark`, `kagglecontrols_replicate`,
  `kagglecontrols_start`, `kagglecontrols_stop`. Every tool calls the
  control server over HTTP first; if it does not respond, it falls
  back to the importable core (`kaggle-controls/kaggle_controls.py`,
  same real systems); if neither exists, it errors explicitly.
  `KAGGLECONTROLS_CORE=0` disables the fallback (HTTP only).
  Env: `KAGGLECONTROLS_URL` (default http://127.0.0.1:20131),
  `KAGGLECONTROLS_TOKEN` (optional Bearer),
  `KAGGLECONTROLS_TIMEOUT` (seconds, default 30).
- CLI: `kaggle-controls/cli.py` — same operations as the bot
  (`status`, `kernels`, `models`, `chat`, `endpoints`, `benchmark`,
  `replicate`, `start`, `stop`, `health`), direct or via `--server`.
- Tests: `python3 -m unittest discover -s mcp -p
  'test_kagglecontrols_tools.py'` (16 tests, all passing on
  2026-11-29, no network, no secrets). Full MCP suite: `python3 -m
  unittest discover -s mcp`.

## Token rule (hard)

- The bot token is injected ONLY by the main agent, in memory, when
  starting the bot. The file `~/.telegram/kagglecontrolsbot.env` holds
  only a placeholder. Never ask Rubén for the token, never search for
  it, never print it, never copy it into a file, report or memory.
- No secrets in any file, log, report or memory: only file paths and
  variable names (`KAGGLECONTROLS_TOKEN`, `KAGGLECONTROLS_URL`).
- `kagglecontrols_replicate` is the only tool that writes outside the
  VM: it requires `confirm=true` explicit. Without confirmation it
  replicates nothing.

## Code locations

- In use: `mcp/kagglecontrols_*.py` (MCP server, tools, tests).
- Being built in parallel: `kaggle-controls/` (`telegram_bot.py`,
  `control_server.py`, `cli.py`).
- Docs: this skill; the MCP README section "Kaggle Controls (bot
  @KaggleControlsbot)" in `mcp/README.md`.

## If something fails

- Bot does not answer: check the bot process / systemd unit, then
  `curl http://127.0.0.1:20131/health`. If it refuses the connection,
  the core is not running: start it with `python3
  kaggle-controls/control_server.py` in the monorepo.
- MCP tool returns "no responde en http://127.0.0.1:20131": same cause
  — the control server is down. Start it; do not invent the answer
  the tool would have returned. (If the importable core exists, the
  tool already fell back to it; if the tool still errors, neither
  path is available.)
- Core fallback fails on OmniRoute with 403 / IncompleteRead (seen
  2026-11-29): `kaggle-controls/kaggle_controls.py` calls OmniRoute
  with urllib's default User-Agent and this VM's egress proxy answers
  403 to that UA, while a browser/curl UA gets 200. Pending fix in
  the core (not in the MCP): send a browser-like `User-Agent` in
  `_http_get` / `_http_post_json`. Until then, `kagglecontrols_list_models`,
  `kagglecontrols_endpoints` and `kagglecontrols_status` via the
  fallback fail with the real error; `kagglecontrols_list_kernels`
  (Kaggle API) works. Check the live state directly with curl meanwhile.
- `/models` or `kagglecontrols_list_models` returns an empty list: the
  kernel 56 with Qwen is still queued or not running. Check
  `kagglecontrols_list_kernels` / `kaggle kernels status
  fernandocarrerar/kernel-56-qwen`; the models appear only once that
  kernel is running and registered in OmniRoute.
- Chat/benchmark fails with no models: same cause as above. Do not
  fall back to another model or a canned reply.
- Endpoints return 502/530: the tunnel is up but the service behind
  it (OmniRoute in kernel 85, OpenClaw) is not answering yet. Check
  the corresponding kernel, not the DNS.
- Replicate asks for confirmation: it needs `confirm=true` explicit
  (Telegram asks first). Never confirm silently on Rubén's behalf
  without him asking for the replication.

## Lecciones aprendidas — 2026-11-29 (docs/LESSONS_LEARNED.md §1, §2)

### Nunca borrar kernels
- No borres ningún kernel jamás, ni para liberar huecos ni para limpiar.
- Si falta un hueco, usa otra cuenta de testing o espera a que termine una sesión; nunca sacrifiques un kernel existente.
- Si un kernel falla, crea una réplica con otro nombre y deja el original intacto para diagnóstico.

### Verifica huecos de cuota antes de empujar
- Antes de cualquier push, consulta el estado actual: sesiones en curso, huecos libres de GPU/CPU y cuota semanal restante.
- No empujes si no hay hueco libre confirmado; espera o usa otra cuenta con hueco.
- No empujes dos veces lo mismo: comprueba primero si ese kernel ya está en curso o en cola.

### Toma el lock del orquestador antes de cualquier push
- Antes de empujar a Kaggle, adquiere el lock del orquestador (`ops/orchestrator/`); sin lock, no empujes.
- Libera el lock al terminar el push, incluso si falla, para no bloquear a los demás agentes.
- Nunca hagas dos pushes simultáneos a la misma cuenta de Kaggle.

### Licencias Llama/Gemma: aceptación por cuenta
- Cada cuenta de Kaggle debe aceptar por separado las licencias de Llama/Gemma en Kaggle Models; aceptarlas en una cuenta no desbloquea las demás.
- Antes de empujar un kernel gated a una cuenta, verifica que esa cuenta ya aceptó la licencia; si da 401, detente y avisa al dueño, no reintentes el push.
