---
name: dependency-security-sweep
description: Clear a backlog of Dependabot or security-update pull requests safely. Audits known vulnerabilities, applies the updates on one clean branch, proves nothing broke (typecheck, lint, tests, build, and a visual or functional check), opens one PR and closes the stale bot PRs. Use when a repository has many open dependency PRs, failing security audits, or red CI caused by outdated packages.
---

# Dependency security sweep

Twenty Dependabot PRs that conflict with each other are noise. One tested PR is a fix.

## Steps

1. **Inventory.** List open dependency PRs and run the ecosystem's audit on the default branch:
   `npm audit --omit=dev` / `bun audit --production` / `pip-audit` / `govulncheck ./...`. Note which advisories are
   real (runtime) and which are dev-only.
2. **Baseline.** On a fresh clone, install from the lock file and run what CI runs (typecheck, lint, tests, build).
   Record the result. If the baseline is already red, fix or note that first, or you cannot tell what you broke.
3. **Update on one branch** (`chore/security-updates`):
   - First, updates inside the current version ranges (`npm update`, `bun update`, `uv lock --upgrade`).
   - Then each remaining advisory: bump the direct dependency, or pin a transitive one with `overrides` /
     `resolutions` / constraints, to the first fixed version, not the newest.
   - Major versions only when the advisory needs it. Read the changelog's breaking changes and fix the code.
4. **Prove it.**
   - Audit again: zero runtime advisories, or a written reason for each one left.
   - Typecheck, lint, tests, build: same or better than the baseline.
   - For a website, compare the built HTML or screenshots before and after. For an app, exercise the risky paths
     (login, uploads, payments) that the updated packages touch.
5. **One PR.** Title `Fix security advisories in dependencies`. Body: advisories fixed, packages changed, how it was
   verified, anything left on purpose. Merge only after CI is green, pinned to the tested commit SHA.
6. **Clean up.** Close the superseded bot PRs with a one-line note linking the new PR.
7. **Stop the next flood** (optional): a `.github/dependabot.yml` with `groups` so security and minor updates arrive
   as one PR per ecosystem per week.

## Do not

- Do not merge a major bump just because CI is green: CI rarely covers what a major version breaks.
- Do not delete lock files to "fix" conflicts. Regenerate them from the manifest.
- Do not disable an audit or a failing test to get to green.
- Check whether merging deploys (look at the workflows) before you merge. If it does, that is a release: ask first.
