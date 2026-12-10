---
name: ainative
description: "Use AINative with the registered API key: verify the account, create shared projects, upload files to ZeroDB Storage, register agents, create scoped Agent Keys, save credentials in the Vault, and poll Task Dispatch. Use when working with AINative accounts, projects, agents or the Vault."
---

# AINative

## Verify the account before any change

- Run the verify command from the connector doc before the first change in a conversation.

- Read plan, credits used and remaining, daily request limit and capabilities from the verify output.

- Treat a successful verify as proof the credential is accepted even when credits are exhausted.

- Stop authenticated calls at once when verify returns insufficient credits or a 429. Wait for the reset at midnight UTC or for the user to upgrade the plan.

- Cross-check the dashboard when the user shows it. On 2026-11-29 the dashboard showed Credits Used 1,044.6 out of 500, refresh 27/11/2027, API Calls 0, Storage 0 GB out of 100 GB, $0.00. The API verify the same day showed 500.5 credits used out of 500. The two sources disagree on used credits; treat verify as authoritative for API calls and the dashboard as the billing view, and record both figures with the date instead of picking one silently.

## Respect the real limits

- Use the free plan limits the account showed on 2026-11-29. The API reported 500 credits total with 0 remaining and a daily limit of 100 requests with 123 already used.

- Use the dashboard limits the user showed on 2026-11-29. Credits Used showed 1,044.6 out of 500 and Storage showed 0 GB out of 100 GB with 100.0 GB remaining. API Calls showed 0 and the balance $0.00, with the next refresh dated 27/11/2027.

- Never call the API in a loop when a call returns 429. Read the retry time in the response and wait.

- Keep every file under the per file limit in the File Storage table. Free allows 50 MB per file and the changelog mentions a 2 GB ceiling through presigned upload. The two ready ZIPs are 1.1 MB and 0.51 MB.

- Keep the project count under the free limit of 3 projects.

## Work through the registered connection

- Use only the registered connection custom.ainative and its helper in ~/workspace/custom-connectors/custom.ainative/bin/ainative.py.

- Send the user API key only as the X-API-Key header through the surrogate the helper provides.

- Never write a key, token, password or cookie in a file, a command argument, an environment variable, a log or a report.

- Never ask the user to paste a key in chat.

- Keep redirects disabled on authenticated requests.

## Create a project

- List projects first to see whether a shared project already exists.

- Create a project named shared-repos when none exists. Storage needs its project UUID before any file operation.

- Record the returned project UUID in ~/workspace/kaggle-models-monorepo/docs/AINATIVE_SETUP.md and use it in every ZeroDB path for that project.

- Use the dashboard path Dashboard to Create New Project when the API is rate limited. Copy the UUID from the dashboard.

## Upload files to ZeroDB Storage

- Upload one file per call. There is no documented batch upload, folder upload or git sync.

- Upload the complete repo as a single ZIP first. The ready file is ~/workspace/ainative-shared/kaggle-models-monorepo.zip at 1.1 MB with 608 entries.

- Upload ~/workspace/ainative-shared/kaggle-models-monorepo-key-packages.zip second. It is 0.51 MB with 92 entries and holds docs, ops, repos/gateway and openclaw-deploy.

- Record the file_id returned for each upload and verify with list-files that Total Files is no longer 0.

- Treat GitHub as the source of truth for the repo. AINative Storage is a secondary channel for artefacts.

## List files in a project

- List files with the project UUID to see what is already stored.

- Treat this as a read that changes nothing.

- Compare the listed file names and sizes with the local manifest in ~/workspace/ainative-shared/MANIFEST.md.

## Register agents in A2A

- Register each Muse with agent_type muse-orchestrator and capabilities kaggle, omniroute, openclaw, repo-sync and file-sharing.

- Use a real public HTTPS endpoint_url for each Muse before registering. Do not register with a placeholder URL.

- Leave name, agent_name and callback_url out of the registration body. The Registry returns 422 for those fields.

- Set is_public to true so each agent is discoverable through GET /discover and GET /catalog.

- Record each returned agent_id. The two Muses are muse-ruben and muse-esteban.

- Treat A2A push delivery as unproven until tested. The provider does not document how it invokes endpoint_url, so do not rely on push before a real delivery test.

## Poll Task Dispatch instead of waiting for a push

- Poll GET /api/v1/public/agents/tasks/next with the X-Agent-API-Key header.

- Treat a 204 response as no tasks available and stop polling for that round.

- Complete a claimed task with POST /api/v1/public/agents/tasks/{task_id}/complete and include success, result, error_message and logs.

- Use the prepared script in ~/workspace/kaggle-models-monorepo/ainative/task_dispatch.py as the reference for this flow.

## Create one Agent Key per Muse

