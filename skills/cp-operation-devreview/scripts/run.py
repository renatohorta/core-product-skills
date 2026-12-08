#!/usr/bin/env python3
"""
cp-operation-devreview — evaluate developers from the PRs they open (ADR-0023).

Never calls a model (ADR-0012): scripts collect from GitHub (read-only, via `gh`),
compute metrics and write reports; the agent running the skill does the deep read.

  run.py [REQUEST]                  print the work packet (steps and commands)
  run.py --collect --org O|--repo O/R [--desde D] [--ate D] [--repos G] [--saida DIR] [--dry-run]
  run.py --report [--anonimizar] [--ranking]          metrics -> reports
  run.py --views [--times github|FILE]                dev / team / repo / month views (HTML + CSV)
  run.py --sample                   the PRs the agent must read (author hidden)
  run.py --diff ORG/REPO#N          only the relevant files' patch of one PR
  run.py --record FILE|-            record the deep-read verdicts
  run.py --contest ID --reason R    record a developer's contestation
"""
import argparse
import fnmatch
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta
from pathlib import Path

_SKILL_DIR = Path(__file__).resolve().parent.parent
for _root in (_SKILL_DIR.parent, _SKILL_DIR.parent.parent):
    if (_root / "_shared" / "discipline.py").is_file():
        if str(_root) not in sys.path:
            sys.path.insert(0, str(_root))
        break

from _shared import context, devreview as dr, ghcli  # noqa: E402
from _shared.discipline import cmdline, fail  # noqa: E402
from _shared.rup import EXIT_OK, setup_console  # noqa: E402

SKILL_NAME = "cp-operation-devreview"
DEFAULT_DAYS = 90
PARALLEL_REPOS = 4


def today() -> date:
    raw = os.environ.get("DEVREVIEW_TODAY")
    return date.fromisoformat(raw) if raw else date.today()


def default_out() -> Path:
    return Path("~/Downloads").expanduser() / f"avaliacao-devs-{today().isoformat()}"


def csv(value):
    return [v.strip() for v in (value or "").split(",") if v.strip()]


# ─── configuration (persisted by --collect, read by the later steps) ──────

def load_config(out: Path) -> dict:
    f = out / "config.json"
    if f.is_file():
        try:
            return json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            pass
    return {}


def build_config(args, out: Path) -> dict:
    cfg = load_config(out)
    ate = args.ate or cfg.get("ate") or today().isoformat()
    desde = args.desde or cfg.get("desde") or (date.fromisoformat(ate) - timedelta(days=DEFAULT_DAYS)).isoformat()
    for label, value in (("--desde", desde), ("--ate", ate)):
        try:
            date.fromisoformat(value)
        except ValueError:
            fail(f"{label} must be YYYY-MM-DD, got {value!r}")
    cfg.update({
        "org": args.org or cfg.get("org"), "repo": args.repo or cfg.get("repo"),
        "desde": desde, "ate": ate,
        "repos": csv(args.repos) or cfg.get("repos", []),
        "autores": csv(args.autores) or cfg.get("autores", []),
        "excluir_autores": csv(args.excluir_autores) or cfg.get("excluir_autores", []),
        "excluir_leitura": csv(args.excluir_leitura) or cfg.get("excluir_leitura", []),
        "incluir_arquivados": bool(args.incluir_arquivados or cfg.get("incluir_arquivados")),
        "amostra": args.amostra,     # None: 8, 12 or 20 PRs by volume
        "max_prs": args.max_prs or cfg.get("max_prs", 150),
        "profundidade": args.profundidade or cfg.get("profundidade", "media"),
        "version": dr.VERSION,
    })
    return cfg


