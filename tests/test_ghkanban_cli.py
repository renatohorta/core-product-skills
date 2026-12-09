"""cp-backlog --github plan|sync through the real CLI, with a fake gh (ST-014)."""
import json
import shlex
import sys
from pathlib import Path

import pytest

from conftest import EXIT_NEEDS_CONSENT, EXIT_OK, EXIT_USAGE
from test_context_persistence import run_skill
from test_ghkanban_plan import write_card

FAKE = Path(__file__).parent / "fake_gh_write.py"


@pytest.fixture
def board(ctx_env, tmp_path):
    ctx = Path(ctx_env["RUP_CONTEXT_DIR"])
    write_card(ctx, "EP-001", "epic", "Portal", "3-doing", priority="Must", body="## Goal\ng\n## Scope\ns\n")
    write_card(ctx, "ST-001", "story", "Login", "3-doing", parent="EP-001",
               body="## User story\nu\n## Acceptance criteria\n- **ST-001/AC-1**: a\n## Definition of Done\nok\n")
    write_card(ctx, "TK-001", "task", "Endpoint", "2-todo", parent="ST-001", body="## Description\nd\n## Target files\nf\n## Covers\nST-001/AC-1\n")
    state = tmp_path / "gh.json"
    state.write_text(json.dumps({"user": "renatohorta", "repo": "o/r", "labels": [], "milestones": [], "issues": []}))
    env = dict(ctx_env, CP_GH=f"{sys.executable} {shlex.quote(str(FAKE))}", FAKE_GHW_STATE=str(state))
    env["_STATE"] = str(state)
    return env, ctx, state


def backlog(args, env, python_cmd):
    return run_skill("cp-backlog", args, env, python_cmd)


def test_plan_prints_the_account_and_the_actions_and_writes_nothing(board, python_cmd):
    """ST-014/AC-1: --github plan is read-only."""
    env, ctx, state = board
    r = backlog(["--github", "plan", "--repo", "o/r"], env, python_cmd)
    assert r.returncode == EXIT_OK, r.stdout + r.stderr
    assert "escrevendo como: renatohorta" in r.stdout and "3 create" in r.stdout
    calls = json.loads(state.read_text()).get("calls", [])
    assert not any(c[:2] in (["issue", "create"], ["label", "create"]) for c in calls)
    assert not (ctx / "github" / "map.json").exists()


def test_sync_without_yes_only_shows_the_plan(board, python_cmd):
    """ST-014/AC-2: the explicit --yes is what writes."""
    env, ctx, state = board
    r = backlog(["--github", "sync", "--repo", "o/r"], env, python_cmd)
    assert r.returncode == EXIT_OK and "--yes" in r.stdout
    assert json.loads(state.read_text())["issues"] == []


def test_sync_with_yes_creates_the_issues_and_the_map(board, python_cmd):
    """ST-014/AC-2: issues, labels and the map file."""
    env, ctx, state = board
    r = backlog(["--github", "sync", "--repo", "o/r", "--yes", "--expect-user", "renatohorta"], env, python_cmd)
    assert r.returncode == EXIT_OK, r.stdout + r.stderr
    assert "Aplicado" in r.stdout and "3 create" in r.stdout
    st = json.loads(state.read_text())
    assert [i["title"] for i in st["issues"]] == ["[EP-001] Portal", "[ST-001] Login", "[TK-001] Endpoint"]
    assert json.loads((ctx / "github" / "map.json").read_text())["repo"] == "o/r"


def test_wrong_user_and_missing_repo_are_usage_errors(board, python_cmd):
    """ST-014/AC-4: exit 1, nothing written."""
    env, ctx, state = board
    r = backlog(["--github", "sync", "--repo", "o/r", "--yes", "--expect-user", "outra-conta"], env, python_cmd)
    assert r.returncode == EXIT_USAGE and "outra-conta" in r.stdout
    assert backlog(["--github", "plan"], env, python_cmd).returncode == EXIT_USAGE          # --repo is required
    assert backlog(["--github", "plan", "--repo", "sem-barra"], env, python_cmd).returncode == EXIT_USAGE
    assert json.loads(state.read_text())["issues"] == []


def test_missing_gh_is_a_clear_error(board, python_cmd):
    """ST-014/AC-4: no gh binary -> exit 1 saying so."""
    env, ctx, state = board
    env = dict(env, CP_GH="definitely-not-a-binary-xyz")
    r = backlog(["--github", "plan", "--repo", "o/r"], env, python_cmd)
    assert r.returncode == EXIT_USAGE and "not installed" in r.stdout


def test_only_flag_limits_the_mirror(board, python_cmd):
    """ST-014/AC-2: --only EP-001,ST-001."""
    env, ctx, state = board
    r = backlog(["--github", "sync", "--repo", "o/r", "--yes", "--only", "EP-001,ST-001"], env, python_cmd)
    assert r.returncode == EXIT_OK
    assert len(json.loads(state.read_text())["issues"]) == 2
