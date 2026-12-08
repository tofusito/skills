#!/usr/bin/env python3
"""Read-only audit of an Obsidian vault: broken wikilinks, exact duplicate files and overdue review dates.

Usage:
    python3 audit_vault.py /path/to/vault [--today YYYY-MM-DD] [--json] [--only NOTE]...

Exit code 1 when at least one broken link is found. Nothing in the vault is changed.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import pathlib
import re
import sys
from collections import defaultdict
from urllib.parse import unquote

SKIP_DIRS = {".trash", ".obsidian", ".git", "node_modules"}
WIKILINK = re.compile(r"!?\[\[([^\[\]]+?)\]\]")
FENCE = re.compile(r"^\s*(`{3,}|~{3,})")
INLINE_CODE = re.compile(r"`[^`]*`")
DATE_KEYS = ("due", "next_review")


def walk(root):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for name in sorted(filenames):
            yield pathlib.Path(dirpath, name)


def link_target(raw):
    """Turn the inside of [[...]] into the note or file it points to."""
    target = raw.replace("\\|", "|").split("|", 1)[0]
    target = target.split("#", 1)[0].split("^", 1)[0]
    return unquote(target).strip()


def extract_links(text):
    """Yield (line_number, raw_link_text, target) for wikilinks outside code."""
    fence = None  # the opening fence while inside a code block
    for number, line in enumerate(text.splitlines(), 1):
        m = FENCE.match(line)
        if fence is None and m:
            fence = m.group(1)
            continue
        if fence is not None:
            # Close only on the same character, at least as long, with nothing after it.
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence) and not line.strip()[len(m.group(1)):].strip():
                fence = None
            continue
        for match in WIKILINK.finditer(INLINE_CODE.sub("", line)):
            target = link_target(match.group(1))
            if target:
                yield number, match.group(0), target


class Index:
    """Every file in the vault, looked up the way Obsidian resolves links."""

    def __init__(self, root, files):
        self.root = root
        self.by_path = set()
        self.by_name = set()
        for f in files:
            rel = f.relative_to(root).as_posix().lower()
            self.by_path.add(rel)
            self.by_name.add(f.name.lower())
            if f.suffix.lower() == ".md":
                self.by_path.add(rel[:-3])
                self.by_name.add(f.stem.lower())

    def resolves(self, target, source):
        t = target.lower().lstrip("/")
        if "/" not in t:
            return t in self.by_name
        if t in self.by_path:
            return True
        # Obsidian also accepts a partial path: [[Sub/Note]] for Projects/Sub/Note.md.
        if any(p.endswith("/" + t) for p in self.by_path):
            return True
        # Relative paths such as ../Projects/Note or ./Sub/Note.
        rel = (source.parent / target).resolve()
        try:
            rel = rel.relative_to(self.root.resolve()).as_posix().lower()
        except ValueError:
            return False
        return rel in self.by_path or rel + ".md" in self.by_path


def frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return {}
    fields = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith((" ", "\t", "-")):
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip().strip("'\"")
    return fields


def parse_date(value):
    try:
        return dt.date.fromisoformat(value[:10])
    except ValueError:
        return None


def audit(root, today, only=None):
    root = pathlib.Path(root)
    files = list(walk(root))
    index = Index(root, files)
    notes = [f for f in files if f.suffix.lower() == ".md"]
    if only:
        wanted = {(root / p).resolve() for p in only}
        notes = [n for n in notes if n.resolve() in wanted]

    broken, overdue = [], []
    for note in notes:
        text = note.read_text(encoding="utf-8", errors="replace")
        rel = note.relative_to(root).as_posix()
        for line, raw, target in extract_links(text):
            if not index.resolves(target, note):
                broken.append({"file": rel, "line": line, "link": raw, "target": target})
        fm = frontmatter(text)
        for key in DATE_KEYS:
            when = parse_date(fm.get(key, ""))
            if when and when < today:
                updated = parse_date(fm.get("updated", ""))
                overdue.append({"file": rel, "field": key, "date": when.isoformat(),
                                "probably_done": bool(updated and updated >= when)})

    by_hash = defaultdict(list)
    for f in (files if not only else []):
        try:
            data = f.read_bytes()
        except OSError:
            continue
        if not data:  # empty placeholders are not duplicates of each other
            continue
        h = hashlib.sha256(data).hexdigest()
        by_hash[h].append(f.relative_to(root).as_posix())
    duplicates = [sorted(paths) for paths in by_hash.values() if len(paths) > 1]

    return {"notes_checked": len(notes), "files_indexed": len(files),
            "broken_links": broken, "duplicates": sorted(duplicates), "overdue": overdue}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("vault")
    p.add_argument("--today", type=dt.date.fromisoformat, default=dt.date.today())
    p.add_argument("--only", action="append", metavar="NOTE",
                   help="limit link and date checks to this note (path inside the vault); repeat for more")
    p.add_argument("--json", action="store_true")
    args = p.parse_args(argv)

    for note in args.only or []:
        if not (pathlib.Path(args.vault) / note).is_file():
            p.error(f"--only {note}: no such note in the vault")
    report = audit(args.vault, args.today, args.only)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"{report['notes_checked']} notes checked, {report['files_indexed']} files indexed")
        print(f"Broken links: {len(report['broken_links'])}")
        for b in report["broken_links"]:
            print(f"  {b['file']}:{b['line']}  {b['link']}")
        print(f"Duplicate groups: {len(report['duplicates'])}")
        for group in report["duplicates"]:
            print("  " + "  =  ".join(group))
        print(f"Overdue dates: {len(report['overdue'])}")
        for o in report["overdue"]:
            hint = " (updated after it, probably done)" if o["probably_done"] else ""
            print(f"  {o['file']}  {o['field']}={o['date']}{hint}")
    return 1 if report["broken_links"] else 0


if __name__ == "__main__":
    sys.exit(main())