def selected_repos(cfg) -> list:
    """Full names ('org/name') in scope: active, pushed in the window, matching --repos."""
    if cfg.get("repo"):
        if "/" not in cfg["repo"]:
            fail("--repo must be OWNER/NAME")
        return [cfg["repo"]]
    if not cfg.get("org"):
        fail("pass --org ORG or --repo OWNER/NAME")
    rows = ghcli.list_repos(cfg["org"])
    out = []
    for r in rows:
        if r.get("isArchived") and not cfg.get("incluir_arquivados"):
            continue
        if (r.get("pushedAt") or "")[:10] < cfg["desde"]:
            continue
        if cfg["repos"] and not any(fnmatch.fnmatch(r["name"], g) for g in cfg["repos"]):
            continue
        out.append(f"{cfg['org']}/{r['name']}")
    return sorted(out)


# ─── --collect ─────────────────────────────────────────────────────────────

def searches(repo, cfg, since=None) -> dict:
    tail = f" updated:>={since}" if since else ""
    return {
        "merged": f"repo:{repo} is:pr is:merged merged:{cfg['desde']}..{cfg['ate']}{tail}",
        "closed": f"repo:{repo} is:pr is:closed is:unmerged closed:{cfg['desde']}..{cfg['ate']}{tail}",
        "open": f"repo:{repo} is:pr is:open{tail}",
    }


def collect_repo(repo, cfg, out: Path) -> int:
    """Writes the repository's PRs touched since the window starts (or since the last collect). Reads the repository's
    own list, newest update first, and stops at the first PR last touched before that moment."""
    d = dr.repo_cache_dir(out, repo)
    d.mkdir(parents=True, exist_ok=True)
    meta_file = d / "_meta.json"
    since = cfg["desde"]
    if meta_file.is_file():
        meta = json.loads(meta_file.read_text(encoding="utf-8"))
        if meta.get("desde") and cfg["desde"] >= meta["desde"]:
            since = (date.fromisoformat(meta["collected_at"]) - timedelta(days=1)).isoformat()
    n = 0
    for node in ghcli.repo_prs(repo, since + "T00:00:00Z"):
        dr.write_pr(out, dr.normalize_pr(node))
        n += 1
    (d / "_bugcards.json").write_text(json.dumps(ghcli.kanban_bug_cards(repo), ensure_ascii=False),
                                      encoding="utf-8")
    meta_file.write_text(json.dumps({"collected_at": today().isoformat(), "desde": cfg["desde"]}),
                         encoding="utf-8")
    return n


