"""cp-context --audit: inventory, mechanical findings and the recorded report (ADR-0029)."""
from pathlib import Path

from conftest import EXIT_NEEDS_CONSENT, EXIT_OK, EXIT_USAGE
from test_context_persistence import run_skill

from _shared import contextaudit

REPORT = ("## Summary\n\nThe root file is a manual and names a file that is gone.\n\n"
          "## Findings\n\n- [high] [stale] CLAUDE.md:4 — names `docs/missing.md`, which does not exist; delete the line\n"
          "- [medium] [shift 3] CLAUDE.md — 200 lines loaded every session; move the runbook to a skill\n\n"
          "## Rewrites\n\nReplace the runbook with a one-line pointer to `docs/runbook.md`.\n\n"
          "## Open questions\n\nnone\n")


def audit(args, env, python_cmd, stdin=None):
    return run_skill("cp-context", args, env, python_cmd, stdin=stdin)


def project(ctx_env):
    return Path(ctx_env["RUP_CONTEXT_DIR"]).parent


def test_the_packet_lists_the_context_surface_with_sizes(ctx_env, python_cmd):
    root = project(ctx_env)
    (root / "CLAUDE.md").write_text("# P\nNEVER do x\nALWAYS do y\n", encoding="utf-8")
    (root / "skills" / "cp-x").mkdir(parents=True)
    (root / "skills" / "cp-x" / "SKILL.md").write_text("---\nname: cp-x\n---\nbody\n", encoding="utf-8")
    (root / "sub").mkdir()
    (root / "sub" / "AGENTS.md").write_text("nested\n", encoding="utf-8")
    r = audit(["--audit", "--project-root", str(root)], ctx_env, python_cmd)
    assert r.returncode == EXIT_OK, r.stdout + r.stderr
    assert "`CLAUDE.md` — 3 lines" in r.stdout and "2 absolute directives (always loaded)" in r.stdout
    assert "`sub/AGENTS.md`" in r.stdout and "`skills/cp-x/SKILL.md`" in r.stdout
    assert "(on demand)" in r.stdout and "Always-loaded weight: 3 lines" in r.stdout
    for part in ("Rules to judgment", "single home", "conflicts", "missing knowledge", "--record-audit"):
        assert part.lower() in r.stdout.lower(), part


def test_a_project_with_no_context_files_says_so(ctx_env, python_cmd):
    r = audit(["--audit", "--project-root", str(project(ctx_env))], ctx_env, python_cmd)
    assert r.returncode == EXIT_OK and "No CLAUDE.md" in r.stdout


def test_audit_never_writes_in_the_project(ctx_env, python_cmd):
    root = project(ctx_env)
    (root / "CLAUDE.md").write_text("x\n", encoding="utf-8")
    before = sorted(p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file())
    audit(["--audit", "--project-root", str(root)], ctx_env, python_cmd)
    assert sorted(p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()) == before


def test_a_stale_path_is_found_and_a_real_one_is_not(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "app.py").write_text("x", encoding="utf-8")
    (tmp_path / "CLAUDE.md").write_text(
        "Run `src/app.py` first.\nThen `docs/gone.md` and `app.py` and `path/to/your.py` and `src/*`.\n"
        "```\n`inside/fence.md`\n```\n", encoding="utf-8")
    found = contextaudit.findings(contextaudit.analyse(tmp_path))
    stale = [f for f in found if f[1] == "stale"]
    assert [f[2] for f in stale] == ["CLAUDE.md:2"] and "docs/gone.md" in stale[0][3]


def test_a_path_relative_to_its_document_is_not_stale(tmp_path):
    (tmp_path / "skills" / "a" / "references").mkdir(parents=True)
    (tmp_path / "skills" / "a" / "references" / "x.md").write_text("x", encoding="utf-8")
    (tmp_path / "skills" / "a" / "SKILL.md").write_text("See `references/x.md`.\n", encoding="utf-8")
    assert [f for f in contextaudit.findings(contextaudit.analyse(tmp_path)) if f[1] == "stale"] == []


