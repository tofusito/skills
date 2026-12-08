#!/usr/bin/env python3
"""Check that every skills/<name>/SKILL.md follows the Agent Skills format."""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1] / "skills"
NAME = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return None
    fields = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith(" "):
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip()
    return fields


def main():
    problems = []
    dirs = sorted(p for p in ROOT.iterdir() if p.is_dir())
    for d in dirs:
        skill = d / "SKILL.md"
        if not skill.is_file():
            problems.append(f"{d.name}: missing SKILL.md")
            continue
        fm = frontmatter(skill.read_text(encoding="utf-8"))
        if fm is None:
            problems.append(f"{d.name}: SKILL.md must start with YAML frontmatter between --- lines")
            continue
        name, desc = fm.get("name", ""), fm.get("description", "")
        if name != d.name:
            problems.append(f"{d.name}: name '{name}' must match the folder name")
        if not NAME.match(name) or len(name) > 64:
            problems.append(f"{d.name}: name must be lowercase letters, digits and hyphens, at most 64 characters")
        if not desc or len(desc) > 1024:
            problems.append(f"{d.name}: description must be 1-1024 characters (has {len(desc)})")
        if "<" in desc or ">" in desc:
            problems.append(f"{d.name}: description must not contain angle brackets")
    for p in problems:
        print("ERROR", p)
    print(f"{len(dirs)} skills checked, {len(problems)} problems")
    return 1 if problems or not dirs else 0


if __name__ == "__main__":
    sys.exit(main())
