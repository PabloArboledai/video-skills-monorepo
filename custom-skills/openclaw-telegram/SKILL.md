---
name: openclaw-telegram
description: "Drive the real OpenClaw gateway on this VM through the Telegram bot @ClawKaggleBot: chat, sessions and gateway status over its WebSocket API. Use when talking to OpenClaw from Telegram or checking the gateway."
---

# OpenClaw Telegram

## What this is

@ClawKaggleBot: a Telegram bot that talks to the **real OpenClaw gateway** on this VM (`ws://127.0.0.1:18789`, protocol v4). It is not a simulation: every `/chat` or free text opens a real WS connection, subscribes to the session and sends a real `chat.send`; the reply it returns is the agent's (or its real error, never invented).

The gateway is OpenClaw 2026.11.12, systemd service `openclaw-live`, port 18789 on loopback only, with one agent (`main`) and 3 configured models (`kaggle/agent-research`, `kaggle/agent-code`, `kaggle/agent-chat`, all Qwen 7B Q4 via OmniRoute at `https://omniroute.inea.mx/v1`). There is **no Telegram channel inside OpenClaw** (`channels.status` returns `{}`); the bot is an external process that speaks WS to the gateway and the Telegram Bot API on its own side.

## Live state (verified 2026-11-29 ~09:07 UTC)

- Bot @ClawKaggleBot is ON: systemd service `clawkagglebot` active, control HTTP on 127.0.0.1:20132 healthy (`GET /health` → `{"ok":true,"service":"clawkagglebot","bot":"@ClawKaggleBot"}`).
- Gateway OpenClaw is live: `http://127.0.0.1:18789/health` → `{"ok":true,"status":"live"}`, `https://openclaw.inea.mx/` → 200.
- **No model answers today.** `models.probe` omniroute → status **`auth`** (401 `invalid_api_key`, "Authentication failed."). `GET https://omniroute.inea.mx/v1/models` → 200 with `data: []`. Two stacked causes: (a) the `OMNIROUTE_API_KEY` configured in OpenClaw is not registered in the OmniRoute dashboard; (b) Kaggle kernel 56 has not started/registered any model yet. A real `chat.send` was verified: the run is admitted and ~10–22 s later ends in `chat {state: "error"}` with "All models failed (3)".
- Therefore the bot today answers `/chat` with "modelo no disponible (auth con el proveedor)" in ~2 s, without a doomed turn. The precheck (`models.probe`, cached 180 s) gates every chat: if the probe is not `ok`, or the live OmniRoute list is empty, the bot answers immediately and never sends a `chat.send` it knows will fail. When the probe turns `ok` and the live list has models, the same code returns real agent replies.
- `models.list` says `available: true` for the 3 `kaggle/*` models — that means "configured", not "works". Never use it as a health check; use `models.probe`.

## Telegram commands

- `/start` — resume if paused + show help. `/help` — help.
- `/stop` — pause: stops sending messages to the gateway. Polling stays alive; `/start` resumes. Does not kill the process.
- `/status` — live status: gateway local 18789, public sites, OmniRoute live models, probe.
- `/chat <mensaje>` — sends the message to the real gateway and returns ITS reply (or its real error). Free text does the same.
- `/agents` — gateway agents (`agents.list`; today only `main`).
- `/models` — configured models + live models in OmniRoute.
- `/sessions` — gateway sessions (`sessions.list`).

One OpenClaw session per Telegram chat, key `agent:main:telegram-<chatId>`. Never use the main session `agent:main:main` for all users: it would mix their conversations. The `idempotencyKey` is unique per Telegram message (`telegram-<chatId>-<messageId>`): re-deliveries are deduplicated by the gateway, and a retry after a terminal failure uses a new key automatically (each new Telegram message has another `message_id`).

## Control from outside: HTTP, MCP and CLI (same operations)

- HTTP control server: `openclaw-telegram/control_server.py`, port **20132**, 127.0.0.1 only by default. `GET /health`, `GET /status`, `GET /agents`, `GET /models`, `GET /sessions`, `POST /chat` (`{"message", "chat_id"?, "message_id"?}`), `POST /start`, `POST /stop`. Optional Bearer auth with `CLAWKAGGLE_CONTROL_TOKEN` (all routes except `/health`). To expose it outside the VM, put it behind a Cloudflare tunnel or reverse proxy with TLS; never expose it directly without auth. Note: port 20131 was requested originally but is already taken by the @KaggleControlsbot control server (20130 is mail-masks, 20131 kaggle-controls, 20132 claw-kaggle-bot).
- MCP: `mcp/openclaw_telegram_server.py` + `mcp/openclaw_telegram_tools.py`, tools `openclaw_telegram_status`, `openclaw_telegram_chat`, `openclaw_telegram_agents`, `openclaw_telegram_models`, `openclaw_telegram_sessions`, `openclaw_telegram_start`, `openclaw_telegram_stop`. They talk HTTP to the control server (127.0.0.1:20132); they do NOT reimplement the WS client. Env: `CLAWKAGGLE_URL` (def. `http://127.0.0.1:20132`), `CLAWKAGGLE_CONTROL_TOKEN` (optional Bearer), `CLAWKAGGLE_TIMEOUT` (def. 30 s), `CLAWKAGGLE_CHAT_TIMEOUT` (def. 300 s; a real turn can take up to ~240 s).
- CLI: `openclaw-telegram/cli.py` — `status health chat agents models sessions start stop serve check-bot`, direct against the gateway or via `--server http://127.0.0.1:20132`.
- Tests: `python3 -m unittest discover -s mcp -p 'test_openclaw_telegram_tools.py'` (18 tests, all passing 2026-11-29), full MCP suite `python3 -m unittest discover -s mcp` (108 tests, all passing).

