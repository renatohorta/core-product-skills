"""
triage.py — scope an incoming request before any work starts (ADR-0030).

Most wasted effort starts with a request nobody scoped: "can you look into X?", "quick question".
`cp-discover` is for building something new; this is for the request that just arrived. The agent
classifies it, asks the five questions that matter, scores it and chooses a path. The script
validates the record and keeps the queue in `.context/inbox/requests/REQ-NNN.md`.

Pure standard library.
"""

import re
from datetime import datetime
from pathlib import Path

CLASSES = {
    "lookup": "one number or fact that already exists: answer it now, with its definition, source and freshness",
    "recurring": "the same ask keeps coming back: answer it, then propose automating it (a report, a card, a template)",
    "diagnostic": "why did something happen or change: needs an investigation with a clear question and a stop rule",
    "decision": "an analysis or a piece of work that a named person will use to choose between options",
    "exploration": "no decision behind it yet: scope it down before spending time",
    "validation": "check that something already done is right (a number, a design, a delivery)",
}
PATHS = {
    "answer-now": "reply with the answer in this session",
    "schedule": "worth doing: turn it into a card (cp-backlog) or a discovery (cp-discover) with the scope below",
    "scope-first": "ask the requester the open questions before any work starts",
    "redirect": "someone or something else owns it: say who, or point to the self-serve answer",
}
QUESTIONS = ("decision", "audience", "definition", "precision", "deadline")
QUESTION_TEXT = {
    "decision": "What decision will this feed, and who makes it?",
    "audience": "Who will read the answer, and how technical are they?",
    "definition": "What exactly do the key words mean (which metric, which period, which scope)?",
    "precision": "How exact must it be: a direction today, or a defensible number?",
    "deadline": "By when, and what happens if it is late?",
}
SECTIONS = ("Request", "Class", "Questions", "Score", "Path", "Reply")
NO_DECISION = {"", "none", "unknown", "n/a", "na", "no decision", "nothing", "nenhuma", "nenhum", "desconhecido"}
REQUESTS_RELATIVE = Path("inbox") / "requests"


def packet(request: str, record_command: str) -> str:
    out = ["# Request triage — scope it before you work on it", "",
           "You are the LLM. Spend five minutes deciding what kind of request this is before writing a line of code "
           "or a query. Talk to the requester when an answer is missing: one question per message.", "",
           "## The request, as received", "", request.strip() or "(empty)", "",
           "## 1. Classify (one of)", ""]
    out += [f"- `{name}`: {text}" for name, text in CLASSES.items()]
    out += ["", "## 2. The five questions", ""]
    out += [f"- **{q}**: {QUESTION_TEXT[q]}" for q in QUESTIONS]
    out += ["", "An answer you do not have is `unknown`, never a guess. If there is **no decision** behind the request, "
            "the class is `exploration` and the path is `scope-first`.", "",
            "## 3. Score", "",
            "`value` (what the answer changes), `urgency` (what is lost by waiting) and `effort` (cost to do it well), "
            "each an integer from 1 to 5. Priority = value x urgency / effort; the script computes it.", "",
            "## 4. Choose a path (one of)", ""]
    out += [f"- `{name}`: {text}" for name, text in PATHS.items()]
    out += ["", "## 5. Write ONE document", "",
            "```", "## Request", "<the request as received, quoted>", "",
            "## Class", "<one class>", "",
            "## Questions", "- decision: <answer or unknown>", "- audience: <...>", "- definition: <...>",
            "- precision: <...>", "- deadline: <...>", "",
            "## Score", "value: 1-5", "urgency: 1-5", "effort: 1-5", "",
            "## Path", "<one path>", "",
            "## Reply", "<the message to send back: the answer, the clarifying questions, the scope you propose, "
            "or who to ask. Point first, one ask, one owner, one date>", "```", "",
            "Then record it:", "", f"    {record_command}"]
    return "\n".join(out)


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


def _first(body: str) -> str:
    return next((l.strip().strip("`*").lower() for l in body.splitlines() if l.strip()), "")


