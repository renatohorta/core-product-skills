"""cp-backlog --github: mirror the kanban cards as GitHub Issues (ADR-0024). Standard library only.

The card file stays the source of truth; Issues (and, optionally, a Project) are its mirror. Nothing here deletes
anything on GitHub, and `plan` never writes. The write-capable `gh` wrapper is kept apart from the read-only one
used by cp-operation-devreview (`ghcli.py`) and only allows the few commands this feature needs.
"""
import hashlib
import json
import os
import re
import shlex
import subprocess
from pathlib import Path

from _shared import cards, context, frontmatter, roadmap

MARK = "cp-card"
TYPE_ORDER = {"epic": 0, "story": 1, "task": 2, "bug": 2}
CARD_TITLE = re.compile(r"^\[((?:EP|ST|TK|BUG)-\d+)\]")
OWN_LABEL = re.compile(r"^(cp:|prio:|col:)")
MAP_RELATIVE = Path("github") / "map.json"
COLORS = {"cp:epic": "5319e7", "cp:story": "0e8a16", "cp:task": "1d76db", "cp:bug": "d73a4a",
          "prio:Must": "b60205", "prio:Should": "fbca04", "prio:Could": "c2e0c6", "prio:Wont": "cfd3d7"}
COLUMN_COLOR = "ededed"


class GhKanbanError(Exception):
    """A refusal or a failure the user should read (wrong account, wrong repo, gh missing...)."""


class ProjectScopeError(GhKanbanError):
    """The token cannot touch Projects (needs the `project` scope)."""


SCOPE_HINT = "the GitHub token has no `project` scope: run `gh auth refresh -s project` and try again"
COLUMN_FIELD = "Coluna"


# ─── the write-capable gh wrapper (allowlist, no deletes) ──────────────────

ISSUE_OK = {"create", "edit", "close", "reopen", "list"}
LABEL_OK = {"list", "create"}
PROJECT_OK = {"field-list", "field-create", "item-add", "item-edit", "item-list", "list", "view"}


def assert_allowed(args) -> None:
    a = [str(x) for x in args]
    if not a:
        raise GhKanbanError("empty gh command")
    top, sub = a[0], (a[1] if len(a) > 1 else "")
    if top == "issue" and sub in ISSUE_OK:
        return
    if top == "label" and sub in LABEL_OK:
        return
    if top == "project" and sub in PROJECT_OK:
        return
    if top == "api":
        endpoint = sub
        if "-X" in a or "--method" in a:
            raise GhKanbanError("gh api with an explicit method is not allowed here")
        if endpoint == "user" or re.fullmatch(r"repos/[\w.-]+/[\w.-]+/milestones(\?.*)?", endpoint):
            return
    raise GhKanbanError(f"command not allowed: gh {' '.join(a[:2])}")


class Gh:
    def __init__(self, cmd=None):
        raw = os.environ.get("CP_GH", "").strip()
        if raw.startswith("["):                   # a JSON list: exact on every OS (Windows paths have backslashes)
            raw_cmd = [str(x) for x in json.loads(raw)]
        else:
            raw_cmd = shlex.split(raw) if raw else []
        self.cmd = cmd or raw_cmd or ["gh"]

    def run(self, args, input_text=None) -> str:
        assert_allowed(args)
        try:
            p = subprocess.run(self.cmd + [str(x) for x in args], input=input_text, capture_output=True, text=True,
                               timeout=180, encoding="utf-8", errors="replace")
        except FileNotFoundError:
            raise GhKanbanError("the GitHub CLI (`gh`) is not installed or not on PATH")
        if p.returncode != 0:
            msg = (p.stderr or p.stdout or "gh failed").strip()
            if "scope" in msg.lower() and "project" in msg.lower():
                raise ProjectScopeError(SCOPE_HINT)
            raise GhKanbanError(msg.splitlines()[0])
        return p.stdout

    def json(self, args):
        out = self.run(args)
        try:
            return json.loads(out)
        except ValueError as e:
            raise GhKanbanError(f"gh returned invalid JSON: {e}")

    def user(self) -> str:
        return self.run(["api", "user", "--jq", ".login"]).strip()

    def labels(self, repo) -> set:
        return {x["name"] for x in self.json(["label", "list", "--repo", repo, "--limit", "500", "--json", "name"])}

    def milestones(self, repo) -> dict:
        return {m["title"]: m["number"] for m in self.json(["api", f"repos/{repo}/milestones?state=all&per_page=100"])}

    def issues(self, repo) -> list:
        return self.json(["issue", "list", "--repo", repo, "--state", "all", "--limit", "1000",
                          "--json", "number,title,state,labels"])


