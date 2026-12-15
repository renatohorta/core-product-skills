"""
contextaudit.py — audit the context a project hands to its coding agents (ADR-0029).

Everything an agent reads before it works is context: the root instruction file (CLAUDE.md,
AGENTS.md), nested ones, skills, and the docs they point to. Too much of it, or the wrong kind,
makes the agent worse: rules where judgment would do, the same instruction in three places,
facts that stopped being true. This module does the part a script can do (inventory, sizes,
duplicates, paths that no longer exist, a root file that has grown into a manual) and prints
the rubric for the part only the agent can do (conflicts, judgment, missing knowledge).

Read-only on the project. `record` writes one report into `.context/audit/`.

Pure standard library.
"""

import re
from datetime import date
from pathlib import Path

ROOT_FILES = ("CLAUDE.md", "AGENTS.md", "AGENT.md", ".cursorrules", ".github/copilot-instructions.md")
NESTED_NAMES = ("CLAUDE.md", "AGENTS.md")
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "dist", "build", ".output", "__pycache__", ".context"}
MAP_LIMIT_LINES = 150          # a root file longer than this is a manual, not a map
BIG_TOTAL_LINES = 600          # always-loaded weight worth a finding
MIN_DUP_CHARS = 40
MAX_DEPTH = 3
SHIFTS = (
    ("1", "Rules to judgment", "Hard rules (NEVER, ALWAYS, DO NOT) that encode a preference should become judgment "
          "framing, or go away when the agent would infer them. Keep hard rules for what is genuinely costly: "
          "security, production data, irreversible actions, legal and billing."),
    ("2", "Examples to interface design", "Long usage examples constrain exploration. Prefer good names, enums that "
          "show the valid states and tight descriptions in tool and command definitions."),
    ("3", "Upfront context to progressive disclosure", "Anything long that is only sometimes needed (review lists, "
          "runbooks, style deep-dives) belongs in a skill or a linked file loaded on demand. The root file carries "
          "only what every session needs."),
    ("4", "Repetition to a single home", "The same instruction in the root file, a skill and a tool description "
          "drifts and ends up in conflict. Each instruction lives in exactly one place."),
    ("5", "Manual memory to automatic memory", "Notes, changelogs and incident trivia that someone maintains by hand "
          "in the root file are memory, not repository truth. Flag them."),
    ("6", "Loose specs to rich references", "Where prose describes behaviour, point at the real thing: a source "
          "file, a test suite, a mockup, a rubric a verifier can score."),
)
_DIRECTIVE = re.compile(r"\b(NEVER|ALWAYS|MUST NOT|MUST|DO NOT|DON'T EVER|NUNCA|SEMPRE|NÃO FAÇA|JAMAIS)\b")
_TICKED = re.compile(r"`([^`\n]+)`")
_PATH_EXT = (".md", ".py", ".js", ".ts", ".tsx", ".jsx", ".json", ".yaml", ".yml", ".toml", ".sh", ".sql", ".go",
             ".rb", ".java", ".css", ".html", ".txt")


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def surface(project_root) -> list:
    """Paths of the files that make up the agent's context, relative to the project root."""
    root = Path(project_root)
    found = []
    for name in ROOT_FILES:
        if (root / name).is_file():
            found.append(Path(name))

    def walk(directory: Path, depth: int):
        try:
            entries = sorted(directory.iterdir())
        except OSError:
            return
        for entry in entries:
            if entry.is_dir():
                if entry.name in SKIP_DIRS or entry.name.startswith(".") and entry.name not in (".claude", ".github"):
                    continue
                if depth < MAX_DEPTH:
                    walk(entry, depth + 1)
            elif entry.name in NESTED_NAMES and directory != root:
                found.append(entry.relative_to(root))
            elif entry.name == "SKILL.md":
                found.append(entry.relative_to(root))

    walk(root, 0)
    return sorted(set(found), key=lambda p: p.as_posix())


def _norm(line: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"^[\s>*\-\d.#]+", "", line)).strip().lower()


def _is_path_like(token: str) -> bool:
    if any(c in token for c in "<>{}*$|=,;()[]\"' ") or token.startswith(("http", "-", "~", "/", "@", "#", ".")):
        return False
    if re.search(r"NNN|\bDIR\b|\bFILE\b|<|YYYY", token) or "path/to/" in token or token.startswith(("your-", "my-", "foo/", "example/")):
        return False          # a placeholder, not a claim about the project
    return "/" in token or token.endswith(_PATH_EXT)


