"""Habits taken from a minimal-change workflow (EP-011): reuse first, a debt ledger, what was skipped, decided findings."""
from conftest import EXIT_OK, EXIT_USAGE, SKILLS_DIR
from test_context_persistence import run_skill
from test_rup_build import DELIVERY, GOOD_TEST, proj, put_test, run  # noqa: F401  (fixtures)

from _shared import cards, debt


def test_the_debt_ledger_lists_shortcut_markers_with_their_limit_and_trigger(tmp_path):
    """ST-024/AC-1."""
    (tmp_path / "a.py").write_text("x = 1\n# shortcut: in-memory cache, move to Redis past one instance\n", encoding="utf-8")
    (tmp_path / "b.js").write_text("// shortcut: no retry\n", encoding="utf-8")
    (tmp_path / "node_modules").mkdir()
    (tmp_path / "node_modules" / "c.js").write_text("// shortcut: ignored\n", encoding="utf-8")
    rows = debt.scan(tmp_path)
    assert [(r["file"], r["line"]) for r in rows] == [("a.py", 2), ("b.js", 1)]
    assert rows[0]["ceiling"] == "in-memory cache" and rows[0]["upgrade"] == "move to Redis past one instance"
    text = debt.format_ledger(rows)
    assert "a.py:2: in-memory cache — upgrade: move to Redis past one instance" in text
    assert "no upgrade trigger written" in text and debt.format_ledger([]) == "No `shortcut:` markers found."


def test_cp_build_debt_is_read_only_and_runs_from_the_cli(proj, ctx_env, python_cmd):
    ctx, root = proj
    (root / "app" / "booking.py").write_text("def book(s):\n    return 'booked'  # shortcut: fixed answer, real slots later\n", encoding="utf-8")
    before = sorted(p.name for p in ctx.rglob("*"))
    r = run(["--debt"], ctx_env, python_cmd)
    assert r.returncode == EXIT_OK and "booking.py:2: fixed answer — upgrade: real slots later" in r.stdout
    assert sorted(p.name for p in ctx.rglob("*")) == before


def test_finish_warns_when_the_delivery_does_not_say_what_was_skipped(proj, ctx_env, python_cmd):
    """ST-023/AC-1: a warning, not a rejection; `## Skipped` silences it."""
    ctx, root = proj
    put_test(root, GOOD_TEST)
    run(["--start", "TK-001"], ctx_env, python_cmd)
    r = run(["--finish", "TK-001", "--delivery", "-"], ctx_env, python_cmd, stdin=DELIVERY)
    assert r.returncode == EXIT_OK and "no `## Skipped` section" in r.stdout

def test_skipped_section_removes_the_warning(proj, ctx_env, python_cmd):
    ctx, root = proj
    put_test(root, GOOD_TEST)
    run(["--start", "TK-001"], ctx_env, python_cmd)
    r = run(["--finish", "TK-001", "--delivery", "-"], ctx_env, python_cmd,
            stdin=DELIVERY + "\n## Skipped\n\nNothing skipped; the slot list is not paginated (fine under 50).\n")
    assert r.returncode == EXIT_OK and "no `## Skipped` section" not in r.stdout


def _in_review(proj, ctx_env, python_cmd):
    ctx, root = proj
    put_test(root, GOOD_TEST)
    run(["--start", "TK-001"], ctx_env, python_cmd)
    assert run(["--finish", "TK-001", "--delivery", "-"], ctx_env, python_cmd, stdin=DELIVERY).returncode == EXIT_OK
    return ctx


def test_a_rejected_finding_is_recorded_and_shown_to_the_next_reviewer(proj, ctx_env, python_cmd):
    """ST-025/AC-1: decisions survive into the next packet and package."""
    ctx = _in_review(proj, ctx_env, python_cmd)
    r = run_skill("cp-review", ["--reject", "TK-001", "--finding", "book() has no locking",
                                "--reason", "single process only, noted as a shortcut"], ctx_env, python_cmd)
    assert r.returncode == EXIT_OK, r.stdout + r.stderr
    assert "Rejected: book() has no locking — single process only" in cards.get(ctx, "TK-001").body
    packet = run_skill("cp-review", ["TK-001"], ctx_env, python_cmd).stdout
    assert "Findings already decided" in packet and "book() has no locking" in packet
    assert "what the code does, what goes wrong" in packet


def test_reject_needs_a_finding_and_a_reason(proj, ctx_env, python_cmd):
    _in_review(proj, ctx_env, python_cmd)
    r = run_skill("cp-review", ["--reject", "TK-001", "--finding", "x"], ctx_env, python_cmd)
    assert r.returncode == EXIT_USAGE


def test_the_new_rules_live_in_the_skill_bodies():
    """ST-023/AC-1: reuse first, list what the change must reach, callers before a fix, read beyond the diff."""
    build = (SKILLS_DIR / "cp-build" / "SKILL.md").read_text(encoding="utf-8")
    assert "every place the change must reach" in build and "Is it already in this codebase" in build
    assert "shortcut: <the limit>, <when to upgrade>" in build
    assert "grep every caller" in (SKILLS_DIR / "cp-debug" / "SKILL.md").read_text(encoding="utf-8")
    review = (SKILLS_DIR / "cp-review" / "SKILL.md").read_text(encoding="utf-8")
    assert "not only the diff" in review and "what happens if it is skipped" in review


def test_the_routing_block_ships_inside_cp_orchestrator_for_a_session_start_hook():
    """ST-026/AC-1: the plain block is an asset of the skill, so the installer carries it; the hook only `cat`s it."""
    block = (SKILLS_DIR / "cp-orchestrator" / "assets" / "routing-block.md").read_text(encoding="utf-8")
    assert block.startswith("## Software project work") and "`cp-orchestrator`" in block
    assert "cat ~/.claude/skills/cp-orchestrator/assets/routing-block.md" in (SKILLS_DIR.parent / "ROUTING.md").read_text(encoding="utf-8")
