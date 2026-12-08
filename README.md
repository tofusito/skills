# Skills

Agent skills I use to automate work for small businesses and dev teams. Each one is a folder with a `SKILL.md`
(instructions the agent loads when the task matches) and, when the maths must be exact, a small tested script.

Most skill collections are generic ("write good commits"). These come from real demos, so each one encodes a
specific, checkable rule set.

| Skill | What it does | Live demo |
| --- | --- | --- |
| [spanish-invoice-check](skills/spanish-invoice-check) | Checks Spanish invoices before they go to the accountant: NIF/NIE/CIF, VAT maths, totals, duplicates, quarterly summary and CSV | [Invoice checker](https://tofusito.github.io/spanish-invoice-checker/) |
| [compose-k8s-security-review](skills/compose-k8s-security-review) | 22 fixed rules for Docker Compose and Kubernetes YAML, with a score and fixes | [YamlGuard](https://tofusito.github.io/yamlguard/) |
| [pr-risk-triage](skills/pr-risk-triage) | Scores a pull request 0-100 and decides if it is safe to approve without a human | [PR triage bot](https://github.com/tofusito/pr-triage-bot) |
| [dependency-security-sweep](skills/dependency-security-sweep) | Turns a pile of Dependabot PRs into one tested security update | |

## Install

Skills use the open Agent Skills format: a folder with a `SKILL.md` that has a `name` and a `description`.

**Claude Code**, for every project:

```bash
git clone https://github.com/tofusito/skills
cp -r skills/skills/spanish-invoice-check ~/.claude/skills/
```

Or for one project only, copy it into that project's `.claude/skills/` folder.

**Other agents** that read `SKILL.md` folders: copy the skill folder into the agent's skills directory. For agents
without skill support, paste the `SKILL.md` body into the instructions.

## Rules for every skill here

- Deterministic where it matters: numbers, IDs and scores come from a script or a fixed table, not from the model.
- No AI calls, no network, no secrets inside the skill.
- Each skill says what it does **not** check.

## Development

```bash
python3 scripts/validate_skills.py          # format check
python3 -m unittest discover -s tests -v    # script tests
```

More general-purpose skills (code review, git workflow, skill creator) live in
[multi-agents](https://github.com/tofusito/multi-agents/tree/main/skills).

## License

MIT