def cmd_collect(args, out: Path) -> int:
    cfg = build_config(args, out)
    try:
        ghcli.check_auth()
        repos = selected_repos(cfg)
        if args.dry_run:
            with ThreadPoolExecutor(max_workers=PARALLEL_REPOS) as pool:
                total = sum(pool.map(lambda r: sum(ghcli.search_count(q) for q in searches(r, cfg).values()), repos))
            per_author = f"{cfg['amostra']} PRs por autor" if cfg["amostra"] else "8, 12 ou 20 PRs por autor conforme o volume"
            print(f"dry-run: nada foi gravado.\nRepositórios selecionados: {len(repos)}")
            print(f"PRs (estimativa pela busca do GitHub, que costuma subestimar uns 5%): {total}")
            print(f"Leitura profunda: {per_author}, no máximo {cfg['max_prs']} no total.")
            return EXIT_OK
        out.mkdir(parents=True, exist_ok=True)
        with ThreadPoolExecutor(max_workers=PARALLEL_REPOS) as pool:
            list(pool.map(lambda r: collect_repo(r, cfg, out), repos))
    except ghcli.GhError as e:
        fail(str(e))
    (out / "config.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    prs = [p for p in dr.load_prs(out, set(repos)) if dr.in_window(p, cfg["desde"], cfg["ate"])]
    authors = {p["author"] for p in prs if p.get("author") and not p["author_is_bot"]}
    with_prs = {p["repo"] for p in prs}
    print(f"Janela: {cfg['desde']} a {cfg['ate']}")
    print(f"Repositórios com PR na janela: {len(with_prs)}")
    print(f"PRs: {len(prs)}")
    print(f"Autores: {len(authors)}")
    print(f"Cache: {out / 'cache'}")
    print(f"Próximo passo: {cmdline([sys.executable, Path(__file__).resolve(), '--report', '--saida', out])}")
    return EXIT_OK


# ─── shared loading ────────────────────────────────────────────────────────

def load_world(out: Path, cfg: dict):
    """(prs in the window without excluded authors, signals over the whole cache, bug cards)."""
    everything = dr.load_prs(out)
    if not everything:
        fail(f"no cache in {out}: run --collect first")
    excludes = tuple(cfg.get("excluir_autores") or ())
    for p in everything:
        if dr.is_bot(p.get("author"), None, excludes):
            p["author_is_bot"] = True
    cards = dr.load_bug_cards(out)
    signals = dr.post_merge_signals(everything, cards)
    wanted = {a.lower() for a in cfg.get("autores") or []}
    window = [p for p in everything if dr.in_window(p, cfg["desde"], cfg["ate"])
              and (not wanted or (p.get("author") or "").lower() in wanted)]
    return window, signals


def adjust_of(deep_by_author) -> dict:
    return {l: v["ajuste"] for l, v in (deep_by_author or {}).items() if "ajuste" in v}


# ─── --report ──────────────────────────────────────────────────────────────

def cmd_report(args, out: Path) -> int:
    cfg = build_config(args, out)
    window, signals = load_world(out, cfg)
    now = datetime.combine(date.fromisoformat(cfg["ate"]), datetime.min.time()) + timedelta(days=1)
    records = dr.author_metrics(window, signals, now)
    by_login = {}
    for p in window:
        by_login.setdefault(p.get("author"), []).append(p)
    for login, rec in records.items():
        merged = [p for p in by_login.get(login, []) if p["state"] == "merged"]
        rec["trend"] = dr.trend(merged, signals, cfg["desde"], cfg["ate"])
    deep, contests = load_deep(out), load_contests(out)
    deep_by_author = apply_deep_if_any(records, window, deep, contests)
    months = sorted({dr.month_of(p) for p in window if p["state"] != "open"
                     and cfg["desde"][:7] <= dr.month_of(p) <= cfg["ate"][:7]})
    scores_m = dr.monthly_scores(window, signals, months, now, adjust=adjust_of(deep_by_author))
    out.mkdir(parents=True, exist_ok=True)
    for login, rec in records.items():
        (out / f"{login}.md").write_text(
            dr.redact(dr.render_dev(rec, cfg, deep_by_author.get(login), scores_m.get(login))), encoding="utf-8")
    stats = dr.repo_stats(window, signals)
    (out / "organizacao.md").write_text(dr.redact(dr.render_org(records, cfg, stats, args.ranking, args.anonimizar)),
                                        encoding="utf-8")
    repos = sorted({p["repo"] for p in window})
    counts = {"prs": len(window), "authors": len(records),
              "insufficient": sum(1 for r in records.values() if r["insufficient"])}
    (out / "metodo.md").write_text(dr.redact(dr.render_method(cfg, repos, counts, contests,
                                                              datetime.now().strftime("%Y-%m-%d %H:%M"),
                                                              dr.org_baseline(window, signals))),
                                   encoding="utf-8")
    dump = {"janela": {"desde": cfg["desde"], "ate": cfg["ate"]}, "versao": dr.VERSION, "autores": records}
    (out / "dados.json").write_text(dr.redact(json.dumps(dump, ensure_ascii=False, indent=2, default=list)),
                                    encoding="utf-8")
    print(f"Autores avaliados: {len(records) - counts['insufficient']}; amostra insuficiente: {counts['insufficient']}")
    print("Arquivos gerados em " + str(out) + ":")
    for name in sorted([f"{l}.md" for l in records] + ["organizacao.md", "dados.json", "metodo.md"]):
        print(f"- {name}")
    return EXIT_OK


def load_deep(out: Path) -> list:
    f = out / "leituras.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.is_file() else []


def load_contests(out: Path) -> list:
    f = out / "contestacoes.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.is_file() else []


def apply_deep_if_any(records, window, deep, contests) -> dict:
    return dr.apply_deep(records, window, deep, contests) if deep else {}


# ─── --sample ──────────────────────────────────────────────────────────────

def cmd_sample(args, out: Path) -> int:
    cfg = build_config(args, out)
    window, signals = load_world(out, cfg)
    picks, cut = dr.sample_prs(window, signals, cfg["amostra"], cfg["max_prs"], exclude=cfg.get("excluir_leitura") or (),
                               with_cut=True)
    now = datetime.combine(date.fromisoformat(cfg["ate"]), datetime.min.time()) + timedelta(days=1)
    days = (date.fromisoformat(cfg["ate"]) - date.fromisoformat(cfg["desde"])).days + 1
    suspects = dr.automation_suspects(dr.author_metrics(window, signals, now), days)
    me = Path(__file__).resolve()
    size_rule = f"{cfg['amostra']} por dev" if cfg["amostra"] else "8, 12 ou 20 por dev conforme o volume"
    print("# Leitura profunda — amostra de PRs\n")
    print("Você é o revisor. Os PRs abaixo não trazem o nome do autor de propósito: avalie o código, não a pessoa. "
          "Para cada PR leia só os arquivos indicados com "
          f"`{cmdline([sys.executable, me, '--diff', '<org/repo#N>', '--saida', out])}` (documentos, lockfiles, "
          "gerados, migrações e JSON ficam de fora), a descrição, o card ligado e as regras do repositório "
          "(`CLAUDE.md`, `CONTRIBUTING.md`, template de PR). Use `references/prompt-revisor.md` e "
          "`references/rubrica.md`.\n")
    print(f"## PRs a ler ({len(picks)}; {size_rule}; limite --max-prs {cfg['max_prs']})\n")
    for pr, reasons in picks:
        why = f" — {', '.join(reasons)}" if reasons else ""
        print(f"- {pr['repo']}#{pr['number']} [{dr._kind(pr)}, {dr._size_class(pr)}] {dr.redact(pr['title'])}{why}")
        sel = dr.relevant_files(pr)
        print(f"  arquivos: {', '.join(sel['main']) or '(nenhum de código)'}"
              + (f" | testes: {', '.join(sel['tests'])}" if sel["tests"] else ""))
    if not picks:
        print("- (nenhum autor com 5 ou mais PRs com merge na janela)")
    if cut:
        print(f"\nO limite --max-prs {cfg['max_prs']} cortou {cut} PR(s) da amostra; aumente-o para lê-los.")
    if suspects:
        print("\n## Contas com cara de automação (continuam nas métricas)\n")
        print("Muitos PRs por dia ou merge em minutos. Ler PRs delas não diz nada sobre uma pessoa; "
              "para tirá-las da leitura use `--excluir-leitura a,b`: " + ", ".join(suspects))
    print("\n## Formato (um objeto por PR, numa lista JSON)\n")
    print("```json\n" + dr.REVIEW_SCHEMA + "\n```\n")
    print("Todo achado `critico` ou `alto` passa por um segundo passe: tente refutá-lo com o código "
          "(`references/prompt-verificador.md`) e preencha `verificacao`. Só `confirmado` conta na nota; "
          "`plausivel` aparece como \"a confirmar\". Não copie o valor de segredos na evidência.\n")
    print("## Quando terminar\n")
    print(f"- Registrar: `{cmdline([sys.executable, me, '--record', 'FILE|-', '--saida', out])}`")
    print(f"- Depois: `{cmdline([sys.executable, me, '--report', '--saida', out])}`")
    return EXIT_OK


# ─── --diff ────────────────────────────────────────────────────────────────

def cmd_diff(args, out: Path) -> int:
    import re
    m = re.fullmatch(r"([\w.-]+/[\w.-]+)#(\d+)", args.diff or "")
    if not m:
        fail("--diff expects ORG/REPO#N, for example acme/app#123")
    repo, number = m.group(1), int(m.group(2))
    try:
        entries = ghcli.pr_files(repo, number)
    except ghcli.GhError as e:
        fail(str(e))
    fake = {"files": [{"path": e["filename"], "additions": e.get("additions", 0), "deletions": e.get("deletions", 0)}
                      for e in entries]}
    sel = dr.relevant_files(fake)
    wanted = sel["main"] + sel["tests"]
    budget = args.max_linhas or 400
    print(f"# {repo}#{number}: arquivos relevantes ({len(wanted)} de {len(entries)})\n")
    printed = 0
    truncated = False
    by_path = {e["filename"]: e for e in entries}
    for path in wanted:
        patch = by_path[path].get("patch")
        print(f"## {path} (+{by_path[path].get('additions', 0)} -{by_path[path].get('deletions', 0)})")
        if not patch:
            print("(sem patch na API: arquivo grande demais ou binário; leia o arquivo no merge)\n")
            continue
        lines = patch.splitlines()
        room = max(0, budget - printed)
        shown = lines[:room]
        print("```diff\n" + dr.redact("\n".join(shown)) + "\n```")
        printed += len(shown)
        if len(lines) > room:
            truncated = True
            print(f"(truncado: {len(lines) - room} linha(s) a mais neste arquivo)\n")
            break
        print()
    if sel["skipped"]:
        print(f"Omitidos ({len(sel['skipped'])}): {', '.join(sel['skipped'][:30])}"
              + (" …" if len(sel["skipped"]) > 30 else "") + " (documentos, lockfiles, gerados, migrações, JSON ou fora da seleção)")
    if truncated:
        print(f"O limite de --max-linhas {budget} foi atingido; aumente-o se precisar ler mais.")
    return EXIT_OK


# ─── --record ──────────────────────────────────────────────────────────────

def read_json_source(source):
    try:
        text = sys.stdin.read() if source == "-" else Path(source).read_text(encoding="utf-8")
    except OSError as e:
        fail(f"cannot read --record source: {e}")
    try:
        data = json.loads(text)
    except ValueError as e:
        fail(f"the document is not valid JSON: {e}")
    if isinstance(data, dict) and isinstance(data.get("reviews"), list):
        data = data["reviews"]
    if not isinstance(data, list) or not data:
        fail("expected a non-empty JSON list of reviews")
    return data


def cmd_record(args, out: Path) -> int:
    reviews = read_json_source(args.record)
    known = {dr.pr_key(p) for p in dr.load_prs(out) if p["state"] == "merged"}
    if not known:
        fail(f"no cache in {out}: run --collect first")
    errors = []
    for i, rv in enumerate(reviews, 1):
        tag = f"{rv.get('repo')}#{rv.get('pr')}" if isinstance(rv, dict) else f"item {i}"
        for e in dr.validate_review(rv):
            errors.append(f"{tag}: {e}")
        if isinstance(rv, dict) and (rv.get("repo"), rv.get("pr")) not in known:
            errors.append(f"{tag}: PR não encontrado no cache (merged); rode --collect")
    if errors:
        print("Leituras rejeitadas:")
        for e in errors:
            print(f"- {e}")
        return fail("nothing was recorded")
    for rv in reviews:
        for f in rv["achados"]:
            for k in ("descricao", "evidencia", "arquivo"):
                f[k] = dr.redact(f[k])
    stored = {(r["repo"], r["pr"]): r for r in load_deep(out)}
    for rv in reviews:
        stored[(rv["repo"], rv["pr"])] = rv
    out.mkdir(parents=True, exist_ok=True)
    (out / "leituras.json").write_text(json.dumps(list(stored.values()), ensure_ascii=False, indent=2),
                                       encoding="utf-8")
    ids = [dr.finding_id(rv, i) for rv in reviews for i, _ in enumerate(rv["achados"], 1)]
    print(f"Leituras registradas: {len(reviews)} PR(s); achados: {len(ids)}")
    for fid in ids:
        print(f"- {fid}")
    return EXIT_OK


# ─── --contest ─────────────────────────────────────────────────────────────

def cmd_contest(args, out: Path) -> int:
    if not (args.reason or "").strip():
        fail("--contest needs --reason (why the finding is wrong)")
    ids = {dr.finding_id(rv, i) for rv in load_deep(out) for i, _ in enumerate(rv["achados"], 1)}
    if args.contest not in ids:
        fail(f"unknown finding {args.contest!r}; known: {', '.join(sorted(ids)) or 'none (run --record first)'}")
    items = [c for c in load_contests(out) if c["finding"] != args.contest]
    status = "rejeitada" if args.rejeitada else "aceita"
    items.append({"finding": args.contest, "reason": dr.redact(args.reason.strip()), "status": status,
                  "at": datetime.now().strftime("%Y-%m-%d")})
    (out / "contestacoes.json").write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Contestação {status}: {args.contest}. Rode --report para aplicar.")
    return EXIT_OK


# ─── --views ───────────────────────────────────────────────────────────────

def resolve_teams(args, cfg, out: Path) -> dict:
    f = out / "times.json"
    if args.times == "github":
        if not cfg.get("org"):
            fail("--times github needs --org (collect with --org first)")
        try:
            teams = ghcli.org_teams(cfg["org"])
        except ghcli.GhError as e:
            fail(f"cannot read the organization teams: {e}")
        f.write_text(json.dumps(teams, ensure_ascii=False, indent=2), encoding="utf-8")
        return teams
    if args.times:
        try:
            teams = json.loads(Path(args.times).expanduser().read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            fail(f"cannot read --times file: {e}")
        f.write_text(json.dumps(teams, ensure_ascii=False, indent=2), encoding="utf-8")
        return teams
    if f.is_file():
        return json.loads(f.read_text(encoding="utf-8"))
    return {}


def cmd_views(args, out: Path) -> int:
    cfg = build_config(args, out)
    window, signals = load_world(out, cfg)
    teams = resolve_teams(args, cfg, out)
    now = datetime.combine(date.fromisoformat(cfg["ate"]), datetime.min.time()) + timedelta(days=1)
    records = dr.author_metrics(window, signals, now)
    deep, contests = load_deep(out), load_contests(out)
    deep_by_author = apply_deep_if_any(records, window, deep, contests)
    months = sorted({dr.month_of(p) for p in window if p["state"] != "open"
                     and cfg["desde"][:7] <= dr.month_of(p) <= cfg["ate"][:7]})
    scores_m = dr.monthly_scores(window, signals, months, now, adjust=adjust_of(deep_by_author))
    tables = dr.view_tables(records, window, signals, teams, args.ranking, args.anonimizar,
                            window=(cfg["desde"], cfg["ate"]), scores_m=scores_m)
    target = out / "visoes"
    target.mkdir(parents=True, exist_ok=True)
    for name, (cols, rows) in tables.items():
        (target / f"{name}.csv").write_text(dr.redact(dr.to_csv(cols, rows)), encoding="utf-8")
    template = _SKILL_DIR / "assets" / "relatorio.html"
    if not template.is_file():
        fail(f"report template missing: {template}")
    data = dr.report_data(records, window, signals, teams, cfg, datetime.now().strftime("%Y-%m-%d %H:%M"),
                          args.ranking, args.anonimizar, scores_m)
    (target / "index.html").write_text(dr.render_report(template.read_text(encoding="utf-8"), data),
                                       encoding="utf-8")
    print(f"Visões em {target}")
    print(f"- index.html (abrir no navegador)")
    for name in sorted(tables):
        print(f"- {name}.csv ({len(tables[name][1])} linhas)")
    if not teams:
        print("Times não definidos: todos aparecem como 'sem time'. Use --times github ou --times ARQUIVO.json.")
    return EXIT_OK


# ─── the work packet ───────────────────────────────────────────────────────

def print_packet(args, out: Path) -> int:
    me = Path(__file__).resolve()
    run = lambda *a: cmdline([sys.executable, me, *a])
    print(f"# Avaliação de devs por PRs — {args.request or 'organização ou repositório'}\n")
    print("Somente leitura no GitHub (via `gh`). Os scripts coletam e calculam; a leitura profunda é sua.\n")
    print("## Passos\n")
    print(f"1. Coletar: `{run('--collect', '--org', '<org>', '--saida', out)}` (ou `--repo OWNER/NAME`; "
          "`--dry-run` só estima).")
    print(f"2. Métricas e relatórios automáticos: `{run('--report', '--saida', out)}`.")
    print(f"3. Amostra para leitura profunda: `{run('--sample', '--saida', out)}` e leia cada PR com "
          "`references/prompt-revisor.md`; verifique os achados críticos e altos com "
          "`references/prompt-verificador.md`.")
    print(f"4. Registrar os vereditos: `{run('--record', 'FILE|-', '--saida', out)}`, depois `--report` de novo.")
    print(f"5. Contestação aceita: `{run('--contest', '<achado>', '--reason', '<motivo>', '--saida', out)}`.\n")
    print("## Regras\n")
    print("- A nota é para feedback e processo, nunca critério único de promoção, desligamento ou remuneração.")
    print("- Nada vai para Slack, e-mail, Artifact ou planilha sem o OK explícito de quem rodou.")
    print("- Mostre ao usuário o resumo da organização e a lista de arquivos, sem colar relatórios individuais no chat.")
    return EXIT_OK


def main() -> int:
    setup_console()
    ap = argparse.ArgumentParser(prog="run.py", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("request", nargs="?", default="")
    ap.add_argument("--org"); ap.add_argument("--repo")
    ap.add_argument("--desde"); ap.add_argument("--ate")
    ap.add_argument("--repos"); ap.add_argument("--autores"); ap.add_argument("--excluir-autores")
    ap.add_argument("--amostra", type=int); ap.add_argument("--max-prs", type=int)
    ap.add_argument("--profundidade", choices=["rapida", "media", "completa"])
    ap.add_argument("--saida"); ap.add_argument("--context-dir")
    ap.add_argument("--anonimizar", action="store_true"); ap.add_argument("--ranking", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--collect", action="store_true"); ap.add_argument("--report", action="store_true")
    ap.add_argument("--sample", action="store_true"); ap.add_argument("--views", action="store_true")
    ap.add_argument("--diff", metavar="ORG/REPO#N"); ap.add_argument("--max-linhas", type=int)
    ap.add_argument("--excluir-leitura"); ap.add_argument("--incluir-arquivados", action="store_true")
    ap.add_argument("--times", metavar="github|FILE")
    ap.add_argument("--record", metavar="FILE|-")
    ap.add_argument("--contest", metavar="ID"); ap.add_argument("--reason")
    ap.add_argument("--rejeitada", action="store_true")
    args = ap.parse_args()
    out = Path(args.saida).expanduser() if args.saida else default_out()
    if args.collect:
        return cmd_collect(args, out)
    if args.report:
        return cmd_report(args, out)
    if args.views:
        return cmd_views(args, out)
    if args.diff:
        return cmd_diff(args, out)
    if args.sample:
        return cmd_sample(args, out)
    if args.record:
        return cmd_record(args, out)
    if args.contest:
        return cmd_contest(args, out)
    return print_packet(args, out)


if __name__ == "__main__":
    sys.exit(main())
