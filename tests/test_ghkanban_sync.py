"""cp-backlog --github sync against a fake gh (ST-014/AC-2, AC-3, AC-4)."""
import json
import os
import sys
from pathlib import Path

import pytest

from _shared import cards, ghkanban as gk
from test_ghkanban_plan import ctx, write_card  # noqa: F401  (fixtures)

FAKE = Path(__file__).parent / "fake_gh_write.py"
WRITES = {("issue", "create"), ("issue", "edit"), ("issue", "close"), ("issue", "reopen"), ("label", "create")}


@pytest.fixture
def gh(tmp_path, monkeypatch):
    state = tmp_path / "gh-state.json"
    state.write_text(json.dumps({"user": "renatohorta", "repo": "o/r", "labels": [], "milestones": [], "issues": []}))
    monkeypatch.setenv("FAKE_GHW_STATE", str(state))
    g = gk.Gh([sys.executable, str(FAKE)])
    g.state = lambda: json.loads(state.read_text())
    return g


def writes(gh):
    out = []
    for c in gh.state()["calls"]:
        if tuple(c[:2]) in WRITES or (c[0] == "api" and "-f" in c):
            out.append(c)
    return out


def quiet(*_):
    pass


def test_plan_only_writes_nothing(ctx, gh):
    """ST-014/AC-1: without yes it prints the plan and the account, and writes neither GitHub nor the map."""
    lines = []
    plan = gk.sync(ctx, "o/r", gh, yes=False, out=lines.append)
    assert writes(gh) == [] and not gk.map_path(ctx).exists()
    assert "escrevendo como: renatohorta" in lines[0] and "5 create" in lines[0] + lines[1]
    assert len(plan["issues"]) == 5


def test_sync_creates_labels_milestones_issues_and_closes_done_cards(ctx, gh):
    """ST-014/AC-2: everything the plan said, in GitHub, and the map to find it again."""
    gk.sync(ctx, "o/r", gh, yes=True, out=quiet)
    st = gh.state()
    assert {"cp:epic", "cp:task", "prio:Must", "prio:Wont", "col:3-doing", "col:7-done"} <= set(st["labels"])
    assert [m["title"] for m in st["milestones"]] == ["R1-I1 · Primeiro acesso"]
    by_title = {i["title"]: i for i in st["issues"]}
    assert set(by_title) == {"[EP-001] Portal", "[ST-001] Login com Google", "[TK-001] Endpoint", "[TK-002] Tela", "[BUG-001] Crash no login"}
    tk1 = by_title["[TK-001] Endpoint"]
    assert tk1["state"] == "closed" and "col:7-done" in tk1["labels"] and tk1["milestone"] == "R1-I1 · Primeiro acesso"
    assert by_title["[TK-002] Tela"]["state"] == "open" and "prio:Wont" in by_title["[TK-002] Tela"]["labels"]
    m = gk.load_map(ctx)
    assert m["repo"] == "o/r" and set(m["cards"]) == {"EP-001", "ST-001", "TK-001", "TK-002", "BUG-001"}


def test_links_between_parents_and_children_use_the_real_issue_numbers(ctx, gh):
    """ST-014/AC-2: the story's issue lists its tasks as '#N', and a task points to its story."""
    gk.sync(ctx, "o/r", gh, yes=True, out=quiet)
    st = gh.state()
    num = {i["title"].split("]")[0][1:]: i["number"] for i in st["issues"]}
    story = next(i for i in st["issues"] if i["title"].startswith("[ST-001]"))
    assert f"- [x] #{num['TK-001']} TK-001" in story["body"] and f"- [ ] #{num['TK-002']} TK-002" in story["body"]
    task = next(i for i in st["issues"] if i["title"].startswith("[TK-002]"))
    assert f"Parte de ST-001 (#{num['ST-001']})" in task["body"]


def test_a_second_sync_writes_nothing(ctx, gh):
    """ST-014/AC-3: idempotent. Same cards, no write call at all."""
    gk.sync(ctx, "o/r", gh, yes=True, out=quiet)
    before = len(writes(gh))
    gk.sync(ctx, "o/r", gh, yes=True, out=quiet)
    assert len(writes(gh)) == before


