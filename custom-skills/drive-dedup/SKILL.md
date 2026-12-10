---
name: drive-dedup
description: "Find duplicate files across Drive remotes from rclone JSONL inventories (MD5 groups plus size+name candidates) and report wasted bytes. Read-only by design. Use when hunting duplicates or measuring wasted Drive space."
---

# Drive Dedup

## What this is

Duplicate detection in Drive from JSONL inventories, by MD5 (a group with 2+ paths
is a duplicate set) or by candidates (size + filename, no hash — e.g. native Google
Docs/Sheets: CANDIDATES, not confirmed duplicates; verify by content before any
decision). **READ-ONLY by design**: it never touches Drive, never deletes, moves
or uploads anything. It only reads local JSONL files and writes the result.

## Commands

```bash
cd ~/workspace/kaggle-models-monorepo/ops/drive-dedup
python3 inventory.py <remoto> [--path <subruta>] [--resume] [--out-dir data]
# e.g. python3 inventory.py nubeplay1 --path Backups_Cluster_Master
python3 dedup.py data/*.jsonl --out out/dedup.json [--min-size 1] [--candidates-only]
python3 placement.py --help   # picks the canonical copy by remote priority
python3 report.py out/dedup.json
```

## Inputs / outputs

- In: rclone remote name (without `:`), optional subpath; one or more JSONL inventories.
- Out: `<out>.json` — `{"generated", "inventories", "stats": {"files", "total_bytes",
  "hashed", "unhashed", "dup_groups", "dup_files", "wasted_bytes"}, "groups":
  [{"md5", "size", "count", "locations": [{"remote", "path"}]}], "candidates":
  [{"key": "size|name", "size", "count", "locations"}]}` — plus `<out>.md` summary
  (same basename, unless `--no-md`). `wasted_bytes` = sum over groups of
  `(count - 1) * size`: bytes freed by keeping one copy of each group.
- Tests: `ops/drive-dedup/tests/`. Doc: `ops/drive-dedup/README.md`.
  Inventory: `docs/AUTOMATION_INVENTORY.md` §12.
- MCP: `dedup_report` in `mcp/ops_tools.py` reads the latest existing `out/*.json`
  (read-only; it does NOT run scans).

## Rules

- Never act on candidates without verification. Never delete from a dedup report
  alone — deletion/placement is a separate, explicit decision.
- Inventory runs are resumable (`--resume`) and bounded (`--max-seconds`); large
  remotes run in chunks.
