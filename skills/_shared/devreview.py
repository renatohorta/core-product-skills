"""cp-operation-devreview — pure logic (ADR-0023). Standard library only.

Turns GitHub PR data into per-author evidence. Nothing here talks to GitHub or to a
model: `ghcli.py` fetches, the agent reads (deep review), this module computes.

Sections: PR records and bots · post-merge signals · metrics and scores ·
sample · deep review (record) · secret redaction · reports.
"""
import fnmatch
import re
import statistics
from datetime import datetime, timedelta

VERSION = "0.1.0"
DIMENSIONS = ("correcao", "testes", "escopo", "revisao", "operacao", "disciplina")
DIM_LABEL = {"correcao": "Correção", "testes": "Testes que valem", "escopo": "Escopo e clareza",
             "revisao": "Revisão e colaboração", "operacao": "Segurança de operação",
             "disciplina": "Disciplina e regras"}
WEIGHTS = {"correcao": 25, "testes": 20, "escopo": 15, "revisao": 15, "operacao": 15, "disciplina": 10}
MIN_PRS = 5
HOTFIX_DAYS = 7
REVERT_DAYS = 30
BOT_NAMES = ("dependabot", "renovate", "github-actions", "copilot-swe-agent")
AI_RE = re.compile(r"co-authored-by:[^\n]*\b(claude|copilot|cursor|gpt|gemini|codex)\b", re.I)
LOCK_RE = re.compile(r"(package-lock\.json|yarn\.lock|poetry\.lock|pnpm-lock\.yaml|Pipfile\.lock|go\.sum"
                     r"|\.min\.\w+|/migrations/|/generated/|__generated__)")
TEST_RE = re.compile(r"(^|/)(tests?|__tests__|spec)/|(_test|\.test|\.spec)\.\w+$|(^|/)test_\w+\.\w+$")
CODE_EXT = (".py", ".js", ".mjs", ".ts", ".tsx", ".jsx", ".java", ".kt", ".go", ".rb", ".php", ".cs", ".rs")
CARD_REF_RE = re.compile(r"\b(?:FT|ST|TK|BUG|EP)-\d+\b|\b[A-Z]{2,}-\d+\b|(?:closes|fixes|resolves)\s+#\d+", re.I)
FIX_TITLE_RE = re.compile(r"\b(fix|hotfix)\b|BUG-\d+", re.I)


# ─── PR records and bots ───────────────────────────────────────────────────

def parse_time(value):
    if not value:
        return None
    return datetime.fromisoformat(value.replace("Z", "+00:00")).replace(tzinfo=None)


def is_bot(login, typename=None, excludes=()) -> bool:
    low = (login or "").lower()
    if typename == "Bot" or low.endswith("[bot]"):
        return True
    if any(low.startswith(b) for b in BOT_NAMES):
        return True
    return any(fnmatch.fnmatch(low, e.lower()) for e in excludes)


def _nodes(value):
    return [n for n in ((value or {}).get("nodes") or []) if n]


def normalize_pr(node: dict) -> dict:
    """Flatten a GraphQL PullRequest node into the record stored in the cache."""
    author = node.get("author") or {}
    state = "merged" if node.get("mergedAt") else ("closed" if node.get("state") == "CLOSED" else "open")
    commits = []
    for n in _nodes(node.get("commits")):
        c = n.get("commit") or {}
        roll = c.get("statusCheckRollup") or {}
        commits.append({"oid": c.get("oid", ""), "message": (c.get("message") or "")[:1000],
                        "authors": [((a.get("user") or {}).get("login")) for a in _nodes(c.get("authors"))
                                    if (a.get("user") or {}).get("login")],
                        "ci": roll.get("state")})
    reviews = [{"state": r.get("state"), "author": (r.get("author") or {}).get("login"),
                "at": r.get("submittedAt"), "body_len": len(r.get("body") or "")}
               for r in _nodes(node.get("reviews"))]
    threads = []
    for t in _nodes(node.get("reviewThreads")):
        first = (_nodes(t.get("comments")) or [{}])[0]
        threads.append({"resolved": bool(t.get("isResolved")),
                        "author": (first.get("author") or {}).get("login")})
    return {
        "repo": (node.get("repository") or {}).get("nameWithOwner", ""),
        "number": node.get("number"), "url": node.get("url", ""), "title": node.get("title", ""),
        "body": (node.get("body") or "")[:4000],
        "author": author.get("login"), "author_is_bot": is_bot(author.get("login"), author.get("__typename")),
        "state": state, "created": node.get("createdAt"), "merged": node.get("mergedAt"),
        "closed": node.get("closedAt"), "updated": node.get("updatedAt"),
        "base": node.get("baseRefName"), "head": node.get("headRefName"),
        "additions": node.get("additions") or 0, "deletions": node.get("deletions") or 0,
        "files": [{"path": f.get("path", ""), "additions": f.get("additions") or 0,
                   "deletions": f.get("deletions") or 0} for f in _nodes(node.get("files"))],
        "commits": commits, "reviews": reviews, "threads": threads,
        "labels": [l.get("name") for l in _nodes(node.get("labels"))],
        "merged_by": (node.get("mergedBy") or {}).get("login"),
        "ai_coauthored": any(AI_RE.search(c["message"]) for c in commits),
    }


def pr_key(p) -> tuple:
    return (p["repo"], p["number"])


def is_test_path(path: str) -> bool:
    return bool(TEST_RE.search(path))


def is_code_path(path: str) -> bool:
    return path.endswith(CODE_EXT) and not is_test_path(path)


