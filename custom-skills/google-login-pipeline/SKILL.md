---
name: google-login-pipeline
description: "Log in to Google with Playwright + CDP on ASUS (Chromium cannot run on this VM). Runtime password from the sheet or vault clone, 2FA code via a one-shot /tmp file. Use when a Google account needs a fresh login for the campaign."
---

# Google Login Pipeline

## What this is

Fast Google login with Playwright + CDP on ASUS. Chromium does NOT run on this VM
(the sandbox kills it with SIGTRAP/SIGILL); the browser runs on ASUS (Windows,
Chrome 158 native) and this VM connects over CDP through an SSH `-L` tunnel raised
by the script itself. Delivered `hola.planets@gmail.com` and `nubeplay6@gmail.com`
without 2FA on 2026-11-29 (claims `camp-20261129-000/001`).

## How it works

- Password is read AT RUNTIME from `~/workspace/.sheet-import/cuentas-hub.xlsx`
  (sheet 'Cuentas Google': col A = email, col B = password; fallback: search the
  email in all sheets, take the cell to the right) or from the vault clone.
  Transient in memory only. NEVER written to files, logs or reports. Same for 2FA codes.
- 2FA wait: polls `/tmp/2fa-<slug>.txt` (chmod 600, written by the parent) every
  500 ms; on arrival it reads it, DELETES it immediately (`rm`), types it and submits.
- One login at a time. Chrome profile on ASUS: `C:\Temp\pw-<slug>`.
- Chrome on ASUS must run with `--remote-debugging-port=9222`
  (via `asus-launch-chrome.ps1` or by hand).

## Commands

```bash
python3 ops/accounts/login-pipeline.py --email hola.planets@gmail.com \
    --code-file /tmp/2fa-hola-planets.txt --wait-minutes 30
python3 ops/accounts/login-pipeline.py --email nubeplay6@gmail.com --probe-only
# --probe-only: reaches the 2FA challenge and stops, without consuming a code
python3 ops/accounts/verify-session.py --email <cuenta>   # verify a live session
```

## Rules

- NEVER touch an account the login campaign is working on right now
  (contract `docs/REFRESH_CAMPAIGN_CONTRACT.md`: claims + queue + SKIP, fail closed).
  The in-flight account as of 2026-11-29 is `eduardo.ramirez.gob.mx@gmail.com`.
- A verification code is read and used in the SAME step; codes rotate in seconds.
- Never use the Gmail connector to search for codes (triggers an approval card):
  codes arrive via the masks system (mail-service :20133) or Muse Mail.
  `mail-masks/fetch_verification_code.py` returns an opaque `[credential:<uuid>]`
  reference — pass it unchanged to the browser task, never unwrap it.
- No secrets in files, logs, reports or commits. Only state transitions are logged.
- Full doc: `ops/accounts/LOGIN_PIPELINE.md`. Inventory: `docs/AUTOMATION_INVENTORY.md` §1.
- MCP: `accounts_login` (probe-only por defecto; login completo con `confirm=true`
  y guarda de territorio) y `accounts_verify_session` (Frente 4,
  `mcp/accounts_tools.py`). El login completo NUNCA se hace sin guarda ni confirmación.

## Inputs / outputs

- In: `--email` (required), `--code-file`, `--wait-minutes` (default 30), `--probe-only`.
- Out: live Chrome session in the ASUS profile; state transitions on stdout/log;
  claim appended to `ops/accounts/campaign-claims.json`.
