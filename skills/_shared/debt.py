"""Shortcut ledger: every `shortcut: <limit>, <when to upgrade>` comment in a project, as one list. Stdlib only.

A shortcut is a deliberate simplification with a known ceiling. Writing it in a comment of this form keeps "later" from
turning into "never": `cp-build --debt` lists them, and each row can become a card.
"""
import re
import subprocess
from pathlib import Path

MARK = re.compile(r"(?:#|//|/\*|--|<!--)\s*shortcut:\s*(.+?)\s*(?:\*/|-->)?\s*$", re.I)
SKIP_DIRS = {".git", ".venv", "venv", "node_modules", "__pycache__", ".context", "dist", "build", ".pytest_cache"}
TEXT = {".py", ".js", ".ts", ".tsx", ".jsx", ".mjs", ".java", ".go", ".rb", ".rs", ".php", ".c", ".h", ".cpp", ".cs",
        ".kt", ".swift", ".sh", ".sql", ".yml", ".yaml", ".html", ".css", ".md"}


def _files(root: Path):
    tracked = subprocess.run(["git", "-C", str(root), "ls-files", "-co", "--exclude-standard"],
                             capture_output=True, text=True)
    if tracked.returncode == 0 and tracked.stdout.strip():
        for rel in tracked.stdout.splitlines():
            p = root / rel
            if p.suffix in TEXT and p.is_file() and not set(p.relative_to(root).parts) & SKIP_DIRS:
                yield p
        return
    for p in sorted(root.rglob("*")):
        if p.is_file() and p.suffix in TEXT and not set(p.relative_to(root).parts) & SKIP_DIRS:
            yield p


def scan(root) -> list:
    """[{file, line, text, ceiling, upgrade}] sorted by file and line."""
    root = Path(root)
    rows = []
    for path in _files(root):
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except (UnicodeDecodeError, OSError):
            continue
        for n, line in enumerate(lines, 1):
            m = MARK.search(line)
            if not m:
                continue
            before = line[:m.start()]
            if before.count('"') % 2 or before.count("'") % 2 or before.count("`") % 2:   # inside a string, not a comment
                continue
            text = m.group(1)
            ceiling, _, upgrade = text.partition(",")
            rows.append({"file": str(path.relative_to(root)), "line": n, "text": text,
                         "ceiling": ceiling.strip(), "upgrade": upgrade.strip()})
    return rows


def format_ledger(rows) -> str:
    if not rows:
        return "No `shortcut:` markers found."
    out = [f"{len(rows)} shortcut(s):"]
    for r in rows:
        out.append(f"- {r['file']}:{r['line']}: {r['ceiling']}" + (f" — upgrade: {r['upgrade']}" if r["upgrade"] else
                                                                  " — no upgrade trigger written (add one)"))
    return "\n".join(out)