def lines_changed(p) -> int:
    files = [f for f in p.get("files") or [] if not LOCK_RE.search(f["path"])]
    if files:
        return sum(f["additions"] + f["deletions"] for f in files)
    return (p.get("additions") or 0) + (p.get("deletions") or 0)


# ─── post-merge signals ────────────────────────────────────────────────────

def _paths(p) -> set:
    return {f["path"] for f in p.get("files") or [] if not LOCK_RE.search(f["path"])}


def _revert_target_title(title: str):
    m = re.match(r'^\s*Revert\s+"(.*)"\s*$', title or "")
    return m.group(1).strip() if m else None


def post_merge_signals(prs, bug_cards) -> dict:
    """Per merged PR: reverted_by, hotfix_by, bugs, ci_first. Attributed to the PR that broke."""
    sig = {pr_key(p): {"reverted_by": [], "hotfix_by": [], "bugs": [], "ci_first": _ci_first(p)}
           for p in prs}
    merged = [p for p in prs if p["state"] == "merged"]
    by_repo = {}
    for p in prs:
        by_repo.setdefault(p["repo"], []).append(p)

    for rev in merged:
        target_title = _revert_target_title(rev["title"])
        rev_at = parse_time(rev["merged"])
        by_title = []
        for orig in by_repo[rev["repo"]]:
            if orig is rev or orig["state"] != "merged":
                continue
            o_at = parse_time(orig["merged"])
            if not (o_at <= rev_at <= o_at + timedelta(days=REVERT_DAYS)):
                continue
            if target_title and orig["title"].strip() == target_title:
                by_title.append(orig)
                continue
            oids = {c["oid"] for c in orig["commits"] if c["oid"]}
            for c in rev["commits"]:
                for sha in re.findall(r"This reverts commit ([0-9a-f]{7,40})", c["message"]):
                    if any(o.startswith(sha) or sha.startswith(o) for o in oids):
                        _flag_revert(sig, orig, rev)
        if by_title:  # several PRs may share a title: the latest merged before the revert is the target
            _flag_revert(sig, max(by_title, key=lambda o: parse_time(o["merged"])), rev)

    for orig in merged:
        paths = _paths(orig)
        o_at = parse_time(orig["merged"])
        if not paths:
            continue
        for fix in by_repo[orig["repo"]]:
            if fix is orig or fix["state"] != "merged" or _revert_target_title(fix["title"]):
                continue
            created = parse_time(fix["created"])
            if not (o_at < created <= o_at + timedelta(days=HOTFIX_DAYS)):
                continue
            if not FIX_TITLE_RE.search(fix["title"] or ""):
                continue
            if len(paths & _paths(fix)) / len(paths) > 0.5:
                sig[pr_key(orig)]["hotfix_by"].append(pr_key(fix))

    for card in bug_cards or []:
        text = card.get("root_cause", "")
        nums = {int(n) for n in re.findall(r"(?:#|/pull/)(\d+)", text)}
        shas = re.findall(r"\b[0-9a-f]{7,40}\b", text)
        for p in by_repo.get(card.get("repo"), []):
            hit = p["number"] in nums
            if not hit:
                for c in p["commits"]:
                    if c["oid"] and any(c["oid"].startswith(s) for s in shas):
                        hit = True
            if hit and card["id"] not in sig[pr_key(p)]["bugs"]:
                sig[pr_key(p)]["bugs"].append(card["id"])
    return sig


def _flag_revert(sig, orig, rev):
    if pr_key(rev) not in sig[pr_key(orig)]["reverted_by"]:
        sig[pr_key(orig)]["reverted_by"].append(pr_key(rev))


def _ci_first(p):
    if not p.get("commits"):
        return None
    state = p["commits"][0].get("ci")
    if state == "SUCCESS":
        return True
    if state in ("FAILURE", "ERROR"):
        return False
    return None


# ─── metrics and automatic scores ──────────────────────────────────────────

def _median(values):
    values = [v for v in values if v is not None]
    return statistics.median(values) if values else None


def _ratio(num, den):
    return None if not den else num / den


def _score_by(value, steps, default=1):
    """steps: [(threshold, score)] descending; first value >= threshold wins."""
    for threshold, score in steps:
        if value >= threshold:
            return score
    return default


def _entry(score, basis, n=0, confidence="media"):
    return {"score": score, "basis": basis, "n": n, "confidence": confidence}


NEEDS_READER = "sem evidência suficiente: requer leitura profunda (--sample / --record)"


def _desc_ok(p) -> bool:
    body = p.get("body") or ""
    return len(body) >= 80 and bool(CARD_REF_RE.search(body))


def _has_code(p) -> bool:
    return any(is_code_path(f["path"]) for f in p.get("files") or [])


def _has_test(p) -> bool:
    return any(is_test_path(f["path"]) for f in p.get("files") or [])


