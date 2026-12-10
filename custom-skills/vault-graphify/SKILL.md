---
name: vault-graphify
description: "Use the live credential vault and the credential graph safely: Infisical client by secret name (never prints values), sops/age canonical secrets file, and the Graphify graph of what each credential opens. Use when you need a credential's location or what it unlocks - never its value."
---

# Vault & Graphify

## What this is

The live credential vault + the graph of what each credential opens.
Two stores, one map; the repo documents WHERE each credential lives, never its value.

## Credential platform (`credential-platform/`)

Infisical client for agents (`credential-platform/client.py`, stdlib only):

```bash
python3 credential-platform/client.py run SECRET_NAME... -- <comando> [args...]  # injects and runs
python3 credential-platform/client.py get SECRET_NAME --out /ruta/archivo        # writes value, chmod 600
python3 credential-platform/client.py list                                       # names only, no values
```

- Never prints values: not to stdout, logs or chat. Every read is audited in
  `~/.config/infisical/audit.log` (name, identity, date, result — never the value).
- Env: `INFISICAL_URL` (default `http://localhost:8080`), `INFISICAL_CLIENT_ID` /
  `INFISICAL_CLIENT_SECRET` (Machine Identity), `INFISICAL_PROJECT_ID`,
  `INFISICAL_ENV` (default `prod`). Requires Infisical deployed (Phase 0 cloud or Phase 1 local).
- Service: `credential-platform.service` + `install-service.sh`, `migrate.py`, `backup.sh`.

## SOPS / age (canonical secrets file)

- `secrets/secrets.enc.yaml` (57 values, sops/age). The age private key lives ONLY in
  `~/.config/sops/age/keys.txt` (single copy until it enters the Vault).
- `secrets/materialize.py`, `secrets/build-secrets.py`. Never commit plaintext.

## Live Vault (corrected 2026-11-29 15:09 MST)

- The LIVE Vault (`:9876`, on the Lenovo) is **ALIVE and responding since ~14:12 MST
  2026-11-29**. Earlier "Vault down" reports were connectivity failures through this
  VM's proxy, not the Vault. **Read it via the ThinkPad as jump host over LAN.**
- Risk still open: Lenovo C: has 1.35 GB free (1.1%), STABLE over 15 min of measurements
  (the 163 MB figure did not reproduce — likely a transient spike during the Vault
  restart ~14:12 MST). Relief in progress elsewhere (rotate growing logs + big plan).

## Graphify (`docs/graphify/`)

- Builds the credential graph from the vault + conversations + configs:
  `GRAPH_REPORT.md`, `graph.json`, `graph.html`, `build-corpus-v3.sh`, `vault-refresh/`.
- After the 14:40 MST refresh: **3860 nodes / 7072 edges** (+132/+111); secret grep = 0 twice.
- The merge to disk was blocked by the sandbox EPERM wave (writes from 21:05 UTC);
  when a write window opens: `merge.py` → `full_extract.py` → cluster/html →
  `mesh test` → push. The in-memory graph already reflects the refresh.

## Rules

- No secret VALUES in the repo, reports, memory or chat — only names, paths and what
  each credential opens. Values are used server-side, in transient memory.
- MCP: `accounts_vault_lookup` (Frente 4) cubre metadatos por nombre + liveness de la
  Vault viva. La inyección de valores con allowlist por nombre sigue pendiente por
  diseño (ver `docs/AUTOMATION_INVENTORY.md` §12 P3): nunca se devuelve un valor por
  MCP sin allowlist y auditoría.
- Docs: `docs/CREDENTIALS_MAP.md`, `docs/CREDENTIAL_HUNT_2026-11-29.md`,
  `docs/MESH_VAULT_MAP.md`, `docs/graphify/GRAPH_REPORT.md`,
  `credential-platform/README.md`. Inventory: `docs/AUTOMATION_INVENTORY.md` §5.

## Inputs / outputs

- In: secret NAME (never the value); vault-refresh inputs under `docs/graphify/`.
- Out: secret injected into a subprocess or a chmod-600 file; graph `graph.json` /
  `graph.html` + `GRAPH_REPORT.md`.
