#!/usr/bin/env bash
# Link every skill in this repo into the skills folders that agents read.
# Usage: scripts/install.sh [skill-name ...]   (no names = all skills)
# Links, not copies: a `git pull` updates every agent at once. Folders and links that do not point into this repo
# are never overwritten. Only folders of agents that are installed (the parent folder exists) are used.
set -euo pipefail

repo="$(cd "$(dirname "$0")/.." && pwd)"
names=()
if [ "$#" -gt 0 ]; then names=("$@"); else
  for d in "$repo"/skills/*/; do names+=("$(basename "$d")"); done
fi

for target in "$HOME/.claude/skills" "$HOME/.agents/skills" "$HOME/.codex/skills"; do
  [ -d "$(dirname "$target")" ] || continue
  mkdir -p "$target"
  for name in ${names[@]+"${names[@]}"}; do
    [[ "$name" =~ ^[a-z0-9]+(-[a-z0-9]+)*$ ]] || { echo "skip '$name': not a skill name" >&2; continue; }
    src="$repo/skills/$name"
    [ -f "$src/SKILL.md" ] || { echo "skip $name: no SKILL.md" >&2; continue; }
    dest="$target/$name"
    if [ -L "$dest" ]; then
      case "$(readlink "$dest")" in "$repo"/*) ;; *) echo "skip $dest: links somewhere else" >&2; continue ;; esac
      ln -sfn "$src" "$dest"
    elif [ -e "$dest" ]; then echo "skip $dest: exists and is not a link" >&2; continue
    else ln -s "$src" "$dest"; fi
    echo "linked $dest"
  done
done