def author_metrics(prs, signals, now, min_prs=MIN_PRS) -> dict:
    """login -> record with counts, context, automatic scores and the PR evidence."""
    humans = [p for p in prs if not p["author_is_bot"] and p.get("author")]
    repo_lines, repo_ttm = {}, {}
    for p in humans:
        if p["state"] == "merged":
            repo_lines.setdefault(p["repo"], []).append(lines_changed(p))
            ttm = _ttm_hours(p)
            if ttm is not None:
                repo_ttm.setdefault(p["repo"], []).append(ttm)
    repo_line_median = {r: _median(v) for r, v in repo_lines.items()}
    repo_ttm_median = {r: _median(v) for r, v in repo_ttm.items()}

    by_author = {}
    for p in humans:
        by_author.setdefault(p["author"], []).append(p)

    reviews_by = {}
    for p in humans:
        for r in p.get("reviews") or []:
            if r.get("author") and r["author"] != p["author"]:
                row = reviews_by.setdefault(r["author"], [0, 0])
                row[0] += 1
                if r.get("body_len", 0) >= 40 or r.get("state") == "CHANGES_REQUESTED":
                    row[1] += 1

    out = {}
    for login, mine in sorted(by_author.items()):
        merged = [p for p in mine if p["state"] == "merged"]
        closed = [p for p in mine if p["state"] == "closed"]
        opened = [p for p in mine if p["state"] == "open"]
        sig = lambda p: signals.get(pr_key(p), {})
        reverted = [p for p in merged if sig(p).get("reverted_by")]
        hotfixed = [p for p in merged if sig(p).get("hotfix_by")]
        bugged = [p for p in merged if sig(p).get("bugs")]
        incident_prs = {pr_key(p) for p in reverted} | {pr_key(p) for p in bugged}
        ci = [sig(p).get("ci_first") for p in merged if sig(p).get("ci_first") is not None]
        code_prs = [p for p in merged if _has_code(p)]
        thread_rows = [t for p in merged for t in p.get("threads") or []]
        sizes = [lines_changed(p) for p in merged]
        ttms = [_ttm_hours(p) for p in merged]
        rl = _median([repo_line_median.get(p["repo"]) for p in merged])
        rt = _median([repo_ttm_median.get(p["repo"]) for p in merged])
        rec = {
            "login": login, "n_merged": len(merged), "n_closed": len(closed), "n_open": len(opened),
            "repos": sorted({p["repo"] for p in mine}), "insufficient": len(merged) < min_prs,
            "metrics": {
                "reverted": len(reverted), "hotfix": len(hotfixed), "bugs_pointed": len(bugged),
                "incidents": len(incident_prs),
                "hotfix_rate": _ratio(len(hotfixed), len(merged)),
                "ci_first_pass": _ratio(sum(1 for v in ci if v), len(ci)),
                "tests_with_code": _ratio(sum(1 for p in code_prs if _has_test(p)), len(code_prs)),
                "code_prs": len(code_prs),
                "desc_ok": _ratio(sum(1 for p in merged if _desc_ok(p)), len(merged)),
                "size_median": _median(sizes), "threads": len(thread_rows),
                "threads_resolved": _ratio(sum(1 for t in thread_rows if t["resolved"]), len(thread_rows)),
                "changes_requested": sum(1 for p in merged for r in p.get("reviews") or []
                                         if r.get("state") == "CHANGES_REQUESTED"),
            },
            "context": {
                "ttm_median_h": _median(ttms),
                "size_vs_repo": _ratio(_median(sizes), rl) if rl else None,
                "ttm_vs_repo": _ratio(_median(ttms), rt) if rt else None,
                "open_gt14": sum(1 for p in opened if _age_days(p, now) > 14),
                "ai_share": _ratio(sum(1 for p in merged if p["ai_coauthored"]), len(merged)),
                "types": _types(merged),
                "reviews_given": reviews_by.get(login, [0, 0])[0],
                "reviews_substantive": reviews_by.get(login, [0, 0])[1],
            },
            "problem_prs": [], "exemplary_prs": [], "scores": {},
        }
        rec["problem_prs"] = _problem_prs(merged, signals)
        rec["exemplary_prs"] = _exemplary_prs(merged, signals)
        if not rec["insufficient"]:
            rec["scores"] = _auto_scores(rec)
            rec["overall"] = overall(rec["scores"])
        out[login] = rec
    return out


def _ttm_hours(p):
    a, b = parse_time(p.get("created")), parse_time(p.get("merged"))
    return None if not (a and b) else max((b - a).total_seconds() / 3600, 0)


def _age_days(p, now):
    created = parse_time(p.get("created"))
    return 0 if not created else (now - created).days


def _types(prs) -> dict:
    out = {}
    for p in prs:
        m = re.match(r"^\s*(\w+)[(:!]", p.get("title") or "")
        kind = m.group(1).lower() if m else "outro"
        out[kind] = out.get(kind, 0) + 1
    return out


def _problem_prs(merged, signals):
    rows = []
    for p in merged:
        s = signals.get(pr_key(p), {})
        reasons = []
        if s.get("reverted_by"):
            reasons.append("revertido por " + ", ".join(f"#{n}" for _, n in s["reverted_by"]))
        if s.get("bugs"):
            reasons.append("bug apontado: " + ", ".join(s["bugs"]))
        if s.get("hotfix_by"):
            reasons.append("correção às pressas em " + ", ".join(f"#{n}" for _, n in s["hotfix_by"]))
        if reasons:
            rows.append({"repo": p["repo"], "number": p["number"], "url": p["url"],
                         "title": p["title"], "reasons": reasons})
    return rows


def _exemplary_prs(merged, signals):
    good = []
    for p in merged:
        s = signals.get(pr_key(p), {})
        if s.get("reverted_by") or s.get("bugs") or s.get("hotfix_by"):
            continue
        if _has_code(p) and not _has_test(p):
            continue
        if _desc_ok(p) and lines_changed(p) <= 400:
            good.append(p)
    good.sort(key=lambda p: (lines_changed(p), p["number"]))
    return [{"repo": p["repo"], "number": p["number"], "url": p["url"], "title": p["title"],
             "reasons": ["descrição com card, teste junto, tamanho contido"]} for p in good[:3]]


