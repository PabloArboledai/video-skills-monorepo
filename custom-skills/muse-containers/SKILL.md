# muse-containers

**Versiones:** v1 — 2026-12-04 ~12:30 MST (documentación inicial). **v2 — 2026-12-04 ~14:15 MST** (mensajería interna: CDP directo y bus `send` como guías). **v2.1 — 2026-12-04 ~14:18 MST** (regla permanente 14:02: agentes nuevos como conversaciones en c3). **v2.2 — 2026-12-05 ~14:27 MST** (re-verificación en vivo: solo 9402–9405 y 9407 escuchan; 9401/9406/9408–9410 caídos; c4/c5 siguen sin `session_state.json`; sin éxitos nuevos; sin cambios a G1–G6 ni al fix).

Use this skill whenever you work with the Muse container system on the ThinkPad (CiverCode / DiscoveryWeb). It tells you which system you are in, what is verified to work, what is a known bug, and how to check a result before claiming it works.

Full master document (read it before touching a container):
`~/workspace/thinkpad-containers-2026-12-04/DOCUMENTACION-SISTEMA-CONTENEDORES-MUSE.md`

## Rule (Rubén, 2026-12-04 12:19 MST)

Document and teach **only verified end-to-end successes, one by one**. A process that returns errors is **not** a guide. The current submit is a **bug**. A proposed fix is a **proposal**, not a guide, until a submit returns a verified login.

## The two systems — do not mix them

