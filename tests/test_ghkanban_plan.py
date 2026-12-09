"""cp-backlog --github: rendering and planning, no network (ST-014/AC-1, AC-3)."""
from pathlib import Path

import pytest

from _shared import cards, frontmatter, ghkanban as gk


def write_card(ctx, card_id, type_, title, column, parent=None, priority="Should", body="", **extra):
    meta = {"id": card_id, "type": type_, "title": title, "status": column, "parent": parent or "",
            "priority": priority, "source": "", "created_at": "2026-12-01T10:00:00", "updated_at": "2026-12-01T10:00:00"}
    meta.update(extra)
    text = f"# {card_id} — {title}\n\n{body}\n## History\n\n- 2026-12-01T10:00:00 created in 1-backlog\n"
    folder = Path(ctx) / "kanban" / column
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{card_id}.md").write_text(frontmatter.dump(meta, text), encoding="utf-8")


@pytest.fixture
def ctx(tmp_path):
    c = tmp_path / ".context"
    c.mkdir()
    (c / ".rup-standard").write_text("version: 1\nauthorized_by: test\n", encoding="utf-8")
    write_card(c, "EP-001", "epic", "Portal", "3-doing", priority="Must", body="## Goal\nDar acesso.\n## Scope\nLogin.\n",
               iteration="R1-I1", release="R1")
    write_card(c, "ST-001", "story", "Login com Google", "3-doing", parent="EP-001", priority="Must",
               body="## User story\nComo cliente...\n## Acceptance criteria\n- **ST-001/AC-1**: entra\n## Definition of Done\nok\n")
    write_card(c, "TK-001", "task", "Endpoint", "7-done", parent="ST-001", body="## Description\nx\n## Target files\na.py\n## Covers\nST-001/AC-1\n")
    write_card(c, "TK-002", "task", "Tela", "2-todo", parent="ST-001", priority="Won't", body="## Description\ny\n## Target files\nb.py\n## Covers\nST-001/AC-1\n")
    write_card(c, "BUG-001", "bug", "Crash no login", "1-backlog", parent="ST-001", priority="Must", body="## Symptom\ns\n## Reproduction\nr\n")
    (c / "roadmap").mkdir()
    (c / "roadmap" / "R1-I1.md").write_text(frontmatter.dump(
        {"id": "R1-I1", "release": "R1", "phase": "Construction", "goal": "Primeiro acesso", "start": "", "end": ""}, "# R1-I1\n"), encoding="utf-8")
    return c


def card(ctx, cid):
    return cards.load_all(ctx)[cid]


def test_labels_are_type_priority_and_column():
    """ST-014/AC-2: three labels per card; Won't is spelled without the apostrophe."""
    t = cards.Card("TK-9", "task", "x", "3-doing", {"priority": "Won't"}, "", Path("x"))
    assert gk.labels_for(t) == ["cp:task", "prio:Wont", "col:3-doing"]


def test_title_carries_the_card_id(ctx):
    """ST-014/AC-2: the ID in the title is how the card is found again."""
    assert gk.issue_title(card(ctx, "TK-001")) == "[TK-001] Endpoint"


def test_body_has_the_marker_the_card_content_the_history_and_no_duplicate_heading(ctx):
    """ST-014/AC-2: marker, facts line, the card's sections, the history folded away."""
    all_ = cards.load_all(ctx)
    body = gk.issue_body(all_["ST-001"], all_, {})
    assert body.startswith("<!-- cp-card:ST-001 -->")
    assert "**ST-001** · story · prioridade **Must** · coluna **3-doing**" in body
    assert "## Acceptance criteria" in body and "**ST-001/AC-1**" in body
    assert "# ST-001 —" not in body                          # the issue title already says it
    assert "<details>" in body and "created in 1-backlog" in body
    assert body.count("## History") == 0


