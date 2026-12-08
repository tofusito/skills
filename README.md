# Skills

Agent skills I use every day. Each one is a folder with a `SKILL.md` (instructions the agent loads when the task
matches) and, when the result must be exact, a small tested script.

Most skill collections are generic ("write good commits"). These come from real work, so each one encodes a
specific, checkable rule set and says what it does **not** check.

## Small business

| Skill | What it does | Live demo |
| --- | --- | --- |
| [spanish-invoice-check](skills/spanish-invoice-check) | Checks Spanish invoices before they go to the accountant: NIF/NIE/CIF, VAT maths, totals, duplicates, quarterly summary and CSV | [Invoice checker](https://tofusito.github.io/spanish-invoice-checker/) |
| [spanish-vacation-balance](skills/spanish-vacation-balance) | Paid holiday days left this year, prorated from the start date, checked against the legal floor, with a draft request for HR | |

## Code and DevOps

| Skill | What it does | Live demo |
| --- | --- | --- |
| [pr-risk-triage](skills/pr-risk-triage) | Scores a pull request 0-100 and decides if it is safe to approve without a human | [PR triage bot](https://github.com/tofusito/pr-triage-bot) |
| [dependency-security-sweep](skills/dependency-security-sweep) | Turns a pile of Dependabot PRs into one tested security update | |
| [compose-k8s-security-review](skills/compose-k8s-security-review) | 22 fixed rules for Docker Compose and Kubernetes YAML, with a score and fixes | [YamlGuard](https://tofusito.github.io/yamlguard/) |
| [docker-host-inspect](skills/docker-host-inspect) | Read-only health check of a Docker host: failing containers, disk, risky settings | |
| [compose-stack-change](skills/compose-stack-change) | Backup, edit, validate, redeploy one service and verify the real response | |
| [agent-leftovers-cleanup](skills/agent-leftovers-cleanup) | Finds what agents left behind and quarantines it, with a manifest to undo | |

## Notes and money

| Skill | What it does | Live demo |
| --- | --- | --- |
| [vault-link-audit](skills/vault-link-audit) | Broken wikilinks, duplicate files and overdue dates in an Obsidian vault, with a read-only script | |
| [personal-budget-review](skills/personal-budget-review) | Budget as % of monthly net income, written back as one note per topic | |

## Mail, calendar and shopping

| Skill | What it does | Live demo |
| --- | --- | --- |
| [inbox-agenda-digest](skills/inbox-agenda-digest) | An 8-line daily brief of what needs action; silent when nothing is new | |
| [calendar-event-create](skills/calendar-event-create) | Right calendar, right time zone, no duplicates, verified after creating | |
| [order-tracking](skills/order-tracking) | Every open order, store status crossed with carrier tracking, late parcels flagged | |
| [deal-watch](skills/deal-watch) | Watched prices and store campaigns; reports only confirmed deals | |
| [hardware-purchase-comparison](skills/hardware-purchase-comparison) | Exact models, official specs and total price, verified vs unverified | |

## Install

**Claude Code**, as a plugin:

```
/plugin marketplace add tofusito/skills
/plugin install tofusito-skills@tofusito
```

**Any agent**, with links that update on `git pull` (Claude Code, Codex and agents that read `~/.agents/skills`):

```bash
git clone https://github.com/tofusito/skills && cd skills
scripts/install.sh                      # all skills
scripts/install.sh vault-link-audit     # or only some
```

For agents without skill support, paste the `SKILL.md` body into the instructions.

## Add your own

See [docs/guide.md](docs/guide.md). In short: copy [templates/SKILL.md](templates/SKILL.md) to
`skills/<name>/SKILL.md`, keep it generic, run the checks.

## Rules for every skill here

- Deterministic where it matters: numbers, IDs and scores come from a script or a fixed table, not from the model.
- No AI calls, no network, no secrets inside the skill.
- Read first, propose, then act only after approval for anything that deletes, sends or buys.
- Each skill says what it does **not** check.

## Development

```bash
python3 scripts/validate_skills.py          # format check and privacy guard
python3 -m unittest discover -s tests -v    # script tests
```

The layout follows [pstack](https://github.com/cursor/plugins/tree/main/pstack) by Lauren Tan: a flat `skills/`
folder plus plugin manifests at the root.

More general-purpose skills (code review, git workflow, skill creator) live in
[multi-agents](https://github.com/tofusito/multi-agents/tree/main/skills).

## License

MIT
