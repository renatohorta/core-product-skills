"""cp-backlog --github pull: the Project board's column back into the card (ST-016)."""
import json
import os

from _shared import cards, ghkanban as gk
from test_ghkanban_sync import gh, quiet  # noqa: F401
from test_ghkanban_plan import ctx  # noqa: F401


def board_move(gh, cid, ctx, column):
    """Simulate someone dragging the card on the board."""
    n = gk.load_map(ctx)["cards"][cid]["issue"]
    path = os.environ["FAKE_GHW_STATE"]
    st = json.load(open(path))
    for it in st["project"]["items"]:
        if it["url"].endswith(f"/issues/{n}"):
            it["option"] = "O_" + column
    json.dump(st, open(path, "w"))


def synced(ctx, gh):
    gk.sync(ctx, "o/r", gh, yes=True, out=quiet, project=("renatohorta", 1))


def test_a_card_follows_a_move_made_only_on_the_board(ctx, gh):
    """ST-016/AC-1."""
    synced(ctx, gh)
    board_move(gh, "TK-002", ctx, "3-doing")
    lines = []
    r = gk.pull(ctx, gh, yes=False, out=lines.append)
    assert r["moves"] == [("TK-002", "2-todo", "3-doing")] and cards.load_all(ctx)["TK-002"].status == "2-todo"
    gk.pull(ctx, gh, yes=True, out=quiet)
    c = cards.load_all(ctx)["TK-002"]
    assert c.status == "3-doing" and "moved on the GitHub board" in c.body
    assert gk.pull(ctx, gh, yes=True, out=quiet) == {"moves": [], "conflicts": []}
    before = len(gh.state()["calls"])
    gk.sync(ctx, "o/r", gh, yes=True, out=quiet, project=("renatohorta", 1))
    assert not [x for x in gh.state()["calls"][before:] if x[:2] == ["project", "item-edit"]]


def test_a_change_on_both_sides_is_a_conflict_and_nothing_moves(ctx, gh):
    """ST-016/AC-2."""
    synced(ctx, gh)
    board_move(gh, "TK-002", ctx, "3-doing")
    cards.move(ctx, "TK-002", "4-review", "local work", actor="cp-backlog")
    r = gk.pull(ctx, gh, yes=True, out=quiet)
    assert r["moves"] == [] and r["conflicts"] == [("TK-002", "4-review", "3-doing")]
    assert cards.load_all(ctx)["TK-002"].status == "4-review"


def test_pull_without_a_known_project_says_what_to_do(ctx, gh):
    try:
        gk.pull(ctx, gh, out=quiet)
    except gk.GhKanbanError as e:
        assert "--project" in str(e)
    else:
        raise AssertionError