def _auto_scores(rec) -> dict:
    m = rec["metrics"]
    n = rec["n_merged"]
    scores = {}
    inc = m["incidents"]
    if inc == 0:
        s = 5 if (m["hotfix_rate"] or 0) <= 0.15 else 4
    else:
        s = {1: 3, 2: 2}.get(inc, 1)
    scores["correcao"] = _entry(
        s, f"{m['reverted']} revert(s), {m['bugs_pointed']} bug(s) apontado(s), "
           f"{m['hotfix']} correção(ões) às pressas em {n} PRs", n, "media")

    if m["code_prs"] >= 3 and m["tests_with_code"] is not None:
        st = _score_by(m["tests_with_code"], [(0.9, 4), (0.7, 3), (0.5, 2)])
        scores["testes"] = _entry(
            st, f"{m['tests_with_code']:.0%} dos PRs de código trazem teste (teto 4 sem leitura profunda)",
            m["code_prs"], "baixa")
    else:
        scores["testes"] = _entry(None, "sem evidência suficiente: menos de 3 PRs de código", m["code_prs"])

    size = m["size_median"] or 0
    size_score = 5 if size <= 200 else 4 if size <= 400 else 3 if size <= 800 else 2 if size <= 1500 else 1
    desc_score = _score_by(m["desc_ok"] or 0, [(0.9, 5), (0.7, 4), (0.5, 3), (0.3, 2)])
    scores["escopo"] = _entry(
        int((size_score + desc_score) / 2 + 0.5),
        f"mediana de {int(size)} linhas; {(m['desc_ok'] or 0):.0%} com descrição e card", n, "media")

    if m["threads"] >= 3:
        scores["revisao"] = _entry(
            _score_by(m["threads_resolved"], [(0.9, 5), (0.75, 4), (0.5, 3), (0.25, 2)]),
            f"{m['threads_resolved']:.0%} das {m['threads']} threads resolvidas", m["threads"], "media")
    else:
        scores["revisao"] = _entry(None, "sem evidência suficiente: menos de 3 threads de revisão", m["threads"])
    scores["operacao"] = _entry(None, NEEDS_READER)
    scores["disciplina"] = _entry(None, NEEDS_READER)
    return scores


def overall(scores) -> dict:
    scored = {d: e["score"] for d, e in scores.items() if e.get("score") is not None}
    total = sum(WEIGHTS[d] for d in scored)
    if not total:
        return {"score": None, "coverage": 0}
    return {"score": sum(WEIGHTS[d] * s for d, s in scored.items()) / total, "coverage": total}


# ─── cache and window ──────────────────────────────────────────────────────

def repo_cache_dir(root, repo: str):
    from pathlib import Path
    return Path(root) / "cache" / repo.replace("/", "__")


def write_pr(root, p: dict) -> None:
    import json
    d = repo_cache_dir(root, p["repo"])
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{p['number']}.json").write_text(json.dumps(p, ensure_ascii=False), encoding="utf-8")


def load_prs(root, repos=None) -> list:
    import json
    from pathlib import Path
    base = Path(root) / "cache"
    out = []
    if not base.is_dir():
        return out
    for d in sorted(base.iterdir()):
        if not d.is_dir():
            continue
        for f in sorted(d.glob("*.json")):
            if f.name.startswith("_"):
                continue
            p = json.loads(f.read_text(encoding="utf-8"))
            if repos is None or p["repo"] in repos:
                out.append(p)
    return out


def load_bug_cards(root, repos=None) -> list:
    import json
    from pathlib import Path
    out = []
    for f in sorted((Path(root) / "cache").glob("*/_bugcards.json")):
        for c in json.loads(f.read_text(encoding="utf-8")):
            if repos is None or c["repo"] in repos:
                out.append(c)
    return out


def in_window(p: dict, desde: str, ate: str) -> bool:
    """Merged PRs by merge date, closed-unmerged by close date, open PRs always."""
    if p["state"] == "open":
        return True
    when = parse_time(p["merged"] if p["state"] == "merged" else p["closed"])
    if not when:
        return False
    start = datetime.fromisoformat(desde)
    end = datetime.fromisoformat(ate) + timedelta(days=1)
    return start <= when < end


# ─── secret redaction ──────────────────────────────────────────────────────

SECRET_RES = [
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}"),
    re.compile(r"\bsk-[A-Za-z0-9_-]{20,}"),
    re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}"),
    re.compile(r"""(?i)\b(?:password|passwd|secret|token|api[_-]?key)\s*[=:]\s*[^\s"',;]{6,}"""),
]
REDACTED = "[REDACTED]"


def has_secret(text: str) -> bool:
    return any(r.search(text or "") for r in SECRET_RES)


def redact(text: str) -> str:
    for r in SECRET_RES:
        text = r.sub(REDACTED, text or "")
    return text


# ─── reports ───────────────────────────────────────────────────────────────

WHAT_IT_DOES_NOT_SEE = [
    "pair programming e mentoria",
    "desenho de arquitetura e decisões fora de PR",
    "suporte a incidentes",
    "trabalho fora do GitHub",
]
ACTIONS = {
    "correcao": "Nos próximos 5 PRs, descrever o plano de volta e rodar o fluxo alterado antes do merge; meta: 0 reverts e 0 correções às pressas.",
    "testes": "Em todo PR que muda comportamento, incluir um teste que falharia sem a mudança; em bug, citar o ID no nome do teste.",
    "escopo": "Manter PRs abaixo de 400 linhas e uma coisa só; toda descrição diz o quê, por quê, como testou e liga o card.",
    "revisao": "Responder cada thread de revisão com mudança de código ou justificativa antes do merge; meta: 90% resolvidas.",
    "operacao": "Em PR de banco ou carga longa, registrar migração segura, controle para desligar, modo de teste e plano de volta.",
    "disciplina": "Seguir o template de PR e as regras do CLAUDE.md do repositório; nunca commitar segredo ou dado pessoal.",
}


