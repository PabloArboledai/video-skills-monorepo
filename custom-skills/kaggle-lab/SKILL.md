---
name: kaggle-lab
description: "Run the Kaggle CLI as one of the seven testing accounts (token passed only as a transient env var, never printed), respecting the hard Kaggle limits and the orchestrator lock on kaggle-testing. Use when pushing, listing or testing kernels as a lab account."
---

# Kaggle Lab

## What this is

Run the Kaggle CLI as a testing account. Testing accounts are for experimentation,
exploration and development; Rubén accepts the ban risk — if they get banned, nothing
happens. Do not limit work because of that. The main account is `fernandocarrerar`
(standard free tier); the lab accounts are arbitrated by the orchestrator lock
(`kaggle-testing` area) — never two pushes to the same Kaggle account at once.

## Commands

```bash
python3 ops/kaggle-lab/kaggle_lab.py <índice 0-6> <args de kaggle...>
python3 ops/kaggle-lab/kaggle_lab_push.py   # push a kernel as a testing account
# e.g. python3 ops/kaggle-lab/kaggle_lab.py 0 quota
```

## Accounts (index → username)

0 `desintel` · 1 `descargaintelectual` · 2 `felipeoctavi0` · 3 `eduardolicatero` ·
4 `miguelmartinez119` · 5 `pabloalboreda` · 6 `descargaintelectual7`

Tokens live ONLY in `~/.kaggle/testing-accounts.json` (chmod 600, outside the repo).
The script reads the token and passes it ONLY as a transient env var
(`KAGGLE_API_TOKEN`). It never prints the token and unsets `KAGGLE_USERNAME` /
`KAGGLE_KEY` so the main `kaggle.json` is never read by mistake.

## Hard Kaggle limits

- Sessions max 12 h; ~30 h GPU/week (refresh Saturday 00:00 UTC); 20 h TPU/week,
  9 h per TPU session; 2x T4 16 GB per notebook (normal code uses one; DDP/torchrun
  uses both), 4 CPU, 29 GB RAM, 20 GB persistent in /kaggle/working.
- No public IP, no inbound; each kernel is an isolated VM. GPU and TPU quotas are
  separate pools and do not combine. Serving models outside as a permanent public API
  is NOT viable (Kaggle forbids server farming); only an ephemeral prototype
  (gateway kernel + Cloudflare tunnel).
- Simultaneous sessions: 2 GPU (5 CPU); check free slots before pushing.
- Llama/Gemma licences in Kaggle Models: only the account owner can accept them on
  kaggle.com; no agent can do it.

## Rules

- Check quota and free slots before pushing (`kaggle quota`, orchestrator lock).
- Never delete a kernel. Never store or repeat token values (only the file path).
- MCP: covered by the existing `kagglecontrols_*` tools (account parameter);
  no separate lab server. Inventory: `docs/AUTOMATION_INVENTORY.md` §9.

## Inputs / outputs

- In: account index 0–6 + Kaggle CLI args.
- Out: the Kaggle CLI output as that account.
