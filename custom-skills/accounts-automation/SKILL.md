---
name: accounts-automation
description: "Use the monorepo account platform (census, login campaign, Playwright + CDP login pipeline on ASUS, auto-refresh, vault) through MCP tools, without knowing the internals. Use when creating, logging in, refreshing or auditing platform accounts."
---

# accounts-automation

Usa la plataforma de cuentas del monorepo (censo, campaña de logins,
pipeline Playwright + CDP ASUS, auto-refresco, bóveda) con tools MCP,
sin conocer los entresijos. Guía completa: `docs/MCP_AUTOMATION.md`
en el repo `kaggle-models-monorepo`.

## Servidor MCP

`mcp/accounts_server.py` (stdio). Cliente MCP:

```json
{"mcpServers": {"accounts-automation": {
  "command": "python3",
  "args": ["/ruta/al/repo/mcp/accounts_server.py"]}}}
```

Sin credenciales en la configuración: las lee el pipeline en runtime
de los almacenes del host; nunca aparecen en la salida de las tools.

## Tools (6)

- `accounts_campaign_status({})` — **siempre primero**: en vuelo (no
  tocar), entregadas, cola (75), frescura de claims.
- `accounts_account_status({"email": ...})` — veredicto:
  `en-vuelo-campana` | `territorio-campana` | `entregada` |
  `refrescable` | `por-verificar` | `desconocida`.
- `accounts_vault_lookup({"name": "hosts.lenovo_windows",
  "live": false})` — solo metadatos (nombres y conteos, nunca
  valores). `live: true` verifica la Vault viva :9876 por jump host
  ThinkPad. El clon local está desactualizado (sin
  `hosts.lenovo_windows`); la bóveda viva es la fuente de verdad.
- `accounts_login({"email": ..., "probe_only": true})` — probe-only
  por defecto (hasta el reto 2FA, sin consumir código). Login
  completo: `probe_only: false, confirm: true, wait_minutes: 15`.
  Se niega en vuelo o en territorio de campaña. `cdp_url` opcional
  (solo localhost; desde 22:41 UTC 2026-11-29 la campaña usa ASUS en
  `http://127.0.0.1:9223` porque el 9222 lo ocupa el túnel al Chrome
  del Honor X8). Si la tool dice que el CDP es Android, NO teclea
  nada: es el navegador del teléfono, no ASUS.
- `accounts_refresh_session({"mode": "list_due"})` — check-only por
  defecto. `refresh`/`next_due` exigen `confirm: true`.
- `accounts_verify_session({"email": ...})` — sesión viva en ASUS
  (MyAccount / Drive / Gmail), sin teclear credenciales. Acepta
  `cdp_url` igual que el login.

## Flujo

1. `campaign_status` → anota lo en vuelo.
2. `account_status` → si es `en-vuelo-campana` o
   `territorio-campana`: PARA. Si es `entregada`: sigue.
3. `verify_session` → si `verified_all`, no hace falta login.
4. `login` probe-only → `ALREADY_LOGGED_IN` (ya viva),
   `CHALLENGE_*` (falta 2FA: watcher/ADB/archivo, luego login
   completo con `confirm`), `BLOCKED_*` (parar, no insistir).
5. Login completo solo con `confirm: true`; verifica después.

## Reglas duras

- La campaña (de160496) tiene prioridad siempre; un solo login en
  vuelo. Nunca dos logins a la vez.
- Ante captcha o navegador rechazado: parar, no insistir.
- Ningún secreto en salidas, archivos ni commits. Sin conector Gmail
  ni MCP execute de Cloudflare.
- Cuenta de bajo riesgo para probar: `nubeplay6@gmail.com`
  (entregada, sesión viva en ASUS). Nunca para pruebas:
  `eduardo.ramirez.gob.mx`, `nubeplay8` (reCAPTCHA ×2), ni ninguna
  cuenta `sin-autenticar` de la cola.
- Vault viva :9876 viva desde ~14:12 MST 2026-11-29 (P0 cerrado
  15:08 MST); C: del Lenovo 2,56 GB libres tras el alivio cerrado
  15:22 MST. Vía de lectura: ThinkPad como jump host por LAN, nunca
  directo desde esta VM.
