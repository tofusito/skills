---
name: agent-leftovers-cleanup
description: Find files, branches, containers and processes that agents or scripts left behind (temp folders, backups, test stacks, stale worktrees) and propose a cleanup with evidence; move to quarantine only after the user approves, with a manifest to undo it. Use when the user asks to clean up, tidy, free space or remove leftovers from past agent work.
---

# Agent leftovers cleanup

Propose first, act second, never delete for good.

## 1. Find candidates (read only)

- Temp and scratch folders: `tmp/`, `scratch/`, `*.bak*`, `*.orig`, `*~`, `__pycache__`, `node_modules` in
  projects that are no longer used.
- Git: merged local branches (`git branch --merged`), stale worktrees (`git worktree list`), untracked files.
- Docker: stopped test containers, dangling images, test stacks (names with `test`, `demo`, `tmp`).
- Background processes started by an agent and still running (`ps -eo pid,etime,cmd`).

## 2. Show evidence for each candidate

| Item | Size | Last change | Who uses it | Why it looks like a leftover |

"Who uses it": search for references (`grep -r NAME`, compose files, cron, systemd units). If anything still
references it, it is **not** a leftover.

## 3. Ask once, with the full list

The user approves the list (or parts of it). Silence is not approval.

## 4. Quarantine, do not delete

```bash
Q=~/.quarantine/$(date +%Y%m%d-%H%M%S); mkdir -p "$Q"
# for each approved path:
abs="$(realpath -- "$path")"; dest="$Q$abs"        # keep the full path, so same names never collide
mkdir -p -- "$(dirname -- "$dest")" && mv -n -- "$abs" "$dest" && printf '%s\t%s\n' "$abs" "$dest" >> "$Q/MANIFEST.tsv"
```

Containers: `docker stop`, not `rm`. Branches: note the commit SHA in the manifest before `git branch -d`.

## 5. Verify and report

Recheck that services still work, report the space freed and how to undo (`MANIFEST.tsv`). Suggest emptying the
quarantine after a week.

## Never

`rm -rf`, `git clean -fdx`, `docker system prune`, or touching other people's files, volumes or branches.
