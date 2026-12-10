# Code Review Guidelines

Short, repo-specific review checklist for `tofusito/skills`. Focus on real regressions, privacy leaks, and contract breaks rather than style nits.

## Always block on

- **Privacy or secret leaks:** any private IP, local hostname, real email address, personal filesystem path, API token, or internal server/bot name in any text file.
- **Invalid skill format:** `skills/<name>/SKILL.md` missing YAML frontmatter (`---`), `name` not matching the folder name, invalid characters or length (> 64), missing/oversized `description` (> 1024), or angle brackets (`<` / `>`) in `description`.
- **Unsafe agent instructions:** skills that tell an agent to delete, send, publish, or spend without explicit human approval, or that embed secrets, network calls, or AI calls inside the skill.
- **Determinism regressions:** moving exact math, IDs, or scoring out of tested scripts or fixed tables into free-form model judgement.
- **Failing CI checks:** `python3 scripts/validate_skills.py` or `python3 -m unittest discover -s tests -v`.

## Repo-specific checks

- Every skill explicitly states what it does **not** check.
- Changes to bundled scripts under `skills/*/scripts/` include matching `unittest` coverage in `tests/` and avoid adding external runtime dependencies without justification.
- Links in `README.md`, `docs/guide.md`, and `SKILL.md` point to live targets (no links to archived or removed demos).
- Edits to `scripts/install.sh` or plugin manifests (`.claude-plugin/`, `.cursor-plugin/`) preserve non-destructive install behavior.

## Ignore / do not flag

- Minor prose wording, synonym preferences, or Markdown line-wrapping differences.
- Pre-existing issues in untouched skills outside the PR diff.
- Absence of third-party linters or `pytest` (this repo intentionally uses `scripts/validate_skills.py` and Python's `unittest`).
