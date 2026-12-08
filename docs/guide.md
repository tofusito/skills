# Adding a skill

The layout follows [pstack](https://github.com/cursor/plugins/tree/main/pstack): one flat `skills/` folder, one
folder per skill, the plugin manifests at the root so the whole repo installs as one plugin.

## 1. Start from the template

```bash
mkdir -p skills/my-skill && cp templates/SKILL.md skills/my-skill/SKILL.md
```

- `name`: lowercase, digits and hyphens, the same as the folder, at most 64 characters.
- `description`: 1-1024 characters, no angle brackets. Say what it does **and** when to use it; agents pick skills
  by this text alone.

## 2. Make it generic

A skill here is public-ready. Before committing, replace anything personal with placeholders:

- names, emails, phone numbers, addresses, account or card numbers;
- host names, IPs, ports, internal domains, container and server names;
- personal paths (`/home/...`, the vault location), API keys and tokens.

The validator blocks the common cases. For words only you know (your name, a server's nickname), list them in a
local `.private-terms` file, one per line. Git ignores that file, so the words never reach the repo.

## 3. Put exact work in a script

Numbers, IDs, scores and anything that must be the same every time go in `scripts/` inside the skill, with a test
in `tests/`. Scripts use the Python standard library only: no network, no AI calls, no secrets.

## 4. Check

```bash
python3 scripts/validate_skills.py
python3 -m unittest discover -s tests -v
```

## Naming

Name by the job, not the tool: `order-tracking`, not `gmail-parcels`. Related skills share a prefix
(`spanish-*` for rules that only apply in Spain).
