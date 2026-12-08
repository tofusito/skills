---
name: vault-link-audit
description: Audit an Obsidian or Markdown vault for broken wikilinks, exact duplicate files and overdue due or next_review dates with a read-only script, then propose fixes with evidence. Use when the user asks to check, clean up, tidy or find broken links, duplicates or stale notes in their vault or notes folder, or after moving or renaming notes.
---

# Vault link audit

The script finds the problems; you propose the fixes. Nothing is changed until the user approves.

## Run

```bash
python3 scripts/audit_vault.py /path/to/vault            # readable report, exit 1 if links are broken
python3 scripts/audit_vault.py /path/to/vault --json     # for further processing
python3 scripts/audit_vault.py /path/to/vault --only "Projects/Plan.md"   # after editing a few notes
```

It resolves links the way Obsidian does: by note name, full path, partial path (`[[Sub/Note]]`), relative path,
with aliases (`|`), headings (`#`), blocks (`^`), escaped pipes in tables and percent-encoding. Links inside code
blocks and inline code are ignored. `.trash`, `.obsidian`, `.git` and `node_modules` are skipped.

## Turn findings into fixes

- **Broken link**: search for the note under another name (`grep -ril`, similar titles, the `.trash` folder). Propose
  the new target; if nothing matches, propose removing the brackets and keeping the text.
- **Duplicates** (same SHA-256): propose keeping the copy that other notes link to; the others go to `.trash/`.
- **Overdue dates**: `probably_done` means `updated` is after the date, so the date likely needs moving, not the
  work. List the others as real overdue items.

Show the list with evidence (file, line, hash, dates) and wait for approval.

## Apply

- Edit links with exact string replacement, one file at a time.
- Move files to `.trash/` inside the vault. Never `rm` or `rm -rf`.
- Rerun the script with `--only` on the changed notes and report the before and after counts.

## Does not check

External URLs, Markdown `[text](path)` links, embeds of headings that do not exist, or near-duplicates.