def parse(text: str):
    """(record dict, problems). `record` has class, path, answers, score, priority, request, reply when valid."""
    secs = sections(text)
    problems = [f"missing `## {s}`" for s in SECTIONS if not secs.get(s)]
    if problems:
        return None, problems
    klass, path = _first(secs["Class"]), _first(secs["Path"])
    if klass not in CLASSES:
        problems.append(f"`## Class` must be one of {', '.join(CLASSES)}, got {klass!r}")
    if path not in PATHS:
        problems.append(f"`## Path` must be one of {', '.join(PATHS)}, got {path!r}")
    answers = {}
    for line in secs["Questions"].splitlines():
        m = re.match(r"^\s*[-*]\s+\**(\w+)\**\s*:\s*(.*\S)\s*$", line)
        if m and m[1].lower() in QUESTIONS:
            answers[m[1].lower()] = m[2].strip()
    for q in QUESTIONS:
        if not answers.get(q):
            problems.append(f"`## Questions` needs `- {q}: <answer or unknown>`")
    score = {}
    for line in secs["Score"].splitlines():
        m = re.match(r"^\s*[-*]?\s*(value|urgency|effort)\s*:\s*(\d+)\s*$", line, re.I)
        if m:
            score[m[1].lower()] = int(m[2])
    for key in ("value", "urgency", "effort"):
        if key not in score:
            problems.append(f"`## Score` needs `{key}: 1-5`")
        elif not 1 <= score[key] <= 5:
            problems.append(f"`{key}` must be between 1 and 5, got {score[key]}")
    if problems:
        return None, problems
    if answers["decision"].strip().strip(".").lower() in NO_DECISION and (klass != "exploration" or path != "scope-first"):
        return None, ["no decision behind the request: the class must be `exploration` and the path `scope-first` "
                      "(ask the requester what they will decide with it)"]
    if path == "answer-now" and klass not in ("lookup", "recurring", "validation"):
        return None, [f"`answer-now` fits a lookup, a recurring ask or a validation, not a {klass} request: "
                      "use `schedule` or `scope-first`"]
    priority = round(score["value"] * score["urgency"] / score["effort"], 1)
    return {"class": klass, "path": path, "answers": answers, "score": score, "priority": priority,
            "request": secs["Request"], "reply": secs["Reply"]}, []


def next_id(context_dir) -> str:
    folder = Path(context_dir) / REQUESTS_RELATIVE
    numbers = [int(m[1]) for p in folder.glob("REQ-*.md") if (m := re.match(r"REQ-(\d+)$", p.stem))] if folder.is_dir() else []
    return f"REQ-{max(numbers, default=0) + 1:03d}"


def record(context_dir, record_data: dict) -> Path:
    folder = Path(context_dir) / REQUESTS_RELATIVE
    folder.mkdir(parents=True, exist_ok=True)
    req_id = next_id(context_dir)
    now = datetime.now().isoformat(timespec="seconds")
    s = record_data["score"]
    body = [
        "---", f"id: {req_id}", f"class: {record_data['class']}", f"path: {record_data['path']}",
        f"priority: {record_data['priority']}", f"value: {s['value']}", f"urgency: {s['urgency']}", f"effort: {s['effort']}",
        f"created_at: {now}", "status: open", "---", "", f"# {req_id}", "",
        "## Request", "", record_data["request"], "", "## Questions", ""]
    body += [f"- {q}: {record_data['answers'][q]}" for q in QUESTIONS]
    body += ["", "## Reply", "", record_data["reply"], ""]
    path = folder / f"{req_id}.md"
    path.write_text("\n".join(body), encoding="utf-8")
    return path


def queue(context_dir) -> list:
    """Open requests, highest priority first: (id, class, path, priority, first line of the request)."""
    folder = Path(context_dir) / REQUESTS_RELATIVE
    rows = []
    for p in sorted(folder.glob("REQ-*.md")) if folder.is_dir() else []:
        text = p.read_text(encoding="utf-8")
        meta = dict(re.findall(r"^(\w+):\s*(.*)$", text.split("---")[1], re.M)) if text.startswith("---") else {}
        if meta.get("status", "open") != "open":
            continue
        req = sections(text).get("Request", "")
        first = next((l.strip() for l in req.splitlines() if l.strip()), "")
        rows.append((p.stem, meta.get("class", "?"), meta.get("path", "?"), float(meta.get("priority", 0) or 0), first[:80]))
    return sorted(rows, key=lambda r: (-r[3], r[0]))


NEXT_STEP = {
    "answer-now": "Send the reply above. If this is `recurring`, also propose automating it.",
    "schedule": "Turn it into work: `cp-discover` when it is something new, or `cp-backlog --new task` for a defined card.",
    "scope-first": "Send the reply above and wait for the answers before any work starts.",
    "redirect": "Send the reply above, naming who owns it.",
}
