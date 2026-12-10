---
name: mail-masks
description: "Create, list and delete disposable email masks (<alias>@<domain>) backed by Cloudflare Email Routing, and read verification codes from the mask inbox. Use when an account signup or service needs a disposable address or a code from it."
---

# Mail Masks

## What this is

Rubén's email-mask system: disposable addresses `<alias>@<dominio>` that Cloudflare Email Routing forwards to his Gmail. The Telegram bot only creates, lists and deletes those routing rules; forwarding does not depend on the bot. There are 8 domains with routing active (see Rotation below); the default is `inea.mx`.

## Architecture decision

- Use Cloudflare Email Routing, not a mail server of your own, and not Kaggle.
- Email Routing is inbound-only: it forwards mail arriving at the domain to a verified destination mailbox. It is not a mailbox and it cannot send *from* the mask domain.
- Activating it publishes MX `route1/2/3.mx.cloudflare.net`, an SPF TXT and DKIM automatically. Free plan: 200 forwarding rules per domain, 200 verified destination addresses per account, 25 MiB max message.
- A mail server on Kaggle is NOT viable as always-on: kernels last max 12 h per session, ~30 h GPU/week, no public IP, no inbound, SMTP ports blocked.

## Live state (verified 2026-11-29 ~02:35 MST)

- Bot @Mailstestingbot (Mailtest, id 9195524275) is ON and answering on this VM: systemd service `mailstestingbot` active, control HTTP on 127.0.0.1:20130 healthy.
- Email Routing is ACTIVE in all 8 zones of the account, each with a real `maildetesting@<dominio>` rule forwarding to the verified Gmail destination (verified by API, see `docs/MAIL_MASKS_MULTIDOMAIN.md`): inea.mx, granolart.shop, civer.cloud, civerapp.store, civerbase.online, civerplay.com, antyfaz.online, skilltool.store. There is no `granolarr` domain; the lookalike is granolart.shop.
- The service talks to the real Cloudflare API through the connector bridge
  (`mail-masks/cf_bridge.py`, `MAILMASK_CF_BRIDGE=1` set by the systemd
  service; no credential anywhere in code or files). `POST /sync` /
  Telegram `/sync` reconciles local state with the real rules (imports
  `maildetesting@` in all 8 domains as active; applies pending masks).
  State 2026-11-29 ~09:35 UTC: 10 masks, 10 active, 0 pending
  (8 × `maildetesting@`, `genial@skilltool.store`, `test-08a725ca@inea.mx`).
- Mini App serving domain is changeable: Telegram `/setdomain <domain>`
  (also `POST /setdomain`, Mini App section "Dominio de la app"). It
  reuses the `mail-masks` tunnel, creates DNS `mail.<domain>` + ingress in
  the tunnel's *remote* config in Cloudflare (local config file alone is
  ignored: `remote_config: true`), and records it in
  `mail-masks/serving-domain.json`. Serving domain since 2026-11-29:
  **granolart.shop** (`https://mail.granolart.shop/`, verified 200);
  `https://mail.inea.mx/` still works (200). BotFather URL change is manual by
  the owner: @BotFather → /myapps → MailstestingbotApp → Edit App URL →
  paste the new URL (short_name `mailstest` unchanged).
- **Orchestration / routing (`/servers`, 2026-11-29):** `mail-masks/servers.py`
  routes every mask creation to the server that serves its domain per
  `mail-masks/servers.json`. While kernel 96 is blocked (`blocked_no_slot`,
  no public URL), everything routes to the local VM control (bridge) — the
  path that works today. When kernel 96 (or replicas 96A/96B) is live, just
  register its public URL in `servers.json` (`servers.register_kernel_url`);
  the bot and Mini App use it with no code rewrite. A failed remote creation
  falls back to local and says so. Telegram `/servers`, HTTP `GET /servers`,
  CLI `servers`, Mini App section "Servidores". Kernel 96 push retry is
  scheduled by cron `kernel96-push-retry` for 2026-11-29 07:55 MST.
- Bot token lives only in `~/.telegram/mailstestingbot.env` (chmod 600, outside the repo). Read it from there or from `TELEGRAM_BOT_TOKEN`. Never print it, never copy it into a file, report or memory.
- Mini App public URLs: https://mail.granolart.shop/ and https://mail.inea.mx/ (mail-masks tunnel, service mail-masks-tunnel). Do not touch that tunnel or its DNS.

## Rotation (multidomain, 2026-11-29)