def _fmt(value, nd=2):
    return "n/d" if value is None else (f"{value:.{nd}f}" if isinstance(value, float) else str(value))


def _pct(value):
    return "n/d" if value is None else f"{value:.0%}"


def _link(item) -> str:
    return f"[{item['repo']}#{item['number']}]({item['url']}) — {redact(item['title'])}"


def render_dev(rec: dict, cfg: dict, deep: dict = None) -> str:
    """Markdown report of one developer. `deep` = {'findings': [...], 'pending': [...], 'reviewed': n}."""
    login = rec["login"]
    L = [f"# {login} — avaliação de PRs ({cfg['desde']} a {cfg['ate']})", "",
         "> Feedback e plano de desenvolvimento. Não é critério único de promoção, desligamento ou remuneração. "
         "Você pode contestar qualquer achado.", ""]
    if rec["insufficient"]:
        L += ["## Resumo", "",
              f"- Amostra insuficiente: {rec['n_merged']} PR(s) com merge na janela (mínimo {MIN_PRS}).",
              "- Não há nota; abaixo está só a evidência disponível.",
              "- Nenhuma tendência calculada.", ""]
    else:
        scores = rec["scores"]
        scored = {d: e["score"] for d, e in scores.items() if e.get("score") is not None}
        best = max(scored, key=lambda d: (scored[d], -DIMENSIONS.index(d)))
        worst = min(scored, key=lambda d: (scored[d], DIMENSIONS.index(d)))
        L += ["## Resumo", "",
              f"- Ponto mais forte: {DIM_LABEL[best]} (nota {scored[best]}).",
              f"- Ponto a desenvolver: {DIM_LABEL[worst]} (nota {scored[worst]}).",
              f"- Tendência: {rec.get('trend', 'estável')}.", "",
              "## Notas", "", "| Dimensão | Nota | PRs | Confiança | Base |", "|---|---|---|---|---|"]
        for d in DIMENSIONS:
            e = scores[d]
            L.append(f"| {DIM_LABEL[d]} | {'sem evidência suficiente' if e['score'] is None else e['score']} "
                     f"| {e.get('n', 0)} | {e.get('confidence', '')} | {redact(e['basis'])} |")
        ov = rec["overall"]
        L += ["", f"Nota geral: {_fmt(ov['score'])} (cobre {ov['coverage']}% dos pesos).", ""]
    L += ["## Evidências", "", "### PRs exemplares", ""]
    L += [f"- {_link(x)}" for x in rec["exemplary_prs"]] or ["- nenhum PR atendeu todos os critérios na janela"]
    L += ["", "### PRs com problema", ""]
    probs = [f"- {_link(x)}: {'; '.join(x['reasons'])}" for x in rec["problem_prs"][:3]]
    for f in (deep or {}).get("findings", [])[:3]:
        probs.append(f"- [{f['repo']}#{f['pr']}]({f['url']}) ({f['id']}): {f['severidade']}, {f['dimensao']}: "
                     f"{redact(f['descricao'])}")
    L += probs or ["- nenhum"]
    pend = (deep or {}).get("pending", [])
    if pend:
        L += ["", "### A confirmar", ""]
        L += [f"- [{f['repo']}#{f['pr']}]({f['url']}) ({f['id']}): {f['severidade']}: {redact(f['descricao'])}"
              for f in pend]
    L += ["", "## Plano de desenvolvimento", ""]
    L += [f"- [ ] {a}" for a in _plan(rec)]
    m, c = rec["metrics"], rec["context"]
    L += ["", "## Contexto (sem nota)", "",
          f"- PRs: {rec['n_merged']} com merge, {rec['n_closed']} fechados sem merge, {rec['n_open']} abertos "
          f"({c['open_gt14']} há mais de 14 dias); repositórios: {', '.join(rec['repos'])}.",
          f"- Tempo até o merge (mediana): {_fmt(c['ttm_median_h'], 1)} h; tamanho vs mediana do repositório: "
          f"{_fmt(c['size_vs_repo'])}x.",
          f"- Tipos: {', '.join(f'{k} {v}' for k, v in sorted(c['types'].items())) or 'n/d'}.",
          f"- PRs com coautoria de IA: {_pct(c['ai_share'])}.",
          f"- Revisões feitas em PRs de outros: {c['reviews_given']} ({c['reviews_substantive']} com substância).",
          f"- CI verde na 1ª execução: {_pct(m['ci_first_pass'])}.", ""]
    return "\n".join(L)


def _plan(rec) -> list:
    if rec["insufficient"]:
        return ["Chegar a 5 PRs com merge na janela para que a avaliação tenha nota.",
                "Em cada PR, descrever o quê, por quê, como testou e ligar o card."]
    scored = [(e["score"], DIMENSIONS.index(d), d) for d, e in rec["scores"].items() if e.get("score") is not None]
    scored.sort()
    picks = [ACTIONS[d] for s, _, d in scored if s <= 3][:3]
    for s, _, d in scored:
        if len(picks) >= 2:
            break
        if ACTIONS[d] not in picks:
            picks.append(ACTIONS[d])
    if len(picks) < 2:
        picks.append("Registrar no PR o que deu certo e compartilhar a prática com o time.")
    return picks[:3]