def test_a_root_file_over_the_limit_is_a_manual_not_a_map(tmp_path):
    (tmp_path / "CLAUDE.md").write_text("\n".join(f"line {i}" for i in range(contextaudit.MAP_LIMIT_LINES + 1)), encoding="utf-8")
    assert any(f[1] == "3" and "manual, not a map" in f[3] for f in contextaudit.findings(contextaudit.analyse(tmp_path)))
    (tmp_path / "CLAUDE.md").write_text("short\n", encoding="utf-8")
    assert not any("manual, not a map" in f[3] for f in contextaudit.findings(contextaudit.analyse(tmp_path)))


def test_many_absolute_directives_are_flagged(tmp_path):
    (tmp_path / "CLAUDE.md").write_text("\n".join(f"NEVER do thing {i}" for i in range(10)), encoding="utf-8")
    assert any(f[1] == "1" for f in contextaudit.findings(contextaudit.analyse(tmp_path)))


def test_a_line_repeated_across_files_is_one_grouped_finding(tmp_path):
    line = "Always run the whole suite before you open a pull request, never only the changed tests."
    for name in ("CLAUDE.md", "AGENTS.md"):
        (tmp_path / name).write_text(f"{line}\nother text {name}\n", encoding="utf-8")
    dup = [f for f in contextaudit.findings(contextaudit.analyse(tmp_path)) if f[1] == "4"]
    assert len(dup) == 1 and "1 line(s) repeated" in dup[0][3] and "AGENTS.md, CLAUDE.md" in dup[0][2]


def test_heavy_folders_are_skipped(tmp_path):
    (tmp_path / "node_modules" / "pkg").mkdir(parents=True)
    (tmp_path / "node_modules" / "pkg" / "SKILL.md").write_text("x", encoding="utf-8")
    assert contextaudit.surface(tmp_path) == []


# ── recording the report ───────────────────────────────────────────────────

def test_record_audit_writes_the_report_and_keeps_earlier_ones(ctx_env, python_cmd):
    ctx = Path(ctx_env["RUP_CONTEXT_DIR"])
    for _ in range(2):
        r = audit(["--record-audit", "-"], ctx_env, python_cmd, stdin=REPORT)
        assert r.returncode == EXIT_OK, r.stdout + r.stderr
    reports = sorted(p.name for p in (ctx / "audit").glob("context-*.md"))
    assert len(reports) == 2 and sum(r.endswith("-2.md") for r in reports) == 1
    assert "The root file is a manual" in (ctx / "audit" / reports[0]).read_text(encoding="utf-8")
    assert "context audit recorded" in (ctx / "tracking" / "rup-log.md").read_text(encoding="utf-8")


def test_an_invalid_report_writes_nothing(ctx_env, python_cmd):
    ctx = Path(ctx_env["RUP_CONTEXT_DIR"])
    bad = REPORT.replace("[high] [stale] CLAUDE.md:4 — names", "something about CLAUDE.md names")
    for text in (bad, "## Summary\n\nonly this\n", REPORT.replace("## Open questions\n\nnone\n", "")):
        r = audit(["--record-audit", "-"], ctx_env, python_cmd, stdin=text)
        assert r.returncode == EXIT_USAGE, r.stdout + r.stderr
    assert not (ctx / "audit").exists()


def test_findings_none_is_a_valid_report(ctx_env, python_cmd):
    text = ("## Summary\n\nClean.\n\n## Findings\n\nnone\n\n## Rewrites\n\nnone\n\n## Open questions\n\nnone\n")
    assert audit(["--record-audit", "-"], ctx_env, python_cmd, stdin=text).returncode == EXIT_OK


def test_record_audit_needs_the_standard_authorized(clean_env, tmp_path, python_cmd):
    env = dict(clean_env)
    env["RUP_CONTEXT_DIR"] = str(tmp_path / "p" / ".context")
    r = audit(["--record-audit", "-"], env, python_cmd, stdin=REPORT)
    assert r.returncode == EXIT_NEEDS_CONSENT
    assert not (tmp_path / "p" / ".context" / "audit").exists()