def _project_paths(root: Path) -> set:
    """Every file path in the project (posix, relative), skipping heavy and generated folders."""
    out = set()
    stack = [root]
    while stack and len(out) < 50000:
        directory = stack.pop()
        try:
            entries = list(directory.iterdir())
        except OSError:
            continue
        for entry in entries:
            if entry.is_dir():
                if entry.name not in SKIP_DIRS:
                    stack.append(entry)
            else:
                out.add(entry.relative_to(root).as_posix())
    return out


def _exists(token: str, paths: set, root: Path, doc_dir: Path) -> bool:
    """True when the token names something in the project: exact, relative to its document, or as a path suffix."""
    token = token.strip("/")
    if (root / token).exists() or (doc_dir / token).exists():
        return True
    return any(p == token or p.endswith("/" + token) or p.startswith(token + "/") or f"/{token}/" in f"/{p}"
               for p in paths)


def analyse(project_root) -> dict:
    """Mechanical findings: sizes, the always-loaded weight, duplicates, stale paths, directives."""
    root = Path(project_root)
    paths = _project_paths(root)
    files = []
    seen_lines = {}
    for rel in surface(root):
        text = _read(root / rel)
        lines = text.splitlines()
        directives = sum(1 for l in lines if _DIRECTIVE.search(l))
        stale = []
        in_fence = False
        for number, line in enumerate(lines, 1):
            if line.lstrip().startswith("```"):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            for token in _TICKED.findall(line):
                if _is_path_like(token) and not _exists(token, paths, root, (root / rel).parent):
                    stale.append((number, token))
            norm = _norm(line)
            if len(norm) >= MIN_DUP_CHARS:
                seen_lines.setdefault(norm, []).append((rel.as_posix(), number))
        is_root = rel.as_posix() in ROOT_FILES
        files.append({"path": rel.as_posix(), "lines": len(lines), "chars": len(text), "directives": directives,
                      "stale": stale, "root": is_root})
    duplicates = sorted(((norm, where) for norm, where in seen_lines.items()
                         if len({w[0] for w in where}) > 1), key=lambda item: -len(item[0]))
    return {"files": files, "duplicates": duplicates,
            "always_loaded_lines": sum(f["lines"] for f in files if f["root"]),
            "always_loaded_tokens": sum(f["chars"] for f in files if f["root"]) // 4}


def findings(report: dict) -> list:
    """Mechanical findings as (severity, shift, location, text) tuples."""
    out = []
    for f in report["files"]:
        if f["root"] and f["lines"] > MAP_LIMIT_LINES:
            out.append(("medium", "3", f["path"], f"{f['lines']} lines: a root file over {MAP_LIMIT_LINES} lines is a "
                        "manual, not a map. Keep one-line overview, the golden rules and a 'where to look' table; "
                        "move the depth into docs loaded on demand."))
        if f["directives"] >= 10:
            out.append(("medium", "1", f["path"], f"{f['directives']} absolute directives (NEVER/ALWAYS/MUST...). "
                        "Keep the ones whose violation is costly; turn preferences into judgment."))
        for number, token in f["stale"]:
            out.append(("high", "stale", f"{f['path']}:{number}", f"names `{token}`, which does not exist in the project."))
    groups = {}
    for norm, where in report["duplicates"]:
        groups.setdefault(tuple(sorted({w[0] for w in where})), []).append((norm, where))
    for names, items in sorted(groups.items(), key=lambda kv: -len(kv[1]))[:8]:
        shown = ", ".join(names[:4]) + (f" and {len(names) - 4} more" if len(names) > 4 else "")
        norm, where = items[0]
        out.append(("medium", "4", shown, f"{len(items)} line(s) repeated across these files, for example “{norm[:80]}” "
                    f"(first at {where[0][0]}:{where[0][1]}). If one file is meant to mirror another, ignore this."))
    if report["always_loaded_lines"] > BIG_TOTAL_LINES:
        out.append(("medium", "3", "(root files)", f"{report['always_loaded_lines']} lines "
                    f"(about {report['always_loaded_tokens']} tokens) are loaded in every session."))
    return out


def packet(project_root, record_command: str) -> str:
    report = analyse(project_root)
    found = findings(report)
    lines = ["# Context audit — what this project hands its agents", ""]
    lines.append("You are the LLM. Audit first, fix second: change nothing in the project until the user approves "
                 "specific fixes.\n")
    lines.append("## 1. Inventory (read by the script)\n")
    if not report["files"]:
        lines.append("No CLAUDE.md, AGENTS.md, .cursorrules, copilot instructions or SKILL.md found. "
                     "That is itself a finding if agents work on this project.\n")
    for f in report["files"]:
        kind = "always loaded" if f["root"] else "on demand"
        lines.append(f"- `{f['path']}` — {f['lines']} lines, ~{f['chars'] // 4} tokens, {f['directives']} absolute "
                     f"directives ({kind})")
    lines.append(f"\nAlways-loaded weight: {report['always_loaded_lines']} lines, ~{report['always_loaded_tokens']} tokens.\n")
    lines.append("## 2. Mechanical findings (verify each one before you report it)\n")
    if not found:
        lines.append("None. The script cannot see conflicts, bad judgment or missing knowledge: that is your part.\n")
    for severity, shift, where, text in found:
        label = f"shift {shift}" if shift.isdigit() else shift
        lines.append(f"- [{severity}] [{label}] {where} — {text}")
    lines.append("\n## 3. Rubric (every finding cites one)\n")
    for number, name, text in SHIFTS:
        lines.append(f"{number}. **{name}.** {text}")
    lines.append("\nAlso look for: **conflicts** (two instructions that cannot both hold: the most valuable finding, "
                 "because the agent must guess on every task), **stale facts** (files, commands, flags, services that "
                 "no longer exist: check each concrete claim against the project) and **missing knowledge** (what is "
                 "obvious to the team and written nowhere: a non-obvious build step, a directory nobody may touch, why a "
                 "strange pattern exists).\n")
    lines.append("## 4. Write ONE report\n")
    lines.append("```\n## Summary\n\n<two or three sentences: the state of this context and the biggest risk>\n\n"
                 "## Findings\n\n- [high|medium|low] [shift N|conflict|stale|missing] path:line — what is there, why it "
                 "hurts, the fix\n\n## Rewrites\n\n<the concrete replacement text for the findings worth fixing>\n\n"
                 "## Open questions\n\n- <what you could not verify; write `none` if nothing>\n```\n")
    lines.append("Every finding needs a severity, a category and a `path` (with `:line` when it is about one line). "
                 "Quote what is there; do not paraphrase. Then record it:\n")
    lines.append(f"    {record_command}")
    return "\n".join(lines)


_FINDING = re.compile(r"^\s*[-*]\s+\[(high|medium|low)\]\s+\[([^\]]+)\]\s+(\S+)\s+—\s+(.{10,})$", re.I)
REQUIRED_SECTIONS = ("Summary", "Findings", "Rewrites", "Open questions")


def sections(text: str) -> dict:
    out, current = {}, None
    for line in text.splitlines():
        m = re.match(r"^##\s+(.+?)\s*$", line)
        if m:
            current = m.group(1)
            out[current] = []
        elif current is not None:
            out[current].append(line)
    return {k: "\n".join(v).strip() for k, v in out.items()}


def validate_report(text: str) -> list:
    """Problems with the agent's report; [] means valid."""
    secs = sections(text)
    problems = [f"missing `## {name}`" for name in REQUIRED_SECTIONS if not secs.get(name)]
    body = secs.get("Findings", "")
    if body and body.strip().lower() != "none":
        items = [l for l in body.splitlines() if re.match(r"^\s*[-*]\s+", l)]
        if not items:
            problems.append("`## Findings` has no bullet (write `none` when nothing was found)")
        for l in items:
            if not _FINDING.match(l):
                problems.append("finding needs `- [high|medium|low] [shift N|conflict|stale|missing] path:line — text`: "
                                + l.strip()[:80])
    return problems


def record(context_dir, text: str) -> Path:
    """Write the report to `.context/audit/context-YYYY-MM-DD[-N].md` (earlier reports are kept)."""
    folder = Path(context_dir) / "audit"
    folder.mkdir(parents=True, exist_ok=True)
    stamp = date.today().isoformat()
    path, n = folder / f"context-{stamp}.md", 1
    while path.exists():
        n += 1
        path = folder / f"context-{stamp}-{n}.md"
    path.write_text(f"# Context audit — {stamp}\n\n> Generated by `cp-context --audit`. Read-only audit: nothing in "
                    "the project was changed.\n\n" + text.strip() + "\n", encoding="utf-8")
    return path