# ─── rendering ─────────────────────────────────────────────────────────────

def prio_label(card) -> str:
    return "prio:" + str(card.meta.get("priority") or "Should").replace("'", "")


def labels_for(card) -> list:
    return [f"cp:{card.type}", prio_label(card), f"col:{card.status}"]


def issue_title(card) -> str:
    return f"[{card.id}] {card.title}"


def _split_body(card):
    """(content without the H1 and without History, history lines)."""
    text = card.body or ""
    history = ""
    if "\n## History" in text:
        text, history = text.split("\n## History", 1)
    elif text.startswith("## History"):
        text, history = "", text[len("## History"):]
    lines = text.splitlines()
    if lines and lines[0].startswith("# "):
        lines = lines[1:]
    return "\n".join(lines).strip(), history.strip()


def _children(all_, card_id) -> list:
    return sorted((c for c in all_.values() if str(c.meta.get("parent") or "") == card_id), key=lambda c: c.id)


def issue_body(card, all_, numbers) -> str:
    content, history = _split_body(card)
    out = [f"<!-- {MARK}:{card.id} -->",
           f"**{card.id}** · {card.type} · prioridade **{card.meta.get('priority') or 'Should'}** · coluna **{card.status}**"]
    parent = str(card.meta.get("parent") or "")
    if parent:
        n = numbers.get(parent)
        out.append(f"Parte de {parent}" + (f" (#{n})" if n else ""))
    out += ["", "---", "", content, ""]
    kids = _children(all_, card.id)
    if kids:
        out += ["## Filhos", ""]
        for k in kids:
            n = numbers.get(k.id)
            out.append(f"- [{'x' if k.status == '7-done' else ' '}] " + (f"#{n} " if n else "") + f"{k.id} {k.title}")
        out.append("")
    if history:
        out += ["<details><summary>Histórico</summary>", "", history, "", "</details>", ""]
    out += [f"_Espelho do cartão `.context/kanban/{card.status}/{card.id}.md`. A fonte é o arquivo: edite lá "
            "e rode `cp-backlog --github sync`._"]
    return "\n".join(out).strip() + "\n"


def iterations(context_dir) -> dict:
    out = {}
    for _, meta, _ in roadmap._load(context_dir, roadmap._ITERATION):
        goal = str(meta.get("goal") or "").strip()
        out[str(meta["id"])] = f"{meta['id']} · {goal}" if goal else str(meta["id"])
    return out


def milestone_of(card, all_, its):
    node, seen = card, set()
    while node is not None and node.id not in seen:
        seen.add(node.id)
        it = str(node.meta.get("iteration") or "")
        if it:
            return its.get(it)
        node = all_.get(str(node.meta.get("parent") or ""))
    return None