- Each mask lives in ONE domain. Default domain is `inea.mx`; without an explicit domain, creation **auto-rotates** in persistent round-robin across the 8 routing-active domains (`rotation_index` in the local state); `rotation_mode` `random` picks one at random. With a single known domain, rotating is a no-op and everything stays `@inea.mx`.
- The domain list is cached in the local state (`domains`) and refreshed from the Cloudflare API when credentials exist (`list_domains(refresh=True)`). Never invent domains: an unknown domain is rejected with the valid list.
- Telegram: `/domains` (list + active one), `/rotate` (next), `/rotate <domain>` (set it), `/rotate random`, `/new [name] [domain]` (no domain → auto-rotate). `/domains` and `/rotate` also answer while paused.
- MCP: `mailmask_list_domains` (`refresh`), `mailmask_rotate` (`domain` or `mode`), `mailmask_create` (`domain`, `rotate: true/false`). CLI: `domains [--refresh]`, `rotate [--domain ... | --mode random]`, `create [--domain ...] [--rotate | --no-rotate]`. HTTP: `GET /domains[?refresh=1]`, `POST /rotate`, `POST /masks` with `domain`/`rotate`.
- Deleting a mask deletes its rule in the zone of **its** domain (the local record stores the domain).

### Rotating a whole domain out if one burns

If a domain stops being usable (reputation, blocking, broken MX, spam): 1) confirm (`GET /zones/{id}/email/routing` enabled+ready, rules list, apex MX = route1/2/3.mx.cloudflare.net); 2) take it out of rotation — set another active domain (`/rotate <next>`) and remove the burned one from the cached `domains` list in `~/.telegram/mail-masks.json` (an API refresh drops zones without active routing); new masks stop going there; 3) disable its rules — delete each forwarding rule (`DELETE /zones/{id}/email/routing/rules/{rule_id}`, or `/delete` / `cli.py delete` per mask, which deletes the rule in its zone + the local record); do not delete the catch-all blindly; 4) move the aliases to the next domain — recreate the same local part in the new domain (`/new <alias> <new-domain>`); 5) verify the new domain (routing ready, MX published, new rule exists and enabled) and send a real test mail from another account (not the destination) to the new address; 6) tell whoever used the old addresses — they no longer forward. If the domain recovers, add it back with a refresh or `/rotate <domain>`.

## Telegram commands

- `/start` — resume if paused + show help. Any free text (e.g. "Hole") also gets the real help message. The bot never stays silent.
- `/stop` — pause: stops creating/deleting masks. Polling stays alive; `/start` resumes.
- `/status` — bot, service and forwarding status.
- `/new [name] [domain]` — create a mask, e.g. `/new newsletter` (auto-rotates) or `/new newsletter granolart.shop`. No name → random `mask-xxxxxxxx`.
- `/domains` — domains with routing active and which is active.
- `/rotate [domain|random]` — rotate to the next domain, set one, or pick at random.
- `/setdomain <domain>` — change the domain serving the Mini App (DNS + tunnel ingress + registry; BotFather URL is changed manually by the owner).
- `/servers` — servers per domain (local VM control + live Kaggle kernels) with live/down state and mask counts.
- `/sync` — reconcile local state with the real Cloudflare rules.
- `/list` — list masks (active and pending).
- `/delete <mask>` — delete a mask (full address or id).
- `/help` — help.

Never use Rubén's CURP or personal data as the local part of an address. Generic or random names only.

## Control from outside: HTTP, MCP and CLI (same operations)

- HTTP control server: `mail-masks/control_server.py`, port 20130, 127.0.0.1 only by default. `GET /health`, `GET /status`, `POST /start`, `POST /stop`, `GET /masks`, `POST /masks` (routed per-domain via `servers.py`), `DELETE /masks/<id or address>`, `GET /domains`, `POST /rotate`, `GET /servers`, `GET /setdomain`, `POST /setdomain`, `POST /sync`. Optional Bearer auth with `MAILMASK_CONTROL_TOKEN`. To expose it outside the VM, put it behind a Cloudflare tunnel or reverse proxy with TLS; never expose it directly without auth.
- MCP: `mcp/mailmask_server.py` + `mcp/mailmask_tools.py`, tools `mailmask_create`, `mailmask_list`, `mailmask_delete`, `mailmask_status`, `mailmask_start`, `mailmask_stop`, `mailmask_list_domains`, `mailmask_rotate`.
- CLI: `mail-masks/cli.py` — `create/list/delete/status/start/stop/health/serve/check-bot/domains/rotate/setdomain/sync/servers`, direct or via `--server`.
- Tests: `python3 -m unittest mcp.test_mailmask_tools` (37 tests), full MCP suite `python3 -m unittest discover -s mcp` (90 tests, all passing on 2026-11-29); `python3 -m unittest discover -s mail-masks/tests` (21 tests, incl. 12 routing tests in `test_servers.py`).

