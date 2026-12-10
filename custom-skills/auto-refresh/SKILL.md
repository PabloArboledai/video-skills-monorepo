---
name: auto-refresh
description: "Keep every session and token alive - nothing may expire. Check-only refresh mechanisms for rclone OAuth2, Google web sessions and API tokens, plus the refresh watcher daemon. Use when a session, token or credential is near expiry or needs its refresh mechanism checked."
---

# Auto-Refresh

## What this is

The auto-refresh program (Rubén's order 2026-11-29 14:42 MST): **nothing may expire**.
Two layers: mechanisms (Frente 2, `ops/accounts/refresh/`) and a watcher daemon
(Frente 3, `ops/accounts/refresh-watcher.py`). Every mechanism has its interval
(minimum 15 days where it depends on us) and its verification.

## Mechanisms (`ops/accounts/refresh/`)

| Script | What it does | Check-only |
|---|---|---|
| `common.py` | Backup first, state without secrets, locks, in-flight campaign detection | — |
| `rclone_refresh_check.py` | Verifies OAuth2 refresh of each rclone remote (`rclone about`, read-only) | `--all --check-expiry` |
| `google_session_refresh.py` | Google web sessions registry + re-login via `login-pipeline.py` (Playwright + ADB Honor) | `--list-due` |
| `api_token_refresh.py` | Verifies API tokens (`--check`), rotates where safe (`--rotate`) | `--check` |
| `refresh_all.py` | Check-only orchestrator (rclone + API + due sessions) | no args |

```bash
cd ~/workspace/kaggle-models-monorepo/ops/accounts/refresh
python3 rclone_refresh_check.py --all --check-expiry
python3 api_token_refresh.py --check
python3 google_session_refresh.py --list-due
python3 refresh_all.py
# Refresh one due Google session (low risk):
python3 google_session_refresh.py --seed        # first time: populate from browser-profiles.json
python3 google_session_refresh.py --refresh --next-due
python3 google_session_refresh.py --refresh --email nubeplay6@gmail.com
```

## Watcher (`ops/accounts/refresh-watcher.py`)

- Reads expiry state (`ops/accounts/expiry-audit.json`, else derives from
  `census.json` + `registry.json` + `auth-queue.json`; unknown stays `unknown-expiry`, never "due").
- NEVER touches an account the login campaign is working on.
- Refreshes accounts due within the threshold (default 3 days before expiry) via Frente 2.
- Alerts ONLY on 2 consecutive failures for the same account
  (`ops/accounts/refresh-failures.json` + `ops/STATUS.md`). One transient failure never alerts.
- Modes: `--dry-run` (DEFAULT: classifies, never refreshes), `--live`, `--check-only`, `--probe`.
- Service + timer: `refresh-watcher.service` / `refresh-watcher.timer`
  (`refresh-watcher-install.sh`). Heartbeat: `ops/orchestrator/heartbeats/refresh-watcher.json`.

## Hard rules

- NO secrets in files, reports, logs or commits. State in `state/` keeps only
  email/remote/provider, dates and status (`common.sanitize_state()` strips suspects).
- Backup first: before touching any session/token file, `common.backup_file()`
  copies with timestamp to `~/.config/refresh-backups/` (chmod 700/600, OUTSIDE the
  repo — a backup of `rclone.conf` holds refresh tokens in clear). A failed refresh
  NEVER deletes the previous session.
- Campaign contract (`docs/REFRESH_CAMPAIGN_CONTRACT.md`): refresh refuses an
  in-flight account (claims + queue + SKIP, fail closed); the watcher never re-logs in.
- Docs: `docs/REFRESH_MECHANISMS.md`, `docs/REFRESH_WATCHER.md`,
  `docs/REFRESH_CAMPAIGN_CONTRACT.md`. Inventory: `docs/AUTOMATION_INVENTORY.md` §2.
- MCP: `accounts_refresh_session` (`list_due` check-only por defecto; `next_due` /
  `refresh` con `confirm=true` y guarda de territorio) y `accounts_campaign_status`
  (Frente 4, `mcp/accounts_tools.py`).

## Inputs / outputs

- In: nothing for check-only; `--email` / `--next-due` / `--live` for refresh.
- Out: `ops/accounts/refresh/state/` (`rclone-refresh-latest.json`, `api-tokens.json`,
  `google-sessions.json`, `refresh-summary-latest.json`); dry-run 2026-11-29 classified
  89 accounts (auto-renew 13, no-refresh-needed 19, owner-action 4, no-mechanism-yet 51,
  skip-excluded 1, skip-in-flight 1).