def render_org(records: dict, cfg: dict, repo_stats: dict, ranking=False, anonymize=False) -> str:
    scored = {k: r for k, r in records.items() if not r["insufficient"]}
    L = [f"# Organização — avaliação de PRs ({cfg['desde']} a {cfg['ate']})", "",
         f"Autores avaliados: {len(scored)}; com amostra insuficiente: {len(records) - len(scored)}.", "",
         "## Distribuição das notas por dimensão", "", "| Dimensão | 1 | 2 | 3 | 4 | 5 | sem evidência |",
         "|---|---|---|---|---|---|---|"]
    for d in DIMENSIONS:
        cells = [0] * 6
        for r in scored.values():
            s = r["scores"][d]["score"]
            cells[5 if s is None else s - 1] += 1
        L.append(f"| {DIM_LABEL[d]} | " + " | ".join(str(c) for c in cells) + " |")
    L += ["", "## Por repositório", "", "| Repositório | PRs com merge | Reverts | Correções às pressas | CI visível |",
          "|---|---|---|---|---|"]
    for repo, s in sorted(repo_stats.items()):
        L.append(f"| {repo} | {s['merged']} | {s['reverted']} | {s['hotfix']} | {'sim' if s['ci_seen'] else 'não'} |")
    L += ["", "## Padrões recorrentes", ""]
    patterns = _patterns(scored, repo_stats)
    L += [f"- {p}" for p in patterns] or ["- nenhum padrão atingiu 3 autores"]
    if ranking:
        names = {login: f"dev-{i:02d}" for i, login in enumerate(sorted(scored), 1)} if anonymize else {}
        order = sorted(scored.values(), key=lambda r: -(r["overall"]["score"] or 0))
        L += ["", "## Ranking", "",
              "> Aviso: a nota nunca é usada sozinha em decisão de pessoal; é feedback com contexto "
              "(projeto, papel, senioridade, prioridades impostas).", "", "| Pessoa | Nota geral | Cobertura |",
              "|---|---|---|"]
        for r in order:
            L.append(f"| {names.get(r['login'], r['login'])} | {_fmt(r['overall']['score'])} | {r['overall']['coverage']}% |")
    return "\n".join(L) + "\n"


def _patterns(scored, repo_stats) -> list:
    out = []
    low_tests = [r for r in scored.values() if r["metrics"]["tests_with_code"] is not None
                 and r["metrics"]["tests_with_code"] < 0.5]
    if len(low_tests) >= 3:
        out.append(f"{len(low_tests)} autores entregam PRs de código sem teste em mais da metade dos casos: "
                   "pede regra de CI ou item no template de PR.")
    low_desc = [r for r in scored.values() if (r["metrics"]["desc_ok"] or 0) < 0.5]
    if len(low_desc) >= 3:
        out.append(f"{len(low_desc)} autores abrem PRs sem descrição ou sem card ligado: pede template de PR.")
    for repo, s in sorted(repo_stats.items()):
        if s["merged"] >= 5 and not s["ci_seen"]:
            out.append(f"{repo} não mostra resultado de CI em nenhum PR: sem CI ou checks fora do GitHub.")
    return out


def render_method(cfg: dict, repos: list, counts: dict, contests: list, now: str) -> str:
    L = ["# Método", "", f"Skill cp-operation-devreview {VERSION}, gerado em {now}.", "",
         "## Escopo", "",
         f"- Janela: {cfg['desde']} a {cfg['ate']} (PRs com merge pela data de merge; fechados sem merge pela data de "
         "fechamento; abertos sempre).",
         f"- Origem: {cfg.get('org') or cfg.get('repo')}; repositórios: {', '.join(repos) or 'nenhum'}.",
         f"- Filtros: autores {cfg.get('autores') or 'todos'}; excluídos {cfg.get('excluir_autores') or 'bots'}.",
         f"- PRs lidos: {counts['prs']}; autores avaliados: {counts['authors']}; "
         f"com amostra insuficiente: {counts['insufficient']}.", "",
         "## Critérios", "",
         "- Seis dimensões, notas de 1 a 5 com âncoras em `references/rubrica.md`; pesos "
         + ", ".join(f"{DIM_LABEL[d]} {WEIGHTS[d]}%" for d in DIMENSIONS) + ".",
         f"- Nota só com {MIN_PRS} ou mais PRs com merge. Sem dado, \"sem evidência suficiente\".",
         "- Métricas comparadas com a mediana do repositório (tamanho e tempo até o merge).",
         "- Aproximações: correção às pressas usa sobreposição de arquivos (mais de 50%), não de linhas; "
         "não há `git blame`, então código antigo apenas tocado pode ser atribuído ao PR; merges com bypass "
         "de proteção não são vistos; bug apontado só existe em repositórios com `.context/kanban`.", "",
         "## O que a ferramenta não vê", ""]
    L += [f"- {x}" for x in WHAT_IT_DOES_NOT_SEE]
    L += ["", "## Contestações", ""]
    L += [f"- {c['finding']}: {c['status']} — {redact(c['reason'])}" for c in contests] or ["- nenhuma"]
    L += ["", "## Privacidade", "",
          "- Relatórios locais; nada foi escrito no GitHub nem enviado para fora desta máquina.",
          "- Nenhum valor de segredo é copiado: trechos que parecem segredo viram `[REDACTED]`."]
    return "\n".join(L) + "\n"


def trend(merged, signals, desde: str, ate: str) -> str:
    """Compare problem PRs in the first and the second half of the window."""
    start = datetime.fromisoformat(desde)
    mid = start + (datetime.fromisoformat(ate) + timedelta(days=1) - start) / 2
    first = second = 0
    for p in merged:
        s = signals.get(pr_key(p), {})
        if s.get("reverted_by") or s.get("bugs") or s.get("hotfix_by"):
            if parse_time(p["merged"]) < mid:
                first += 1
            else:
                second += 1
    if second < first:
        return "melhorando (menos problemas na 2ª metade da janela)"
    if second > first:
        return "piorando (mais problemas na 2ª metade da janela)"
    return "estável"