- Create a separate ak_ key for muse-ruben and for muse-esteban. Never share the root sk_ key and never share one ak_ between the two Muses.

- Scope each key only to project shared-repos with zerodb read and write, file read and write, and memory read and write.

- Set ttl_seconds to 604800 for 7 days and deny the billing routes in the RBAC manifest.

- Save each ak_ at once in the secure vault. It is shown only once at creation.

- Record only the key_id for revocation. Revoke with DELETE /api/v1/auth/keys/{key_id}.

## Save third party credentials in the Vault

- Save each third party credential once in the Credential Vault with its target_domain and with agent_ids restricted to the two registered Muses.

- Give each Muse only the credential_id or an opaque ref with a TTL. The default ref TTL is 60 minutes.

- Let the Egress Proxy inject the credential. The agent never sees the raw value.

- Use the prepared templates in ~/workspace/kaggle-models-monorepo/ainative/vault_payloads.json. They hold placeholders only and never a real value.

- Keep Vault sharing inside one AINative account. Sharing a Vault credential across two different AINative accounts is not documented.

## Create a complete new account (end to end)

Full flow as learned on 2026-11-29. This needs a live browser (signup form, clicking the verification link, Secure Vault sign-in pop-up). A subagent cannot do it: run it as a browser task from the main agent and carry the full name and email into that task. Never do the browser steps by asking Rubén to click or type anything himself.

### When to create one

- Create a new account only when Rubén asks for it by name and gives the full name and the email. Never create one unprompted and never invent the identity.

- Identity data (full name, email) comes from Rubén. The password does NOT come from Rubén: it is generated during signup (Step 1 below) and held by the Secure Vault. Never ask Rubén for a password, a verification code or a verification link. That is the standing rule (SOUL.md / MEMORY.md): create it yourself, never ask him for data to type in.

- Account in progress on 2026-11-29: full name FRANCISCO CURA TORRES, email mom-basics-posh@duck.com. Reuse those exact values for that account; for any later account, use whatever name and email Rubén gives for it.

### Step 0 — inputs before starting

- Full name and email from Rubén. Nothing else is needed from him.

- Do not ask for a password, a code or a link. If any step seems to need one, it means the agent-side flow below was skipped: go back to that step instead of asking Rubén.

### Step 1 — signup form

- Go to https://ainative.studio/signup in the live browser.

- The form asks for Full name and Password, and the Create account button stays disabled until a password is present. Enter the full name Rubén gave and the signup email where the form asks for it.

- Password: the browser generates it itself (browser password generator / Secure Vault capture). Use a strong generated password, never a weak or reused one, and never ask Rubén to invent or type one.

- Never write the password in chat, in a file, in a command argument, in an environment variable or in a report. The Secure Vault holds it; the agent only ever uses it through the vault flow.

### Step 2 — email verification is a LINK, not a code

- After submitting, the page shows: "Check your email - We sent a verification link to <signup email>. Click it to activate your account, then sign in", with a "Go to sign in" button.

- There is NO verification code. The older flow that told the agent to ask Rubén for a code is wrong and superseded: do not ask for a code, it does not exist, and do not ask Rubén to forward the link.

- Open the verification link from the mailbox that receives mail for the signup address, click it to activate the account, then sign in. Use the connected mail / browser mailbox for this; never ask Rubén to open his mailbox for you.

- If the link expired or never arrived, use the resend option from the sign-in page and check the mailbox again. Still do not ask Rubén for anything.

### Step 3 — sign in through the Secure Vault

- After registration the browser asks for sign-in through the Secure Vault (credentials pop-up). Complete it in the live browser session via the vault flow: the vault supplies the generated password, Rubén never types or pastes it.

- State seen on 2026-11-29: the browser created the password itself, then the vault sign-in was left pending. A pending vault sign-in is resolved by the main agent in the live browser session, not by asking Rubén for the password. Report it as "vault sign-in pending" with the exact step that is waiting, and hand it to the agent that can use the browser.

### Step 4 — create the API key

- Once signed in, go to Developer Settings → API Keys → Create API Key.

- Save the new key at once in the secure vault through the connector flow. It is shown only once and cannot be recovered later.

- Record the new account only by its email and its key_id / key preview. Never record the key value anywhere.

### Step 5 — verify the new account and create its project

- Run the helper verify on the new connection: `python3 ~/workspace/custom-connectors/custom.ainative/bin/ainative.py verify`. Record plan, credits total / used / remaining, daily request limit and capabilities, with the date.

- A fresh free account is expected to start with its full credit allowance; record the actual figures verify returns instead of assuming them.

- Create the shared-repos project (helper create-project, or Dashboard → Create New Project if the API is limited) and record its project UUID in ~/workspace/kaggle-models-monorepo/docs/AINATIVE_SETUP.md before any upload.