def desired(card, all_, numbers, its) -> dict:
    d = {"title": issue_title(card), "labels": labels_for(card), "milestone": milestone_of(card, all_, its),
         "state": "closed" if card.status == "7-done" else "open", "body": issue_body(card, all_, numbers)}
    d["hash"] = hashlib.sha1(json.dumps(d, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    return d


# ─── plan ──────────────────────────────────────────────────────────────────

def _label_spec(name):
    if name in COLORS:
        return (name, COLORS[name], "cp-backlog")
    return (name, COLUMN_COLOR, "coluna do quadro (cp-backlog)")


def build_plan(context_dir, repo, mapping, remote, only=None) -> dict:
    all_ = cards.load_all(context_dir)
    its = iterations(context_dir)
    known = {cid: int(v["issue"]) for cid, v in (mapping.get("cards") or {}).items()}
    adopted = {}
    for r in remote or []:
        m = CARD_TITLE.match(r.get("title", ""))
        if m and m.group(1) not in known:
            adopted[m.group(1)] = r
            known[m.group(1)] = int(r["number"])
    chosen = sorted((c for c in all_.values() if not only or c.id in only),
                    key=lambda c: (TYPE_ORDER.get(c.type, 3), c.id))
    issues, labels, miles = [], {}, []
    for c in chosen:
        d = desired(c, all_, known, its)
        info = (mapping.get("cards") or {}).get(c.id)
        op = {"id": c.id, "title": d["title"], "labels": d["labels"], "milestone": d["milestone"], "state": d["state"],
              "hash": d["hash"], "number": known.get(c.id)}
        if c.id in adopted:
            remote_open = str(adopted[c.id].get("state", "")).upper() == "OPEN"
            op["action"] = "close" if d["state"] == "closed" and remote_open else (
                "reopen" if d["state"] == "open" and not remote_open else "update")
            op["old_labels"] = [x["name"] for x in adopted[c.id].get("labels", [])]
        elif not info:
            op["action"] = "create"
        else:
            op["old_labels"] = list(info.get("labels") or [])
            if d["state"] == "closed" and info.get("state") != "closed":
                op["action"] = "close"
            elif d["state"] == "open" and info.get("state") == "closed":
                op["action"] = "reopen"
            elif info.get("hash") != d["hash"]:
                op["action"] = "update"
            else:
                op["action"] = "keep"
        issues.append(op)
        for name in d["labels"]:
            labels[name] = _label_spec(name)
        if d["milestone"] and d["milestone"] not in miles:
            miles.append(d["milestone"])
    ids = {c.id for c in all_.values()}
    orphans = sorted((cid, int(v["issue"])) for cid, v in (mapping.get("cards") or {}).items() if cid not in ids)
    return {"repo": repo, "ctx": str(context_dir), "labels": sorted(labels.values()), "milestones": miles,
            "issues": issues, "orphans": orphans}


def mapping_after(plan, numbers) -> dict:
    """The map as it would be once every operation of `plan` was applied, with the final issue numbers."""
    all_ = cards.load_all(plan["ctx"])
    its = iterations(plan["ctx"])
    out = {"repo": plan["repo"], "cards": {}}
    for op in plan["issues"]:
        d = desired(all_[op["id"]], all_, numbers, its)
        out["cards"][op["id"]] = {"issue": numbers[op["id"]], "hash": d["hash"], "state": d["state"], "labels": d["labels"]}
    return out


def format_plan(plan, login="") -> str:
    count = {}
    for op in plan["issues"]:
        count[op["action"]] = count.get(op["action"], 0) + 1
    lines = [f"Repositório: {plan['repo']}" + (f" · escrevendo como: {login}" if login else ""),
             "Issues: " + (", ".join(f"{n} {a}" for a, n in sorted(count.items())) or "nenhuma"),
             f"Labels a garantir: {len(plan['labels'])} · milestones: {len(plan['milestones'])}"]
    for op in plan["issues"]:
        if op["action"] != "keep":
            lines.append(f"- {op['action']:<7} {op['id']:<8} {op['title'][len(op['id']) + 3:][:70]}")
    for cid, n in plan["orphans"]:
        lines.append(f"- órfão   {cid} (#{n}): o cartão saiu do quadro; a Issue fica como está")
    return "\n".join(lines)


# ─── the map file ──────────────────────────────────────────────────────────

def map_path(context_dir) -> Path:
    return Path(context_dir) / MAP_RELATIVE


def load_map(context_dir) -> dict:
    p = map_path(context_dir)
    if p.is_file():
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except ValueError:
            raise GhKanbanError(f"{p} is not valid JSON")
    return {"cards": {}}


def save_map(context_dir, mapping) -> None:
    p = map_path(context_dir)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(mapping, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")


# ─── sync ──────────────────────────────────────────────────────────────────

def _issue_number(url: str) -> int:
    m = re.search(r"/issues/(\d+)\s*$", url.strip())
    if not m:
        raise GhKanbanError(f"could not read the issue number from: {url.strip()[:120]}")
    return int(m.group(1))


def sync_project(context_dir, repo, gh, owner, number, mapping, out=print) -> dict:
    """Mirror the card column into a Project v2: the `Coluna` field, one item per Issue, its option set."""
    number = str(number)
    pj = gh.json(["project", "view", number, "--owner", owner, "--format", "json"])
    pid = pj["id"]
    fields = gh.json(["project", "field-list", number, "--owner", owner, "--format", "json"]).get("fields", [])
    field = next((f for f in fields if f.get("name") == COLUMN_FIELD), None)
    if field is None:
        gh.run(["project", "field-create", number, "--owner", owner, "--name", COLUMN_FIELD,
                "--data-type", "SINGLE_SELECT", "--single-select-options", ",".join(cards.COLUMNS)])
        fields = gh.json(["project", "field-list", number, "--owner", owner, "--format", "json"]).get("fields", [])
        field = next(f for f in fields if f.get("name") == COLUMN_FIELD)
    options = {o["name"]: o["id"] for o in field.get("options", [])}
    missing = [c for c in cards.COLUMNS if c not in options]
    if missing:
        raise GhKanbanError(f"the Project field {COLUMN_FIELD} lacks the options {', '.join(missing)}; fix it in the Project settings")
    added = moved = 0
    for cid, info in sorted(mapping.get("cards", {}).items()):
        if not info.get("item"):
            item = gh.json(["project", "item-add", number, "--owner", owner, "--format", "json",
                            "--url", f"https://github.com/{repo}/issues/{info['issue']}"])
            info["item"] = item["id"]
            added += 1
    all_ = cards.load_all(context_dir)
    for cid, info in sorted(mapping.get("cards", {}).items()):
        if cid not in all_ or not info.get("item"):
            continue
        column = all_[cid].status
        if info.get("column") == column:
            continue
        gh.run(["project", "item-edit", "--id", info["item"], "--project-id", pid, "--field-id", field["id"],
                "--single-select-option-id", options[column]])
        info["column"] = column
        moved += 1
    mapping["project"] = {"owner": owner, "number": int(number)}
    save_map(context_dir, mapping)
    out(f"Project {owner}/{number}: {added} itens adicionados, {moved} colunas definidas." if (added or moved)
        else f"Project {owner}/{number}: já reflete o quadro.")
    return {"added": added, "moved": moved}


def sync(context_dir, repo, gh, *, yes=False, expect_user=None, only=None, out=print, project=None) -> dict:
    """Plan, and with `yes` apply, the mirror of the cards in `repo`. Returns the plan."""
    mapping = load_map(context_dir)
    if mapping.get("repo") and mapping["repo"] != repo:
        raise GhKanbanError(f"this board is already mirrored to {mapping['repo']}; refusing to write to {repo}")
    login = gh.user()
    if expect_user and login.lower() != expect_user.lower():
        raise GhKanbanError(f"logged in to GitHub as {login}, expected {expect_user}: nothing was written")
    remote = gh.issues(repo)
    plan = build_plan(context_dir, repo, mapping, remote, only)
    out(format_plan(plan, login))
    if not yes:
        out("Nada foi escrito. Rode de novo com --yes para aplicar.")
        return plan
    context.ensure_writable(context_dir)

    have = gh.labels(repo)
    for name, color, desc in plan["labels"]:
        if name not in have:
            gh.run(["label", "create", name, "--repo", repo, "--color", color, "--description", desc])
    milestones = gh.milestones(repo)
    for title in plan["milestones"]:
        if title not in milestones:
            gh.run(["api", f"repos/{repo}/milestones", "-f", f"title={title}", "-f", "description=cp-backlog"])

    mapping["repo"] = repo
    cardmap = mapping.setdefault("cards", {})
    remote_by_id = {CARD_TITLE.match(r["title"]).group(1): r for r in remote if CARD_TITLE.match(r.get("title", ""))}
    numbers = {cid: int(v["issue"]) for cid, v in cardmap.items()}
    for op in plan["issues"]:                       # adopted issues: start from what GitHub says
        if op["id"] not in cardmap and op["id"] in remote_by_id:
            r = remote_by_id[op["id"]]
            numbers[op["id"]] = int(r["number"])
            cardmap[op["id"]] = {"issue": int(r["number"]), "hash": "", "labels": [x["name"] for x in r.get("labels", [])],
                                 "state": "closed" if str(r.get("state", "")).upper() == "CLOSED" else "open"}
    all_ = cards.load_all(context_dir)
    its = iterations(context_dir)
    done = {"create": 0, "update": 0, "close": 0, "reopen": 0}

    for op in plan["issues"]:                       # pass 1: create what is missing, parents first
        if op["id"] in numbers:
            continue
        d = desired(all_[op["id"]], all_, numbers, its)
        args = ["issue", "create", "--repo", repo, "--title", d["title"], "--body-file", "-"]
        for label in d["labels"]:
            args += ["--label", label]
        if d["milestone"]:
            args += ["--milestone", d["milestone"]]
        n = _issue_number(gh.run(args, input_text=d["body"]))
        numbers[op["id"]] = n
        cardmap[op["id"]] = {"issue": n, "hash": "", "labels": d["labels"], "state": "open"}
        save_map(context_dir, mapping)
        done["create"] += 1

    for op in plan["issues"]:                       # pass 2: now every number is known, reconcile the rest
        card = all_[op["id"]]
        d = desired(card, all_, numbers, its)
        info = cardmap[op["id"]]
        n = numbers[op["id"]]
        if info.get("hash") != d["hash"]:
            args = ["issue", "edit", n, "--repo", repo, "--title", d["title"], "--body-file", "-"]
            old = {x for x in info.get("labels", []) if OWN_LABEL.match(x)}
            for label in sorted(set(d["labels"]) - set(info.get("labels", []))):
                args += ["--add-label", label]
            for label in sorted(old - set(d["labels"])):
                args += ["--remove-label", label]
            if d["milestone"]:
                args += ["--milestone", d["milestone"]]
            gh.run(args, input_text=d["body"])
            info["hash"], info["labels"] = d["hash"], d["labels"]
            if op["action"] != "create":
                done["update"] += 1
        if d["state"] == "closed" and info.get("state") != "closed":
            gh.run(["issue", "close", n, "--repo", repo, "--reason", "completed"])
            info["state"] = "closed"
            done["close"] += 1
        elif d["state"] == "open" and info.get("state") == "closed":
            gh.run(["issue", "reopen", n, "--repo", repo])
            info["state"] = "open"
            done["reopen"] += 1
        save_map(context_dir, mapping)
    plan["project"] = None
    if project:
        try:
            plan["project"] = sync_project(context_dir, repo, gh, project[0], project[1], mapping, out)
        except ProjectScopeError:
            plan["project"] = "refused"
            out("⚠ Project não atualizado: " + SCOPE_HINT)
    out("Aplicado: " + ", ".join(f"{v} {k}" for k, v in done.items() if v) if any(done.values()) else "Nada a fazer: o GitHub já reflete o quadro.")
    return plan


# ─── pull: the board's column back into the card ───────────────────────────

def pull(context_dir, gh, owner=None, number=None, *, yes=False, out=print) -> dict:
    """Move cards to the column set on the Project board, when only the board changed since the last sync.

    A card whose file also changed since the last sync is a conflict: nothing is moved, it is listed.
    """
    mapping = load_map(context_dir)
    proj = mapping.get("project") or {}
    owner, number = owner or proj.get("owner"), number or proj.get("number")
    if not (owner and number):
        raise GhKanbanError("no Project known: run `--github sync --project N --owner O` first or pass --project and --owner")
    data = gh.json(["project", "item-list", str(number), "--owner", owner, "--limit", "1000", "--format", "json"])
    board = {}
    for it in data.get("items", []):
        n = (it.get("content") or {}).get("number")
        if n is not None and it.get("coluna"):
            board[int(n)] = it["coluna"]
    all_ = cards.load_all(context_dir)
    moves, conflicts = [], []
    for cid, info in sorted((mapping.get("cards") or {}).items()):
        card = all_.get(cid)
        remote = board.get(int(info["issue"]))
        if card is None or remote is None or remote not in cards.COLUMNS or remote == card.status:
            continue
        synced = info.get("column")
        if remote == synced:
            continue                                   # the board did not change; the card did (a sync will carry it)
        (moves if card.status == synced else conflicts).append((cid, card.status, remote))
    for cid, src, dst in moves:
        out(f"- move     {cid:<8} {src} → {dst}")
    for cid, src, dst in conflicts:
        out(f"- conflito {cid:<8} cartão em {src}, board em {dst}: nada foi movido")
    if not moves and not conflicts:
        out("Nada a trazer: o board e os cartões estão de acordo.")
    elif not yes:
        out("Nada foi escrito. Rode de novo com --yes para aplicar.")
    if yes and moves:
        context.ensure_writable(context_dir)
        for cid, src, dst in moves:
            cards.move(context_dir, cid, dst, "moved on the GitHub board", actor="cp-backlog", views=False)
            mapping["cards"][cid]["column"] = dst
        save_map(context_dir, mapping)
        roadmap.regenerate_views(context_dir)
        out(f"Aplicado: {len(moves)} cartões movidos.")
    return {"moves": moves, "conflicts": conflicts}
