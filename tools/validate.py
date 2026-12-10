#!/usr/bin/env python3
"""Validate the skills and the published files. Standard library only.

Usage: python3 tools/validate.py            exit 1 on errors, 0 otherwise (warnings are printed)

Checks: every skills/<name>/SKILL.md has frontmatter with `name` equal to its folder and a description; relative
links and `references/...` / `scripts/...` / `assets/...` paths named in a SKILL.md exist; no secret-looking string
or personal e-mail in a tracked text file; and no term of the optional local, untracked file
`.staging/banned-terms.txt` (one per line: names that must never appear in published files).
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SECRET = re.compile(r"(sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|AKIA[0-9A-Z]{16}|"
                    r"xox[bp]-[A-Za-z0-9-]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY)")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[A-Za-z]{2,})+")
EMAIL_OK = re.compile(r"(noreply|example\.(com|org)|anthropic\.com|users\.noreply\.github\.com)", re.I)
MD_LINK = re.compile(r"\]\(((?!https?:|#|mailto:)[^)\s]+)\)")
PATH_REF = re.compile(r"`((?:references|scripts|assets)/[\w./-]+)`")
TEXT = {".md", ".py", ".sh", ".yml", ".yaml", ".json", ".html", ".txt", ".css", ".js"}

errors, warnings = [], []


def tracked():
    out = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True).stdout.split("\n")
    return [ROOT / p for p in out if p and (ROOT / p).is_file() and (ROOT / p).suffix in TEXT]


def frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    meta = {}
    for line in (m.group(1).splitlines() if m else []):
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip().strip('"')
    return meta


def check_skills():
    for path in sorted((ROOT / "skills").glob("*/SKILL.md")):
        rel = path.relative_to(ROOT)
        text = path.read_text(encoding="utf-8")
        meta = frontmatter(text)
        if meta.get("name") != path.parent.name:
            errors.append(f"{rel}: name {meta.get('name')!r} does not match the folder {path.parent.name!r}")
        if not meta.get("description"):
            errors.append(f"{rel}: missing description")
        for target in MD_LINK.findall(text):
            if not (path.parent / target.split("#")[0]).exists():
                errors.append(f"{rel}: broken link {target}")
        for target in PATH_REF.findall(text):
            if not (path.parent / target).exists() and "<" not in target and "*" not in target:
                warnings.append(f"{rel}: `{target}` is named but not in the skill folder")


def check_files():
    banned_file = ROOT / ".staging" / "banned-terms.txt"
    banned = [t.strip().lower() for t in banned_file.read_text(encoding="utf-8").splitlines() if t.strip()] if banned_file.is_file() else []
    for path in tracked():
        rel = path.relative_to(ROOT)
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        if SECRET.search(text):
            errors.append(f"{rel}: looks like a secret")
        for e in set(EMAIL.findall(text)):
            if not EMAIL_OK.search(e) and not e.endswith((".png", ".svg")) and "@" in e and not re.match(r"^[\w.-]+@\d", e):
                warnings.append(f"{rel}: e-mail {e}")
        low = text.lower()
        for term in banned:
            if term in low:
                errors.append(f"{rel}: contains the banned term {term!r}")


def main() -> int:
    check_skills()
    check_files()
    for w in warnings:
        print("warning:", w)
    for e in errors:
        print("error:", e)
    print(f"validate: {len(errors)} errors, {len(warnings)} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