def test_parent_and_children_links_use_issue_numbers_when_known(ctx):
    """ST-014/AC-2: 'Parte de #N' on the child, a checklist of children on the parent (done ones ticked)."""
    all_ = cards.load_all(ctx)
    nums = {"EP-001": 1, "ST-001": 2, "TK-001": 3, "TK-002": 4}
    child = gk.issue_body(all_["TK-001"], all_, nums)
    assert "Parte de ST-001 (#2)" in child
    parent = gk.issue_body(all_["ST-001"], all_, nums)
    assert "- [x] #3 TK-001" in parent and "- [ ] #4 TK-002" in parent
    assert "Parte de EP-001 (#1)" in parent
    bare = gk.issue_body(all_["TK-001"], all_, {})
    assert "Parte de ST-001" in bare and "(#" not in bare.split("Parte de ST-001")[1].split("\n")[0]


def test_milestone_comes_from_the_planned_iteration_down_the_tree(ctx):
    """ST-014/AC-2: the epic's iteration is inherited by its stories, tasks and bugs."""
    all_ = cards.load_all(ctx)
    its = gk.iterations(ctx)
    assert its == {"R1-I1": "R1-I1 · Primeiro acesso"}
    for cid in ("EP-001", "ST-001", "TK-001", "BUG-001"):
        assert gk.milestone_of(all_[cid], all_, its) == "R1-I1 · Primeiro acesso"
    write_card(ctx, "EP-002", "epic", "Outro", "1-backlog")
    all_ = cards.load_all(ctx)
    assert gk.milestone_of(all_["EP-002"], all_, its) is None


def test_plan_with_an_empty_map_creates_everything_parents_first(ctx):
    """ST-014/AC-1: epics, then stories, then tasks and bugs."""
    p = gk.build_plan(ctx, "o/r", {"cards": {}}, remote=[])
    kinds = [(o["id"], o["action"]) for o in p["issues"]]
    ids = [i for i, _ in kinds]
    assert ids[0] == "EP-001" and ids[1] == "ST-001" and set(ids[2:]) == {"BUG-001", "TK-001", "TK-002"}
    assert all(a == "create" for _, a in kinds)
    assert {"cp:epic", "cp:story", "cp:task", "cp:bug", "prio:Must", "col:7-done"} <= {l[0] for l in p["labels"]}
    assert p["milestones"] == ["R1-I1 · Primeiro acesso"]


def test_plan_after_a_sync_keeps_what_did_not_change_and_acts_on_what_did(ctx):
    """ST-014/AC-3: unchanged -> keep; moved -> update; moved to 7-done -> close; back from done -> reopen."""
    first = gk.build_plan(ctx, "o/r", {"cards": {}}, remote=[])
    mapping = gk.mapping_after(first, {o["id"]: 10 + i for i, o in enumerate(first["issues"])})
    again = gk.build_plan(ctx, "o/r", mapping, remote=[])
    assert {o["action"] for o in again["issues"]} == {"keep"}
    cards.move(ctx, "TK-002", "3-doing", "start", actor="t")
    cards.move(ctx, "BUG-001", "7-done", "done", actor="t")
    cards.move(ctx, "TK-001", "3-doing", "reopen", actor="t")
    plan = {o["id"]: o["action"] for o in gk.build_plan(ctx, "o/r", mapping, remote=[])["issues"]}
    assert plan["TK-002"] == "update" and plan["BUG-001"] == "close" and plan["TK-001"] == "reopen"
    assert plan["EP-001"] in ("keep", "update")


def test_issues_already_on_github_are_adopted_by_their_id(ctx):
    """ST-014/AC-3: a lost map does not duplicate issues: '[TK-001] ...' on GitHub is matched by the ID."""
    remote = [{"number": 41, "title": "[TK-001] Endpoint", "state": "OPEN", "labels": [{"name": "cp:task"}]}]
    p = gk.build_plan(ctx, "o/r", {"cards": {}}, remote=remote)
    tk = next(o for o in p["issues"] if o["id"] == "TK-001")
    assert tk["action"] in ("update", "close") and tk["number"] == 41


def test_cards_that_left_the_board_are_reported_never_deleted(ctx):
    """ST-014/AC-4: an orphan stays on GitHub; the plan only says so."""
    mapping = {"repo": "o/r", "cards": {"TK-099": {"issue": 77, "hash": "x", "state": "open", "labels": []}}}
    p = gk.build_plan(ctx, "o/r", mapping, remote=[])
    assert p["orphans"] == [("TK-099", 77)]
    assert all(o["id"] != "TK-099" for o in p["issues"])