## Service: always on in this VM

- Unit: `mail-masks/mailstestingbot.service` (systemd, `Restart=always`), `mail-masks/keep-alive.sh`, installer `mail-masks/install-service.sh`.
- The service loads the egress proxy from `~/.config/omniroute-live/proxy.env`; without it, egress to `api.telegram.org` hangs. The unit fixes `HOME=/home/hatch` (systemd defaults to `/root`, where the bot cannot find its token).
- `/etc` does not persist across VM replacements: after a replacement, reinstall with `bash mail-masks/install-service.sh`.
- Kaggle variant (optional): `mail-masks/kaggle/mailstestingbot-kaggle.ipynb` — Telegram polling only outbound, dies at 12 h; forwarding does not depend on it. Not tested live in a kernel.

## Code locations

- In use: `mail-masks/` (`telegram_bot.py`, `control_server.py`, `cli.py`, `cloudflare_masks.py`, `keep-alive.sh`, `mailstestingbot.service`, `install-service.sh`, `README.md`) + `mcp/mailmask_*.py`.
- Separate implementation pending unification: `ops/mail_masks/` (`mail_masks.py`, `README.md`, `mailbot.service`). Unify into one location before deploying further; the MCP must use a single core, not duplicate Cloudflare API logic.
- Docs: `docs/MAIL_MASKS.md` (fused), sources `docs/MAIL_MASKS_ARCHITECTURE.md` and `docs/MAIL_MASKS_BOT_MCP.md`.

## If something fails

- Bot does not answer: check `systemctl is-active mailstestingbot`, `curl http://127.0.0.1:20130/health`, and the logs `mail-masks/telegram_bot.log` / `systemd.log`. Reinstall with `bash mail-masks/install-service.sh`.
- `/new` returns "pending": there is no route to the Cloudflare API (neither `CLOUDFLARE_EMAIL` / `CLOUDFLARE_API_KEY` nor the connector bridge `MAILMASK_CF_BRIDGE=1`). With the bridge on, new masks are created as real rules. Active masks keep forwarding meanwhile.
- `/servers` shows a kernel as down: it has no `public_url` in `servers.json` or its `/health` does not answer. Register the URL with `servers.register_kernel_url(slug, url)` once the kernel is up; creations for its domains then route there, with fallback to local.
- Mail does not arrive at a mask: check the rule exists in Cloudflare Email Routing for the zone, the destination mailbox is verified, and the MX records are the Cloudflare ones.
- No secrets in any file, log, report or memory: only file paths and variable names.

## Lecciones aprendidas — 2026-11-29 (docs/LESSONS_LEARNED.md §7)

### Muse Mail: límite de 10 destinatarios nuevos al día y modo pool
- Muse Mail admite como máximo 10 destinatarios nuevos por día; no intentes añadir más en el mismo día.
- Trabaja en modo pool: reutiliza siempre las 8 máscaras permanentes ya creadas, una por dominio, en lugar de crear destinatarios nuevos.
- Antes de enviar, comprueba que el destinatario ya existe en el pool; si no existe y el cupo del día está agotado, espera al día siguiente.
- Registra cada día cuántos destinatarios nuevos se añadieron y cuántos quedan.

### Brevo: 300 correos al día
- El plan gratuito de Brevo permite 300 correos al día; no superes ese tope.
- Lleva la cuenta diaria de envíos por Brevo y detén los envíos al llegar a 300.
- Si el envío falla por límite, espera al reset diario en lugar de reintentarlo en bucle.

### Códigos de verificación: úsalos de inmediato
- Cuando llegue un código de verificación, usa el token de la entrada protegida DE INMEDIATO y aprueba la tarjeta al instante.
- Los códigos caducan en minutos; no los dejes para después ni los acumules.
- Si un código caduca, pide uno nuevo y úsalo en el acto; no reintentes con un código ya caducado.
- Nunca pegues el código en chat, archivos ni logs; úsalo solo a través del flujo protegido.

### DKIM: sincroniza los selectores publicados y firmados
- Antes de enviar, verifica que el selector DKIM publicado en DNS sea el mismo selector con el que se firman los mensajes.
- Si el selector publicado y el firmado no coinciden, corrige la configuración antes de enviar nada.
- Tras cualquier cambio de DKIM, comprueba la publicación en DNS y envía un correo de prueba para confirmar la firma.

### No envíes a tus propias máscaras en plan Free
- En el plan Free, no envíes correo a tus propias máscaras: el envío se rechaza con 403 `recipient_plan_restricted`.
- Envía los correos de prueba desde otra cuenta que no sea una de tus máscaras.
- Si recibes ese 403, detén el envío a esa dirección y usa un destinatario externo.
