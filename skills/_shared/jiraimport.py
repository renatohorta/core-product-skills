"""cp-backlog --jira-import: turn a Jira CSV export into cards (ST-017). Standard library only.

Assisted, not magic: Jira has no acceptance criteria or target files, so imported stories and tasks carry a marked
placeholder ("a refinar") that `cp-backlog`/`cp-requirements` refine later. Re-running never duplicates: a card is
recognised by `source: jira:KEY`. Nothing is written without `yes`.
"""
import csv
import io
import re
from pathlib import Path

from _shared import cards, context, roadmap

KEY = re.compile(r"^[A-Z][A-Z0-9_]*-\d+$")
PRIORITY = {"highest": "Must", "blocker": "Must", "critical": "Must", "high": "Must", "major": "Should",
            "medium": "Should", "normal": "Should", "low": "Could", "minor": "Could", "lowest": "Won't",
            "trivial": "Won't"}
DONE = {"done", "closed", "resolved", "concluído", "concluido", "fechado", "finalizado", "released"}
DOING = {"in progress", "doing", "em andamento", "em progresso", "in development"}
REVIEW = {"in review", "code review", "review", "em revisão", "em revisao"}
TESTING = {"qa", "testing", "in test", "in testing", "em teste", "teste"}
TODO = {"selected for development", "ready", "ready for dev", "to do", "todo", "a fazer", "pronto para desenvolvimento"}
BLOCKED = {"blocked", "bloqueado", "impediment"}
PLACEHOLDER = "a refinar (importado do Jira)"


class JiraImportError(Exception):
    pass


def column_of(status: str) -> str:
    s = (status or "").strip().lower()
    for names, col in ((DONE, "7-done"), (BLOCKED, "blocked"), (TESTING, "5-testing"), (REVIEW, "4-review"),
                       (DOING, "3-doing"), (TODO, "2-todo")):
        if s in names:
            return col
    return "1-backlog"


def kind_of(issue_type: str) -> str:
    t = (issue_type or "").strip().lower()
    if t in ("epic", "épico"):
        return "epic"
    if t in ("bug", "defect", "defeito", "incident"):
        return "bug"
    if "sub" in t:
        return "task"
    return "story"


def _read(path):
    try:
        text = Path(path).read_text(encoding="utf-8-sig")
    except OSError as e:
        raise JiraImportError(f"cannot read {path}: {e}")
    rows = list(csv.reader(io.StringIO(text)))
    if not rows:
        raise JiraImportError("the CSV is empty")
    header = [h.strip() for h in rows[0]]

    def idx(*names):
        for n in names:
            for i, h in enumerate(header):
                if h.lower() == n.lower():
                    return i
        return None

    cols = {"key": idx("Issue key", "Key", "Chave da item", "Chave"), "summary": idx("Summary", "Resumo"),
            "type": idx("Issue Type", "Tipo de item", "Tipo"), "status": idx("Status"),
            "priority": idx("Priority", "Prioridade"), "description": idx("Description", "Descrição"),
            "parent": idx("Parent", "Parent key", "Superior"), "epic": idx("Custom field (Epic Link)", "Epic Link", "Epic link")}
    for need in ("key", "summary", "type"):
        if cols[need] is None:
            raise JiraImportError(f"the CSV has no '{need}' column (Issue key / Summary / Issue Type); found: {', '.join(header[:12])}")

    def get(row, name):
        i = cols[name]
        return row[i].strip() if i is not None and i < len(row) else ""

    out = []
    for row in rows[1:]:
        if not any(row):
            continue
        parent = get(row, "parent")
        if not KEY.match(parent):
            parent = get(row, "epic") if KEY.match(get(row, "epic")) else ""
        out.append({"key": get(row, "key"), "summary": get(row, "summary"), "kind": kind_of(get(row, "type")),
                    "jira_type": get(row, "type"), "status": get(row, "status"), "column": column_of(get(row, "status")),
                    "priority": PRIORITY.get(get(row, "priority").lower(), "Should"),
                    "description": get(row, "description"), "parent": parent})
    return out


def _single(text, limit=900):
    t = re.sub(r"\n#{1,6} ", "\n", text.replace("\r", "")).strip()
    return t[:limit] + ("…" if len(t) > limit else "")


