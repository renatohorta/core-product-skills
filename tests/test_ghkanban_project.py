"""cp-backlog --github sync --project: the card column in a Project v2, against a fake gh (ST-015)."""
import json

from _shared import cards, ghkanban as gk
from test_ghkanban_sync import gh, quiet  # noqa: F401  (fixtures)
from test_ghkanban_plan import ctx, write_card  # noqa: F401


def set_state(gh, **kw):
    import os
    path = os.environ["FAKE_GHW_STATE"]
    st = json.load(open(path))
    st.update(kw)
    json.dump(st, open(path, "w"))


def test_project_gets_the_column_field_the_items_and_each_cards_column(ctx, gh):
    """ST-015/AC-1."""
    gk.sync(ctx, "o/r", gh, yes=True, out=quiet, project=("renatohorta", 3))
    pj = gh.state()["project"]
    field = pj["fields"][0]
    assert field["name"] == "Coluna" and [o["name"] for o in field["options"]] == cards.COLUMNS
    assert len(pj["items"]) == 5 and all(i["option"] for i in pj["items"])
    by_url = {i["url"]: i["option"] for i in pj["items"]}
    all_ = cards.load_all(ctx)
    mapping = gk.load_map(ctx)
    for cid, info in mapping["cards"].items():
        assert by_url[f"https://github.com/o/r/issues/{info['issue']}"] == "O_" + all_[cid].status


def test_project_step_is_idempotent_and_follows_a_moved_card(ctx, gh):
    gk.sync(ctx, "o/r", gh, yes=True, out=quiet, project=("renatohorta", 3))
    before = len(gh.state()["calls"])
    lines = []
    gk.sync(ctx, "o/r", gh, yes=True, out=lines.append, project=("renatohorta", 3))
    calls = gh.state()["calls"][before:]
    assert not [c for c in calls if c[:2] in (["project", "item-edit"], ["project", "field-create"])]
    assert any("já reflete" in l for l in lines)
    cid = sorted(gk.load_map(ctx)["cards"])[0]
    path = next(ctx.glob(f"kanban/*/{cid}.md"))
    done = ctx / "kanban" / "7-done"
    done.mkdir(exist_ok=True)
    path.rename(done / path.name)
    gk.sync(ctx, "o/r", gh, yes=True, out=quiet, project=("renatohorta", 3))
    edits = [c for c in gh.state()["calls"][before:] if c[:2] == ["project", "item-edit"]]
    assert len(edits) == 1 and edits[0][-1] == "O_7-done"


def test_without_the_project_scope_issues_still_sync_and_the_step_is_refused(ctx, gh):
    """ST-015/AC-2."""
    set_state(gh, no_project_scope=True)
    lines = []
    plan = gk.sync(ctx, "o/r", gh, yes=True, out=lines.append, project=("renatohorta", 3))
    assert len(gh.state()["issues"]) == 5 and plan["project"] == "refused"
    assert any("gh auth refresh -s project" in l for l in lines)


def test_project_commands_stay_inside_the_allowlist():
    for sub in ("create", "delete", "item-delete", "item-archive", "close"):
        try:
            gk.assert_allowed(["project", sub, "1"])
        except gk.GhKanbanError:
            continue
        raise AssertionError(sub)