def repo_stats(prs, signals) -> dict:
    out = {}
    for p in prs:
        if p["author_is_bot"] or p["state"] != "merged":
            continue
        s = signals.get(pr_key(p), {})
        row = out.setdefault(p["repo"], {"merged": 0, "reverted": 0, "hotfix": 0, "ci_seen": False})
        row["merged"] += 1
        row["reverted"] += 1 if s.get("reverted_by") else 0
        row["hotfix"] += 1 if s.get("hotfix_by") else 0
        row["ci_seen"] = row["ci_seen"] or s.get("ci_first") is not None
    return out


# ─── sample for the deep read ──────────────────────────────────────────────

def _stable(p) -> str:
    import hashlib
    return hashlib.sha1(f"{p['repo']}#{p['number']}".encode()).hexdigest()


def _kind(p) -> str:
    m = re.match(r"^\s*(\w+)[(:!]", p.get("title") or "")
    k = (m.group(1).lower() if m else "")
    return "fix" if k in ("fix", "hotfix") else "feat" if k == "feat" else "outro"


def _size_class(p) -> str:
    n = lines_changed(p)
    return "P" if n <= 100 else "M" if n <= 400 else "G"


def flag_reasons(p, signals) -> list:
    s = signals.get(pr_key(p), {})
    out = []
    if s.get("reverted_by"):
        out.append("revertido")
    if s.get("hotfix_by"):
        out.append("correção às pressas")
    if s.get("bugs"):
        out.append("bug apontado")
    return out


def sample_prs(window, signals, per_author=8, max_total=150, min_prs=MIN_PRS) -> list:
    """[(pr, reasons)] — flagged PRs first, then strata (kind x size) round-robin, stable order."""
    by_author = {}
    for p in window:
        if p["state"] == "merged" and not p["author_is_bot"] and p.get("author"):
            by_author.setdefault(p["author"], []).append(p)
    lists = []
    for login in sorted(by_author):
        mine = by_author[login]
        if len(mine) < min_prs:
            continue
        flagged = sorted((p for p in mine if flag_reasons(p, signals)), key=_stable)
        rest = [p for p in mine if p not in flagged]
        strata = {}
        for p in sorted(rest, key=_stable):
            strata.setdefault((_kind(p), _size_class(p)), []).append(p)
        picked = list(flagged)
        keys = sorted(strata)
        while len(picked) < per_author and any(strata.values()):
            for k in keys:
                if strata[k] and len(picked) < per_author:
                    picked.append(strata[k].pop(0))
        lists.append(picked)
    out, i = [], 0
    while len(out) < max_total and any(i < len(l) for l in lists):
        for l in lists:
            if i < len(l) and len(out) < max_total:
                out.append((l[i], flag_reasons(l[i], signals)))
        i += 1
    return out


# ─── deep review (record) ──────────────────────────────────────────────────

SPEC_VERDICTS = ("entregou", "parcial", "nao_entregou", "sem_card")
QUALITY_VERDICTS = ("aprovado", "aprovado_com_ressalvas", "reprovado")
SEVERITIES = ("critico", "alto", "medio", "baixo")
TRI = ("sim", "nao", "n/a")
OP_FIELDS = ("migracao_segura", "controle", "modo_de_teste", "plano_de_volta")
CONFIDENCE = {"alta": 3, "media": 2, "baixa": 1}
REVIEW_SCHEMA = """{
  "repo": "org/repo", "pr": 123,
  "veredito_spec": "entregou|parcial|nao_entregou|sem_card",
  "veredito_qualidade": "aprovado|aprovado_com_ressalvas|reprovado",
  "achados": [{"severidade": "critico|alto|medio|baixo", "dimensao": "correcao|testes|escopo|revisao|operacao|disciplina",
               "arquivo": "path", "linha": 10, "descricao": "...", "evidencia": "...",
               "verificacao": "confirmado|refutado|plausivel   (obrigatório em critico e alto)"}],
  "testes": {"tem_teste": true, "falharia_sem_a_mudanca": "sim|nao|incerto", "regressao_do_bug": "sim|nao|n/a"},
  "operacao": {"migracao_segura": "sim|nao|n/a", "controle": "sim|nao|n/a", "modo_de_teste": "sim|nao|n/a", "plano_de_volta": "sim|nao|n/a"},
  "confianca": "alta|media|baixa"
}"""