- **DiscoveryWeb (the live one):** profiles at `C:\DiscoveryWeb\data\containers\muse_container_N`, CDP ports **9401–9410** (port = 9400 + N), tools at `C:\DiscoveryWeb\tools\`. 10 containers: c1–c3 authenticated, c4–c5 waiting for OTP, c6–c10 provisioned with no account.
- **CiverMuseContainers (older, half-abandoned):** profiles at `C:\CiverMuseContainers\profiles\cN`, CDP ports **9421–9425**, 5 containers, all `logged_in: false`, c4/c5 profiles empty, only c1 listening. c6–c10 **do not exist** here.

A "container" is **not Docker**. It is one headless Chrome instance with its own profile folder (session persists via cookies) and its own CDP port. Login is via CDP: inject email, Muse sends a 6-digit code to that email, inject the code, and on success save cookies + storage to `session_state.json`.

## Containers c1–c10 (DiscoveryWeb, verified 2026-12-04)

| # | Port | Account | State |
|---|---|---|---|
| 1 | 9401 | eduardo.ramirez.gob.mx@gmail.com (Eduardito) | AUTHENTICATED 2026-12-03 21:20, `session_state.json` on disk |
| 2 | 9402 | grout-pledge-ought@duck.com (Estebitan) | AUTHENTICATED 2026-12-03 23:59, `session_state.json` on disk |
| 3 | 9403 | caucus-ocean-hull@duck.com (Rubencito) | AUTHENTICATED 2026-12-04 00:46, `session_state.json` on disk |
| 4 | 9404 | danyelarodriguez.2004@gmail.com | OTP_SENT, code re-sent 12:00:51, **not authenticated**, no `session_state.json` |
| 5 | 9405 | simulacion.virtual.1@gmail.com | OTP_SENT, code re-sent 12:04:32, **not authenticated**, no `session_state.json` |
| 6–10 | 9406–9410 | none assigned | PROVISIONED 2026-12-04 08:15, Chromes alive, no code requested, **not completed** |

Proxies: c2 1081, c3 1082, c4 1083, c5 1084 (SOCKS5 on 127.0.0.1). c1 has no proxy. c6–c10 have no proxy.

**Live state re-verified 2026-12-05 ~14:27 MST (read-only, mesh):** listening: 9402 (PID 14796), 9403 (5576), 9404 (4548), 9405 (12260), 9407 (PID 26720, relaunched since Dec 4 — by whom/how, not verified). **Not listening:** 9401 (c1, down), 9406, 9408, 9409, 9410. `session_state.json` still on disk for c1–c3 only; c4/c5 still have none. Manifest unchanged since Dec 4 08:20. **No new verified successes in this check; no submit/request was run (no fresh code from Rubén).**

## Verified guides (only these)

### G1 — Request / resend the code
Use the engine's request action for the container id and email. It clicks "Reenviar código" if already on the OTP screen for that email, otherwise injects the email and clicks Continue.
Success = `otp_telemetry.json` says `CODE_SENT` **and** `otp_screen.png` shows the OTP screen with that email. The code itself is only in that email inbox — it is in no file on the ThinkPad.
If the tab is stuck on an expired OTP session, the request times out (`Timeout: Page.captureScreenshot` / `Timeout: Runtime.evaluate`). Verified repair in that case: reload the tab via CDP, then request again.

### G2 — c1–c3 are authenticated (result, not method)
Evidence: manifest `AUTHENTICATED` with timestamps above, plus `session_state.json` on disk in c1, c2, c3. Check a login by those two things, not by a tool's "success" message. The exact method that logged c1–c3 in is **not** verified file-by-file — do not claim the current submit did it.

### G3 — Provision containers and map the cluster
The cluster orchestrator's provision action creates the profile folder, launches headless Chrome on 9400+N, waits for the port to answer, and records `PROVISIONED` in the manifest. Its map/status action classifies each container from live CDP title/text (authenticated / OTP sent / initialized) without hardcoded account names.
Success = port answers `/json/version` **and** Chrome is alive **and** the manifest is updated. Provisioning is not authenticating.

### G4 — Diagnose read-only before touching anything
Use the screen-check script (port as argument): it prints the live URL, title and body text and saves `current_screen.png`, without clicking anything. Always check the screen first: login, OTP, expired, or dashboard.

## Known bugs — do NOT use as guides

### BUG — engine submit (`muse_engine.js`, submit action)
Three confirmed failures, all in the same function:
1. It fills **one input** with all 6 digits. Muse's OTP screen is **6 separate boxes**, one digit each. The digits end up scattered and Muse does not validate the code.
2. It waits **only 3 seconds** after clicking Next, then decides. Muse is still showing "Confirmando código…" at that point, so it returns `PENDING_OR_INVALID`.
3. It decides "authenticated" only if the title contains "chat" or the page text contains "Eduardito" or "Chats" — hardcoded to c1. c4 (Daniela) and c5 (Simulación) can never match that, so even a real login would be reported as failed and `session_state.json` would not be written.
Result verified 2026-12-04: both c4 and c5 submits with fresh codes returned `PENDING_OR_INVALID`, no `session_state.json` was written.

### Other verified problems
- The manifest is **not** updated by request/submit — it still says `OTP_SENT 08:06` for c4/c5 after the 12:00/12:04 resends. Do not trust it for live state.
- The orchestrator's submit delegates to `tools/submit_code_c2.js`, which **does not exist** in `C:\DiscoveryWeb\tools\`.
- The replicator's `export_all` only exports c1 and c2. Its import injects only `localStorage`, not `sessionStorage`. Its `keepalive` only reads the title and the time — it refreshes nothing.
- The container manager's and the fast-action tool's submit both report success **without checking** whether the login actually happened. Do not treat their "success" as evidence.
- The fast-auth engine has the c1 email hardcoded — it cannot be used for c4/c5 as-is.
- The previous architecture doc (`ARCHITECTURE_MUSE_CONTAINERS.md`, 2026-12-03) is outdated and wrong for c3–c5, c6–c10 and the second system. Do not use it as a guide; the master document above replaces it.

## Proposed fix for submit — proposal only, do NOT apply without Rubén's order

1. Read the live screen first. If it is not the OTP screen for that email, request the code first (reload the tab first if it says expired).
2. Fill **one digit per box** when there are 6 boxes (with native key events per digit), and verify afterwards that all 6 boxes show the 6 digits.
3. Click Next, then poll every 1 s for up to 15 s instead of waiting a fixed 3 s.
4. Validate by the dashboard (URL no longer the login page **and** Muse chat/dashboard visible **and** session cookies present), with no hardcoded account name. Only then write `session_state.json` and update the manifest to `AUTHENTICATED` with `authenticatedAt`.
5. Acceptance test to turn this into a guide: a submit with a fresh code that returns success **and** writes `session_state.json` **and** updates the manifest **and** shows the dashboard on CDP. Until then it stays a proposal.

## Files (one line each)

- `tools/muse_engine.js` — main engine: CDP client, request OTP (**guide**), submit OTP (**bug**).
- `tools/muse_session_replicator.js` — export/import/keepalive of sessions. Not verified end-to-end.
- `tools/muse_container_manager.cjs` — alternative Puppeteer manager (5 containers). Handles 6 OTP boxes in reading, but reports success without checking. Not verified.
- `tools/muse_fast_action.js` — fast variant: resend/renew with polling; submit dispatches key events per digit but always returns success. Not verified.
- `tools/fast_auth_engine.js` — Puppeteer resend/renew, email hardcoded to c1. Not verified for c4/c5.
- `tools/cdp_direct.js` — reusable CDP client library (no CLI).
- `tools/cdp_type_submit.js` — one-off script for c3 with a hardcoded page id. Not reusable.
- `tools/container1_send_otp.js` — one-off request script for c1 only. No submit.
- `tools/check_container_screen.js` — read-only screen check. **Guide for diagnosis.**
- `tools/muse_cluster_orchestrator.js` — provision + map/status (**guide**); submit broken (missing file).
- `tools/muse_fleet_dispatcher.mjs` — routes tasks to c1/c2/c3 by keywords. Not verified live.
- `tools/muse_swarm_bridge.mjs` — Puppeteer bridge: export conversation, send message, approve, status (c1–c5 only). Not verified live.
- `tools/inter_agent_bus.mjs` — HTTP/SSE bus on :18778 with dashboard and Muse endpoints. Code read, not verified live.
- `tools/inter_agent_bus_watchdog.cjs` — restarts the bus every 30 s if `/health` fails. Not verified live.
- `tools/swarm_5x5_orchestrator.mjs` — 5 fronts × 5 subagents, inference via Antigravity :8046. Not verified live.
- `tools/extract_rubencito_vault.cjs` — non-invasive CDP extraction for c3. Partially read, not verified live.
- `C:\CiverMuseContainers\muse_manager.py` — system B manager (Playwright): status/capture/submit-otp, no launcher. No verified login.
- `data/containers/muse_containers_manifest.json` — inventory; not updated by the engine.
- `data/containers/muse_container_N/session_state.json` — the only proof of login (c1–c3 only).
- `data/containers/muse_container_N/otp_telemetry.json` — `CODE_SENT` / `RESEND_CLICKED` with UTC timestamp.

## Checklist before claiming anything works

1. Which system? DiscoveryWeb (9401–9410) or CiverMuseContainers (9421–9425).
2. Does the port answer `/json/version`? Is there a `muse.ai` tab in `/json/list`?
3. What screen is showing? (read-only check first.)
4. Does `session_state.json` exist, with what `authenticatedAt`?
5. What do the manifest and `otp_telemetry.json` say, and when were they last updated?
6. After a submit: exact return status, screenshot, and was `session_state.json` written?
7. Was success checked by **two** independent ways (e.g. session file + CDP screen)? If not, it is not verified.
8. Never paste OTP codes, keys or secrets into any document, report or commit.

## Mensajes internos (v2)

### G5 — Hablar con un agente Muse logueado: CDP directo (guía verificada)
Descubrir la pestaña con `GET http://127.0.0.1:940N/json/list`, conectar por WebSocket a su `webSocketDebuggerUrl`, leer el DOM por `Runtime.evaluate`, escribir en el composer (`textarea` "Mensaje") y pulsar "Enviar". **Verificar entrega a los 20 s por presencia en el DOM (`count >= 1`)** — `sent: true` a los 3 s no basta (el primer envío a c3 se desvaneció). Leer la respuesta re-leyendo el DOM. Verificado: c2 respondió completo 13:03–13:04, c3 respondió completo ~13:09. c1 no responde mientras su Chrome muera por RAM.

### G6 — Bus :18778 `send` (guía para el envío)
`POST http://127.0.0.1:18778/api/muse/send` con campo **`message`** (con `text` da HTTP 400). Devuelve HTTP 200 y la respuesta hay que leerla después por CDP (es lento, decenas de segundos). **Nunca fiarse de `GET /api/muse/status`: dice OFFLINE para todos aunque el `send` funciona (bug verificado).**

### Regla permanente 14:02 MST (v2.1)
La mayoría de los agentes nuevos se lanzan como **conversaciones nuevas dentro de la cuenta Muse de Rubén (contenedor c3)**, para que Rubén los monitoree en el chat. Primeros tres: Frente 1 API muse-ctl, Frente 2 Mapeo vivo del sistema, Frente 3 Salud de contenedores c1-c3. c3 es la misma cuenta que este chat principal (bucle c3 → chat principal verificado 13:52).