def test_moving_a_card_swaps_only_the_column_label(ctx, gh):
    """ST-014/AC-3: update the changed card; human labels stay."""
    gk.sync(ctx, "o/r", gh, yes=True, out=quiet)
    state_file = Path(os.environ["FAKE_GHW_STATE"])
    data = json.loads(state_file.read_text())
    next(i for i in data["issues"] if i["title"].startswith("[TK-002]"))["labels"].append("good first issue")
    state_file.write_text(json.dumps(data))
    cards.move(ctx, "TK-002", "3-doing", "start", actor="t")
    gk.sync(ctx, "o/r", gh, yes=True, out=quiet)
    tk2 = next(i for i in gh.state()["issues"] if i["title"].startswith("[TK-002]"))
    assert "col:3-doing" in tk2["labels"] and "col:2-todo" not in tk2["labels"] and "good first issue" in tk2["labels"]
    assert "coluna **3-doing**" in tk2["body"]


def test_moving_to_done_closes_and_moving_back_reopens(ctx, gh):
    """ST-014/AC-2: 7-done closes the issue; leaving it reopens."""
    gk.sync(ctx, "o/r", gh, yes=True, out=quiet)
    cards.move(ctx, "BUG-001", "7-done", "fixed", actor="t")
    cards.move(ctx, "TK-001", "3-doing", "regressed", actor="t")
    gk.sync(ctx, "o/r", gh, yes=True, out=quiet)
    by = {i["title"].split("]")[0][1:]: i for i in gh.state()["issues"]}
    assert by["BUG-001"]["state"] == "closed" and by["TK-001"]["state"] == "open"


def test_wrong_account_stops_before_any_write(ctx, gh):
    """ST-014/AC-4: --expect-user protects against writing as the wrong GitHub account."""
    with pytest.raises(gk.GhKanbanError, match="renatohorta"):
        gk.sync(ctx, "o/r", gh, yes=True, expect_user="alguem-da-empresa", out=quiet)
    assert writes(gh) == [] and not gk.map_path(ctx).exists()


def test_the_repository_is_pinned_after_the_first_sync(ctx, gh):
    """ST-014/AC-4: a second repository is refused: the map belongs to the first."""
    gk.sync(ctx, "o/r", gh, yes=True, out=quiet)
    n = len(writes(gh))
    with pytest.raises(gk.GhKanbanError, match="o/r"):
        gk.sync(ctx, "outra/org", gh, yes=True, out=quiet)
    assert len(writes(gh)) == n


def test_nothing_is_ever_deleted_and_orphans_are_only_reported(ctx, gh):
    """ST-014/AC-4: a card that left the board keeps its issue."""
    gk.sync(ctx, "o/r", gh, yes=True, out=quiet)
    (ctx / "kanban" / "2-todo" / "TK-002.md").unlink()
    lines = []
    gk.sync(ctx, "o/r", gh, yes=True, out=lines.append)
    assert any("órfão" in l and "TK-002" in l for l in lines)
    assert len(gh.state()["issues"]) == 5 and all(c[0] != "delete" for c in gh.state()["calls"])


def test_issues_that_already_exist_are_adopted_not_duplicated(ctx, gh):
    """ST-014/AC-3: a lost map is rebuilt from the '[ID]' titles on GitHub."""
    gk.sync(ctx, "o/r", gh, yes=True, out=quiet)
    gk.map_path(ctx).unlink()
    gk.sync(ctx, "o/r", gh, yes=True, out=quiet)
    assert len(gh.state()["issues"]) == 5
    assert set(gk.load_map(ctx)["cards"]) == {"EP-001", "ST-001", "TK-001", "TK-002", "BUG-001"}


def test_only_limits_the_cards(ctx, gh):
    """ST-014/AC-2: --only mirrors a subset (for example one epic's work)."""
    gk.sync(ctx, "o/r", gh, yes=True, only={"TK-002"}, out=quiet)
    assert [i["title"] for i in gh.state()["issues"]] == ["[TK-002] Tela"]


def test_sync_without_consent_exits_5_and_writes_nothing(tmp_path, gh):
    """ST-014/AC-4: the .context/ must be authorized, like every writing skill."""
    c = tmp_path / "x" / ".context"
    write_card(c, "TK-001", "task", "Sozinho", "1-backlog")
    with pytest.raises(SystemExit) as e:
        gk.sync(c, "o/r", gh, yes=True, out=quiet)
    assert e.value.code == 5 and writes(gh) == []


@pytest.mark.parametrize("bad", [["repo", "delete", "o/r"], ["issue", "delete", "1"], ["api", "repos/o/r", "-X", "DELETE"],
                                 ["api", "repos/o/r/issues/1", "-f", "state=closed"], ["pr", "merge", "1"],
                                 ["release", "create", "v1"], ["project", "delete", "1"], ["secret", "set", "X"]])
def test_the_wrapper_refuses_everything_outside_its_allowlist(bad):
    """ST-014/AC-4: no deletes, no merges, no secrets, no repo changes."""
    with pytest.raises(gk.GhKanbanError):
        gk.assert_allowed(bad)