## Service: always on in this VM

- Unit: `openclaw-telegram/clawkagglebot.service` (systemd, `Restart=always`), `openclaw-telegram/keep-alive.sh`, installer `openclaw-telegram/install-service.sh`.
- The service loads the egress proxy from `~/.config/omniroute-live/proxy.env`; without it, egress to `api.telegram.org` hangs. The unit fixes `HOME=/home/hatch` (systemd defaults to `/root`, where the bot cannot find its token). It also unsets the inherited `TELEGRAM_BOT_TOKEN` (which belongs to @KaggleControlsbot, injected by the main agent for that bot): without that, this bot polled the wrong bot (409, zero polling of @ClawKaggleBot).
- `/etc` does not persist across VM replacements: after a replacement, reinstall with `bash openclaw-telegram/install-service.sh`. A VM replacement also needs `npm install -g openclaw@latest` (gateway back to 2026.11.12) and `chmod +t /home/hatch` (without the sticky bit the gateway aborts: "No safe OpenClaw temp root"); see `~/workspace/openclaw-live/LIVE-SETUP.md`.

## Tokens (outside the repo, never in reports)

- Bot Telegram: `~/.telegram/clawkagglebot.env` (chmod 600, `TELEGRAM_BOT_TOKEN=<token>`). The file wins over the environment.
- Gateway OpenClaw: `~/.openclaw/credentials.txt` (chmod 600, `OPENCLAW_GATEWAY_TOKEN`, read only at runtime). Never print either token, never copy it into a file, report or memory.

## The real WS flow (summary; full spec in docs/OPENCLAW_GATEWAY_PROTOCOL.md)

Loopback only: over public `wss://openclaw.inea.mx` the token authenticates but gives empty scopes (`agents.list` → FORBIDDEN). There is no `/v1/*` on this gateway (404; the OpenAI endpoints are opt-in and this config does not enable them). Flow: wait for `connect.challenge` → `connect` with token (protocol v4, `client.id: "gateway-client"`, `mode: "backend"`) → `sessions.messages.subscribe {key, agentId: "main", subscriptionId}` → `chat.send {sessionKey, agentId: "main", message, idempotencyKey, timeoutMs}` → `chat` events (`deltaText`, `replace`) until terminal `chat {state: "final" | "error" | "aborted"}` → `chat.history` as source of truth. Consume only the `chat` stream (the `agent` stream duplicates text). Reconnect with backoff and re-subscribe after every reconnection (subscriptions die with the connection).

## If something fails

- Bot does not answer: check `systemctl is-active clawkagglebot`, `curl http://127.0.0.1:20132/health`, and the logs `openclaw-telegram/telegram_bot.log` / `control_server.log` / `systemd.log`. Reinstall with `bash openclaw-telegram/install-service.sh`.
- `/chat` answers "modelo no disponible (auth)": the gateway is fine, OmniRoute rejects the key. Register the `OMNIROUTE_API_KEY` in the OmniRoute dashboard, then check `models.probe` turns `ok` (CLI: `cli.py status`, or MCP `openclaw_telegram_status`).
- `/chat` answers "modelo aún no registrado": probe is `ok` but the live OmniRoute list is empty — Kaggle kernel 56 has not published models yet. Check kernel 56 status with the Kaggle Controls tools.
- Gateway down / WS not connecting: the bot refuses new messages ("OpenClaw no responde ahora mismo") and retries WS every ~30 s. Check `curl http://127.0.0.1:18789/health` and `systemctl is-active openclaw-live`.
- `connect` → `AUTH_TOKEN_MISMATCH`: do not retry in a loop; log + tell the operator. The gateway token is wrong or rotated (read from `~/.openclaw/credentials.txt`).
- `FORBIDDEN missing scope`: the bot connected via the wrong path (public `wss://` instead of loopback). It must use `ws://127.0.0.1:18789`.
- No secrets in any file, log, report or memory: only file paths and variable names.

## Lecciones aprendidas — 2026-11-29 (docs/LESSONS_LEARNED.md §3)

### El gateway arranca lento: espera 480 s antes de intervenir
- El gateway de OpenClaw tarda entre 300 y 480 segundos en arrancar; no lo consideres caído antes de ese tiempo.
- El keep-alive tiene una gracia de 480 s: no mates ni reinicies el proceso durante el arranque.
- Espera a que responda el health check antes de diagnosticar un fallo; un arranque en curso no es un error.
- Si pasados 480 s sigue sin responder, entonces revisa los logs y el servicio.

### API key de OmniRoute no registrada: error AUTH_001
- Si el probe devuelve 401 con código `AUTH_001`, la API key de OmniRoute no está registrada en el dashboard de OmniRoute.
- Regístrala en el dashboard y vuelve a comprobar que `models.probe` pasa a `ok` antes de reintentar ningún chat.
- No reintentes chats mientras el probe siga en `auth`: cada intento fallará igual.
