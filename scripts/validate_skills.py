#!/usr/bin/env python3
"""Check that every skills/<name>/SKILL.md follows the Agent Skills format and that no file leaks private data.

Private words that only you know (your name, a server nickname) go in a local `.private-terms` file, one per
line. Git ignores it, so the words are checked without ever being committed.
"""
import pathlib
import re
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
ROOT = REPO / "skills"
NAME = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
TEXT_SUFFIXES = {".md", ".py", ".sh", ".json", ".yml", ".yaml", ".toml", ".txt", ".csv", ".html", ".js", ".ts",
                 ".css", ".xml", ".ini", ".cfg", ".conf", ".env", ".example", ""}
SKIP_DIRS = {".git", "__pycache__", "node_modules"}
LEAKS = [
    ("private IP address", re.compile(
        r"\b(?:10\.\d{1,3}|192\.168|172\.(?:1[6-9]|2\d|3[01])|100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7]))"
        r"\.\d{1,3}\.\d{1,3}\b|\bfd[0-9a-f]{2}:[0-9a-f:]*:", re.I)),
    ("local host name", re.compile(
        r"(?<![\w.-])(?!host\.docker\.internal\b)[\w-]+(?:\.[\w-]+)*\.(?:local|lan|internal|home\.arpa|ts\.net)\b", re.I)),
    ("email address", re.compile(
        r"\b(?!git@)[\w.+-]+@(?!example\.(?:com|org|net)\b|users\.noreply\.github\.com\b)[A-Za-z][\w-]*(?:\.[\w-]+)+\b")),
    ("personal path", re.compile(r"(?<![\w.])(?:/home/[A-Za-z]|/Users/[A-Za-z]|/root/|/vault\b)|"
                                 r"\b[A-Z]:\\Users\\[A-Za-z]")),
    ("token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_\w{20,}|sk-[A-Za-z0-9-]{20,}|AKIA[0-9A-Z]{16}"
                         r"|xox[abpr]-[A-Za-z0-9-]{10,}|AIza[\w-]{30,}|eyJ[\w-]{10,}\.eyJ[\w-]{10,}\.)")),
]


def private_terms():
    f = REPO / ".private-terms"
    if not f.is_file():
        return []
    lines = (t.strip() for t in f.read_text(encoding="utf-8").splitlines())
    return [t for t in lines if t and not t.startswith("#")]


def leaks():
    """Yield (file, line, kind) for private data in any text file of the repo."""
    terms = [(f"private term #{i}", re.compile(r"(?<!\w)" + re.escape(t) + r"(?!\w)", re.I))
             for i, t in enumerate(private_terms(), 1)]
    me = pathlib.Path(__file__).resolve()
    for path in sorted(REPO.rglob("*")):
        if (not path.is_file() or path.name == ".private-terms"
                or SKIP_DIRS & set(path.relative_to(REPO).parts)
                or (path.suffix.lower() not in TEXT_SUFFIXES and not path.name.startswith(".env"))):
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        # The validator holds the patterns themselves, so only private terms are checked in it.
        rules = terms if path.resolve() == me else LEAKS + terms
        for number, line in enumerate(text.splitlines(), 1):
            for kind, rx in rules:
                if rx.search(line):
                    yield path.relative_to(REPO).as_posix(), number, kind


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
    for file, line, kind in leaks():
        problems.append(f"{file}:{line}: looks like a {kind}; replace it with a placeholder")
    for p in problems:
        print("ERROR", p)
    print(f"{len(dirs)} skills checked, {len(problems)} problems")
    return 1 if problems or not dirs else 0


if __name__ == "__main__":
    sys.exit(main())