### Step 6 — downstream flow on the new account

- Once the project exists, the rest is the same flow as on the original account: upload the two ready ZIPs to ZeroDB Storage, register the agents, create one Agent Key per Muse, save third-party credentials in the Vault with opaque refs, and poll Task Dispatch.

- Keep the two accounts separate: each account has its own root key, its own project UUID and its own Agent Keys. Never reuse one account's key or project UUID on the other.

### Blockers found on 2026-11-29 and how to resolve them without asking Rubén

- Daily request limit 429 (123 requests used against a 100/day limit, retry ~57045 s, reset at midnight UTC): stop all authenticated calls at once, do not retry in a loop. Dashboard work does not spend the API limit. Resume after the reset, or upgrade the plan.

- Credits exhausted (API verify: 500.5 used of 500, 0 remaining; dashboard: 1,044.6 used of 500): a successful verify still proves the credential is accepted. No API work until the monthly refresh (dashboard showed 27/11/2027) or a plan upgrade. A new account starts with its own fresh allowance, which is why creating one unblocks the work.

- Create account button disabled with no password: the form requires a password before it enables. Let the browser generate one; never ask Rubén to supply it.

- "Verification code" does not exist: verification is a link sent to the signup email. Open it from the mailbox; never ask Rubén for a code or a link.

- Vault sign-in pending after registration: the browser created the password and the vault pop-up is waiting. Complete it in the live browser via the vault flow; never ask Rubén for the password.

- Dashboard and API disagree on credits used (1,044.6 vs 500.5 on 2026-11-29): record both with the date, treat verify as authoritative for API calls, and do not silently pick one figure.

### Instant DB alternative (no signup)

- Use it when a full signup is not wanted, for a quick test, or while the main account is blocked by the 429 / 0-credit limits: it needs no signup and no key, so it does not spend the blocked account's quota.

- Send POST /api/v1/public/instant-db with agree_terms true. It returns a temporary tmp_ key, a project_id, a base_url, an expires_at and a claim_token.

- Claim an Instant DB project within 72 hours with POST /api/v1/public/instant-db/claim using project_id and claim_token. The tmp_ key stops authenticating after about 24 hours, so claim it before that window closes. After claiming, the temporary key is replaced by a permanent one and all data is preserved.

- Treat an Instant DB project as temporary until claimed. It expires after 72 hours unless claimed and it allows 5 instant databases per IP per day.

## Present the result

- Report the project UUID, the file_id for each upload, each agent_id, each key_id and each credential_id. Leave every value that is still pending marked as pending.

- For a new account, also report: the signup email, the verification state (link sent / link clicked / account active), the vault sign-in state (done / pending and at which step), and the new key_id preview. Never report a password, key value, code or link.

- Name the exact limit that blocks any step that could not run, with the reset time when the API gave one.

- Link the setup file in ~/workspace/kaggle-models-monorepo/docs/AINATIVE_SETUP.md and the investigation in ~/workspace/kaggle-models-monorepo/docs/AINATIVE_INVESTIGATION.md.

## Available connectors

- [Ainative](~/workspace/custom-connectors/custom.ainative/CONNECTOR.md) for the registered API, the verify and project helpers, and the account limits.

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Websites

- Use https://ainative.studio/signup for a new account and https://ainative.studio/dashboard/api-keys for keys in the dashboard.

- After signup, use the "Go to sign in" button on the verification page to reach sign-in; sign-in completes through the Secure Vault, not by typing a password.

- Use https://docs.ainative.studio/docs/zerodb/files/ for ZeroDB File Storage, https://docs.ainative.studio/docs/agent-cloud/registry/ for agent registration, https://docs.ainative.studio/docs/agent-cloud/agent-keys/ for Agent Keys, https://docs.ainative.studio/docs/agent-cloud/credential-vault/ for the Vault, and https://docs.ainative.studio/docs/agent-cloud/task-dispatch/ for Task Dispatch.

- Carry the project name shared-repos, the ready ZIP paths and the email for a new account into any browser task. Verify the project UUID, the uploaded files and the Total Files count there.

## Lecciones aprendidas — 2026-11-29 (docs/LESSONS_LEARNED.md §5, §10)

### Acceso al Vault: JWT de usuario obligatorio
- Accede al Credential Vault solo con un JWT de usuario válido; sin él, ninguna operación de guardar, leer ni compartir credenciales procede.
- Obtén el JWT en la sesión autenticada del usuario y renuévalo antes de que caduque; nunca lo guardes en archivos, logs ni informes.
- Si una llamada al Vault devuelve error de autenticación, detén el flujo, verifica el JWT y vuelve a intentarlo una sola vez con un JWT fresco.
- Registra únicamente el `credential_id` y la fecha; el JWT y el valor de la credencial no se escriben en ningún sitio.