def validate_review(r) -> list:
    """Every problem of one review object (empty list = valid)."""
    if not isinstance(r, dict):
        return ["a leitura deve ser um objeto JSON"]
    e = []
    if not isinstance(r.get("repo"), str) or "/" not in r.get("repo", ""):
        e.append("repo: 'org/nome' obrigatório")
    if not isinstance(r.get("pr"), int) or isinstance(r.get("pr"), bool):
        e.append("pr: número inteiro obrigatório")
    if r.get("veredito_spec") not in SPEC_VERDICTS:
        e.append(f"veredito_spec: um de {', '.join(SPEC_VERDICTS)}")
    if r.get("veredito_qualidade") not in QUALITY_VERDICTS:
        e.append(f"veredito_qualidade: um de {', '.join(QUALITY_VERDICTS)}")
    if r.get("confianca") not in CONFIDENCE:
        e.append("confianca: alta, media ou baixa")
    t = r.get("testes")
    if not isinstance(t, dict):
        e.append("testes: objeto obrigatório")
    else:
        if not isinstance(t.get("tem_teste"), bool):
            e.append("testes.tem_teste: true ou false")
        if t.get("falharia_sem_a_mudanca") not in ("sim", "nao", "incerto"):
            e.append("testes.falharia_sem_a_mudanca: sim, nao ou incerto")
        if t.get("regressao_do_bug") not in TRI:
            e.append("testes.regressao_do_bug: sim, nao ou n/a")
    o = r.get("operacao")
    if not isinstance(o, dict):
        e.append("operacao: objeto obrigatório")
    else:
        for k in OP_FIELDS:
            if o.get(k) not in TRI:
                e.append(f"operacao.{k}: sim, nao ou n/a")
    a = r.get("achados")
    if not isinstance(a, list):
        e.append("achados: lista obrigatória (pode ser vazia)")
        a = []
    for i, f in enumerate(a, 1):
        tag = f"achados[{i}]"
        if not isinstance(f, dict):
            e.append(f"{tag}: objeto obrigatório")
            continue
        if f.get("severidade") not in SEVERITIES:
            e.append(f"{tag}.severidade: um de {', '.join(SEVERITIES)}")
        if f.get("dimensao") not in DIMENSIONS:
            e.append(f"{tag}.dimensao: um de {', '.join(DIMENSIONS)}")
        for k in ("arquivo", "descricao", "evidencia"):
            if not isinstance(f.get(k), str) or not f.get(k).strip():
                e.append(f"{tag}.{k}: texto obrigatório")
        if f.get("severidade") in ("critico", "alto") and f.get("verificacao") not in ("confirmado", "refutado", "plausivel"):
            e.append(f"{tag}.verificacao: obrigatória em achado {f.get('severidade')} "
                     "(confirmado, refutado ou plausivel)")
    return e


def finding_id(review: dict, index: int) -> str:
    return f"{review['repo']}#{review['pr']}:{index}"


def _grade(ratio) -> int:
    return _score_by(ratio, [(0.9, 5), (0.7, 4), (0.5, 3), (0.25, 2)])


def apply_deep(records, window, reviews, contests) -> dict:
    """Fold the deep-read verdicts into the scores. Returns login -> {findings, pending, reviewed}."""
    author_of = {pr_key(p): p for p in window if p["state"] == "merged"}
    accepted = {c["finding"] for c in contests or [] if c.get("status") == "aceita"}
    mine = {}
    for rv in reviews:
        p = author_of.get((rv["repo"], rv["pr"]))
        if p and p["author"] in records and not records[p["author"]]["insufficient"]:
            mine.setdefault(p["author"], []).append((rv, p))
    out = {}
    for login, items in mine.items():
        rec = records[login]
        findings, pending = [], []
        for rv, p in items:
            for i, f in enumerate(rv["achados"], 1):
                fid = finding_id(rv, i)
                if fid in accepted:
                    continue
                row = {"id": fid, "repo": rv["repo"], "pr": rv["pr"], "url": p["url"],
                       "severidade": f["severidade"], "dimensao": f["dimensao"],
                       "descricao": f["descricao"], "arquivo": f["arquivo"], "linha": f.get("linha")}
                v = f.get("verificacao")
                if f["severidade"] in ("medio", "baixo") or v == "confirmado":
                    findings.append(row)
                elif v == "plausivel":
                    pending.append(row)
        n = len(items)
        conf = sum(CONFIDENCE[rv["confianca"]] for rv, _ in items) / n
        conf_label = "alta" if conf >= 2.5 else "media" if conf >= 1.5 else "baixa"
        sc = rec["scores"]

        vals = []
        for rv, _ in items:
            t = rv["testes"]
            v = 0.0 if not t["tem_teste"] else {"sim": 1.0, "incerto": 0.5, "nao": 0.0}[t["falharia_sem_a_mudanca"]]
            if t["regressao_do_bug"] == "nao":
                v = 0.0
            vals.append(v)
        ratio = sum(vals) / n
        sc["testes"] = _entry(_grade(ratio), f"leitura profunda de {n} PR(s): {ratio:.0%} dos testes falhariam sem a mudança",
                              n, conf_label)

        applicable = [rv["operacao"][k] for rv, _ in items for k in OP_FIELDS if rv["operacao"][k] != "n/a"]
        if applicable:
            share = sum(1 for v in applicable if v == "sim") / len(applicable)
            sc["operacao"] = _entry(_grade(share), f"leitura profunda: {share:.0%} das proteções presentes "
                                                   f"({len(applicable)} itens aplicáveis)", n, conf_label)
        else:
            sc["operacao"] = _entry(None, "sem evidência suficiente: nenhum PR da amostra mexe em banco, fila, "
                                          "infraestrutura ou integração", n)

        disc_cap = {"critico": 1, "alto": 2, "medio": 3, "baixo": 4}
        worst = [disc_cap[f["severidade"]] for f in findings if f["dimensao"] == "disciplina"]
        base = 5 if n >= 3 else 4
        sc["disciplina"] = _entry(min([base] + worst), f"leitura profunda de {n} PR(s); "
                                                      f"{len(worst)} achado(s) de disciplina", n, conf_label)

        cap = {"critico": 2, "alto": 3, "medio": 4}
        for d in ("correcao", "testes", "escopo", "revisao"):
            sevs = [cap[f["severidade"]] for f in findings if f["dimensao"] == d and f["severidade"] in cap]
            if d == "correcao" and any(rv["veredito_qualidade"] == "reprovado" for rv, _ in items):
                sevs.append(3)
            e = sc[d]
            if sevs and e["score"] is not None and min(sevs) < e["score"]:
                e["score"] = min(sevs)
                e["basis"] += f"; limitada pela leitura profunda ({len(sevs)} achado(s)/veredito)"
                e["confidence"] = conf_label
        rec["overall"] = overall(sc)
        out[login] = {"findings": findings, "pending": pending, "reviewed": n}
    return out