def build(context_dir, csv_path) -> dict:
    """The plan: what would be created, skipped (already imported) or warned about."""
    rows = [r for r in _read(csv_path) if KEY.match(r["key"])]
    by_key = {r["key"]: r for r in rows}
    have = {c.meta.get("source", ""): c.id for c in cards.load_all(context_dir).values()}
    todo, skipped, warnings = [], [], []
    for r in rows:
        if f"jira:{r['key']}" in have:
            skipped.append(r["key"])
            continue
        parent = by_key.get(r["parent"])
        if r["kind"] == "task" and not (parent and parent["kind"] == "story"):
            warnings.append(f"{r['key']}: sub-tarefa sem história pai no CSV; não importada")
            continue
        if r["kind"] == "story" and parent and parent["kind"] != "epic":
            parent = None
        if r["kind"] == "bug" and parent and parent["kind"] != "story":
            parent = None
        r = dict(r, parent_key=parent["key"] if parent else "")
        todo.append(r)
    order = {"epic": 0, "story": 1, "task": 2, "bug": 2}
    todo.sort(key=lambda r: (order[r["kind"]], r["key"]))
    needs_umbrella = any(r["kind"] == "story" and not r["parent_key"] for r in todo)
    return {"todo": todo, "skipped": skipped, "warnings": warnings, "umbrella": needs_umbrella and f"jira:UMBRELLA" not in have,
            "have": have}


def format_plan(plan) -> str:
    n = {}
    for r in plan["todo"]:
        n[r["kind"]] = n.get(r["kind"], 0) + 1
    lines = ["Importar do Jira: " + (", ".join(f"{v} {k}" for k, v in sorted(n.items())) or "nada novo")
             + f" · já importados: {len(plan['skipped'])}"]
    if plan["umbrella"]:
        lines.append("- histórias sem épico irão para o épico 'Importado do Jira (sem épico)'")
    for r in plan["todo"][:40]:
        lines.append(f"- {r['kind']:<6} {r['key']:<10} {r['column']:<10} {r['summary'][:60]}")
    if len(plan["todo"]) > 40:
        lines.append(f"... e mais {len(plan['todo']) - 40}")
    lines += [f"⚠ {w}" for w in plan["warnings"]]
    return "\n".join(lines)


def apply(context_dir, plan, out=print) -> dict:
    context.ensure_writable(context_dir)
    made = {}                                     # jira key -> card id
    have = dict(plan["have"])
    umbrella = have.get("jira:UMBRELLA")
    if plan["umbrella"]:
        umbrella = cards.create(context_dir, "epic", "Importado do Jira (sem épico)",
                                "## Goal\nReunir o que veio do Jira sem épico.\n## Scope\nHistórias importadas de um CSV do Jira.",
                                priority="Should", source="jira:UMBRELLA").id
    first_story = {}                              # story card id -> AC id for its tasks
    for r in plan["todo"]:
        src = f"jira:{r['key']}"
        desc = _single(r["description"]) or "Sem descrição no Jira."
        parent = made.get(r["parent_key"]) or have.get(f"jira:{r['parent_key']}") if r["parent_key"] else None
        if r["kind"] == "epic":
            card = cards.create(context_dir, "epic", r["summary"], f"## Goal\n{desc}\n## Scope\nImportado do Jira {r['key']}.",
                                priority=r["priority"], source=src)
        elif r["kind"] == "story":
            card = cards.create(context_dir, "story", r["summary"],
                                f"## User story\n{desc}\n## Acceptance criteria\n- {PLACEHOLDER} {r['key']}\n"
                                f"## Definition of Done\nCritérios refinados e atendidos com testes.",
                                parent=parent or umbrella, priority=r["priority"], source=src)
        elif r["kind"] == "bug":
            card = cards.create(context_dir, "bug", r["summary"],
                                f"## Symptom\n{desc}\n## Reproduction\n{PLACEHOLDER} {r['key']}",
                                parent=parent, priority=r["priority"], source=src)
        else:
            if not parent:
                continue
            card = cards.create(context_dir, "task", r["summary"],
                                f"## Description\n{desc}\n## Target files\n{PLACEHOLDER}\n## Covers\n{parent}/AC-1",
                                parent=parent, priority=r["priority"], source=src)
        made[r["key"]] = card.id
        if r["column"] != "1-backlog":
            cards.move(context_dir, card.id, r["column"], f"imported from Jira {r['key']} (status {r['status']})",
                       actor="cp-backlog", rollup=False, views=False)
    roadmap.regenerate_views(context_dir)
    out(f"Aplicado: {len(made)} cartões criados.")
    return made


def run(context_dir, csv_path, *, yes=False, out=print) -> dict:
    plan = build(context_dir, csv_path)
    out(format_plan(plan))
    if not yes:
        out("Nada foi escrito. Rode de novo com --yes para aplicar.")
        return plan
    apply(context_dir, plan, out)
    return plan
