"""cp-writing: the checker and the one-line hint in cp-build (EP-010)."""
import datetime

from conftest import EXIT_OK, REPO_ROOT
from test_context_persistence import run_skill

from _shared import writing


def kinds(text, **kw):
    return {s["kind"] for s in writing.check(text, **kw)}


def test_english_and_portuguese_filler_is_flagged():
    assert {"crutch", "empty phrase"} <= kinds("It is important to note that we leverage a robust platform.")
    assert {"crutch", "empty phrase"} <= kinds("Vale ressaltar que a solução é robusta e escalável.")
    assert "structure" in kinds("This is not just a fix, but a new foundation.")
    assert "structure" in kinds("Não é só uma correção: é uma nova base.")


def test_plain_text_with_an_owner_and_a_date_has_no_signals():
    text = "@maria, can you confirm the API contract by Wednesday 2026-12-09?\n\nIt blocks TK-120; 6 tickets since Monday."
    assert writing.check(text) == []


def test_an_ask_without_an_addressee_and_a_greeting_opening_are_flagged():
    sig = writing.check("Hi team, how are you?\n\nCan you ship it today?")
    assert {s["kind"] for s in sig} >= {"ask", "structure"}


def test_a_weekday_that_does_not_match_the_date_is_flagged():
    sig = writing.check("Deploy on friday 2026-12-09, please.")
    assert any(s["kind"] == "date" and "wednesday" in s["hint"] for s in sig)
    assert not writing.check("Deploy on wednesday 2026-12-09.")


def test_code_quotes_and_the_off_marker_are_not_checked_unless_strict():
    text = 'The word "robust" appears in a `leverage` span.\n```\nrobust leverage\n```\nrobust <!-- cp-writing: off -->'
    assert writing.check(text) == []
    assert writing.check('The word "robust" appears.', strict=True)


def test_cli_exit_codes_and_stdin(ctx_env, python_cmd):
    clean = run_skill("cp-writing", ["--check", "-"], ctx_env, python_cmd, stdin="@ana, confirm by 2026-12-09.\n")
    assert clean.returncode == EXIT_OK and "No signals found" in clean.stdout
    dirty = run_skill("cp-writing", ["--check", "-"], ctx_env, python_cmd, stdin="A robust and seamless solution.\n")
    assert dirty.returncode == 1 and "[crutch]" in dirty.stdout


def test_the_skill_never_writes_to_the_context(ctx_env, python_cmd, tmp_path):
    before = sorted(p.name for p in tmp_path.rglob("*"))
    run_skill("cp-writing", ["--check", "-"], ctx_env, python_cmd, stdin="robust\n")
    assert sorted(p.name for p in tmp_path.rglob("*")) == before


def test_the_hint_is_one_quiet_line():
    assert writing.hint("@ana, confirm by Wednesday 2026-12-09.") == ""
    assert writing.hint("A robust solution.").startswith("✍ ") and "\n" not in writing.hint("A robust solution.")


def test_the_new_skill_carries_no_company_names():
    """The project stays free of any employer's vocabulary."""
    f = REPO_ROOT / ".staging" / "banned-terms.txt"
    banned = [t.strip().lower() for t in f.read_text(encoding="utf-8").splitlines() if t.strip()] if f.is_file() else []
    for path in list((REPO_ROOT / "skills" / "cp-writing").rglob("*")) + [REPO_ROOT / "skills" / "_shared" / "writing.py"]:
        if path.is_file() and path.suffix in (".md", ".py"):
            assert not any(b in path.read_text(encoding="utf-8").lower() for b in banned), path
