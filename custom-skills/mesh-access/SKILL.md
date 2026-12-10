---
name: mesh-access
description: "Reach every server in the home mesh (ThinkPad, ASUS, HP One, HP CPU, Lenovo) directly over Tailscale SSH/SCP with vault credentials read at runtime, never printed. Use when running a command or copying a file on a mesh server."
---

# Mesh Access

## What this is

One CLI for direct SSH/SCP from this VM to every server in the mesh, no hops.
Resolves the node name to its Tailscale IP (WireGuard peer-to-peer) and runs
SSH/SCP with the vault credential, read at runtime by `ops/ssh_pass_host.py` /
`ops/scp_pass_host.py` (never printed, never written).

## Nodes (`ops/mesh/nodes.yaml` — single registry, no credential values)

| Node | Tailscale | LAN | OS / credential |
|---|---|---|---|
| ThinkPad `laptop-thinkpad` | 100.96.218.12 | 192.168.1.x | Windows; host ADB for the Honor X8 |
| ASUS | 100.68.236.36 | 192.168.1.x | Windows; Chrome for the login pipeline (CDP :9222) |
| HP One `hp-one-ubuntu-server-incus-host` | 100.104.166.73 | 192.168.1.134/.136 | Ubuntu, credential `hp_one_ubuntu` |
| HP CPU `desktop-aquhi3b` | 100.102.70.27 | 192.168.1.135 | Windows, user `cpuhp`, SSH key `id_rsa_antigravity` (no password exists) |
| Lenovo `lenovo-escritorio-cpu` | 100.74.186.103 | 192.168.1.86 | Windows, password from `hosts.lenovo_windows` in the LIVE vault |

> Lenovo: IP Tailscale vigente desde 2026-11-30 (dispositivo `lenovo-escritorio-cpu-3`); la `100.79.100.72` quedó rancia en el tailnet. Corregido 2026-12-05 (Frente B).

Single local network 192.168.1.0/24, gateway 192.168.1.254, SSID INFINITUMD7AE.
There is no device called "hp-cpu" in Tailscale; the rename agents use lives in the
repo (`docs/MESH_ACCESS.md`, `docs/SERVER_MAP.md` §10, `ops/mesh/nodes.yaml`).

## Commands

```bash
python3 ops/mesh/mesh.py list
python3 ops/mesh/mesh.py status        # list + last verified state
python3 ops/mesh/mesh.py ssh <nodo> <comando...>     # cmd.exe on Windows, sh on Linux
python3 ops/mesh/mesh.py scp <local> <nodo>:<remoto>  # upload
python3 ops/mesh/mesh.py scp <nodo>:<remoto> <local>  # download
python3 ops/mesh/mesh.py whoami <nodo>
python3 ops/mesh/mesh.py test          # whoami on every node with a credential
python3 ops/mesh/mesh.py exec-all [--os win|linux] <comando...>
```

Helpers: `ops/ssh_pass.py`, `ops/ssh_pass_host.py`, `ops/scp_pass.py`,
`ops/scp_pass_host.py`, `ops/proxy_connect.py`, `ops/ssh_tunnel.py`, `ops/tcp_probe.py`.

## Rules

- First contact with each new IP asks the runtime for one approval; afterwards it is
  covered forever. YOLO mode: no questions or confirmations.
- The live Vault (:9876, on the Lenovo) is read via the **ThinkPad as jump host over
  LAN** — the proxy of this VM fails against it. Vault alive since ~14:12 MST 2026-11-29
  (corrected 15:09 MST; earlier "Vault down" reports were proxy failures).
- Lenovo C: has 1.35 GB free (1.1%), STABLE over 15 min of measurements (the 163 MB
  figure did not reproduce); risk remains, relief is in progress elsewhere.
- Never print or write credential values; only names, paths and what each opens.
- Docs: `docs/MESH_ACCESS.md`, `docs/MESH_VAULT_MAP.md`, `docs/SERVER_MAP.md`.
  Inventory: `docs/AUTOMATION_INVENTORY.md` §6.
- MCP: `mesh_list`, `mesh_status`, `mesh_whoami` in `mcp/ops_tools.py`.
  `mesh ssh` / `exec-all` are deliberately NOT MCP tools (arbitrary remote execution
  is too wide for a tool); they stay on the CLI.

## Inputs / outputs

- In: node name + command / paths.
- Out: remote command output; verified state in `ops/mesh/state.json`.
