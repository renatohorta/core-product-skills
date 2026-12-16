"""cp-product-marketing: launch and campaign plans, and the cards of their in-product work (ADR-0031)."""
from pathlib import Path

import pytest

from conftest import EXIT_NEEDS_CONSENT, EXIT_OK, EXIT_USAGE
from test_context_persistence import run_skill

from _shared import cards, marketing

LAUNCH = """# Product Marketing Manager

## Positioning
For admins who rebuild reports by hand, the export gives them the data in one click, unlike the screenshot workaround.

## Audience and Segments
- Admins of teams with more than 10 users.

## Launch Plan
Week 1 changelog and banner; week 2 an e-mail written here and sent by the owner.

## Messaging
Export your data in one click.

## Success Metrics
- 30% of active admins use the export within 30 days, by 2027-02-01.

## Risks and Dependencies
Large accounts may time out.

## In-Product Work

### [changelog] Add the export entry
- Story: As an admin I want to read what is new so that I know the export exists
- Criteria: the entry appears in the changelog; it links to the help page

### [banner] Announce the export
- Story: As an admin I want a short notice so that I try the export
- Criteria: shown once per user; can be dismissed; links to the feature
"""

CAMPAIGN = """# Lifecycle and Growth Marketer

## Engagement Goal
24% of new admins sign up but only 9% invite a teammate in the first week; we want 15% by 2027-03-01.

## Segments and Triggers
Admins who signed up and did not invite anyone within 3 days. Excluded: people who opted out.

## Campaign Brief
A three-step sequence: day 3 tip, day 5 example, day 7 offer to help. Text for the e-mails is in Messaging.

## Messaging
Invite one teammate and see the report together.

## Measurement Plan
Metric: invited a teammate within 7 days. Baseline 9%, target 15% by 2027-03-01, against a 20% holdout (cp-analytics --plan).

## In-Product Work

### [walkthrough] Invite a teammate tour
- Story: As a new admin I want a short tour so that I invite someone
- Criteria: starts on day 3 if nobody was invited; can be skipped; ends on the invite screen
"""


def run(args, env, python_cmd, stdin=None):
    return run_skill("cp-product-marketing", args, env, python_cmd, stdin=stdin)


def rec(doc, env, python_cmd, *extra):
    return run(["--record", "-", *extra], env, python_cmd, stdin=doc)


def folder(env):
    return Path(env["RUP_CONTEXT_DIR"])


def test_the_launch_packet_shows_the_role_artifacts_and_item_format(ctx_env, python_cmd):
    r = run(["Launch the CSV export", "--mode", "launch"], ctx_env, python_cmd)
    assert r.returncode == EXIT_OK, r.stdout + r.stderr
    for part in ("Product Marketing Manager", "Positioning", "Success Metrics", "In-Product Work", "### [banner]",
                 "notification, walkthrough, banner, changelog, other", "Nothing is sent or published",
                 "cp-product-marketing-launch.md"):
        assert part in r.stdout, part
    assert "Engagement Goal" not in r.stdout


def test_the_campaign_packet_has_its_own_role(ctx_env, python_cmd):
    r = run(["Get admins to invite a teammate", "--mode", "campaign"], ctx_env, python_cmd)
    assert "Lifecycle and Growth Marketer" in r.stdout and "Measurement Plan" in r.stdout and "Positioning" not in r.stdout


def test_the_packet_needs_a_mode_and_a_briefing(ctx_env, python_cmd):
    assert run(["x"], ctx_env, python_cmd).returncode == EXIT_USAGE
    assert run(["--mode", "launch"], ctx_env, python_cmd).returncode == EXIT_USAGE


def test_each_mode_is_recorded_in_its_own_file(ctx_env, python_cmd):
    assert rec(LAUNCH, ctx_env, python_cmd, "x").returncode == EXIT_OK
    assert rec(CAMPAIGN, ctx_env, python_cmd, "x").returncode == EXIT_OK
    names = sorted(p.name for p in (folder(ctx_env) / "docs" / "04-transition").glob("cp-product-marketing-*.md"))
    assert names == ["cp-product-marketing-campaign.md", "cp-product-marketing-launch.md"]
    assert "cp-product-marketing" in (folder(ctx_env) / "tracking" / "rup-log.md").read_text(encoding="utf-8")


def test_recording_offers_the_cards_but_creates_none(ctx_env, python_cmd):
    r = rec(LAUNCH, ctx_env, python_cmd, "x")
    assert "2 in-product item(s) can become cards" in r.stdout
    assert list((folder(ctx_env) / "kanban" / "1-backlog").glob("*.md")) == []


@pytest.mark.parametrize("bad,expected", [
    (LAUNCH.replace("## Risks and Dependencies", "## Risks"), "missing"),
    (LAUNCH.replace("30% of active admins use the export within 30 days, by 2027-02-01.", "Improve adoption."), "`## Success Metrics` has no number"),
    (CAMPAIGN.replace("Metric: invited a teammate within 7 days. Baseline 9%, target 15% by 2027-03-01, against a 20% holdout (cp-analytics --plan).", "Measure it somehow."), "`## Measurement Plan` has no number"),
    (LAUNCH.replace("### [banner]", "### [popup]"), "the type must be one of"),
    (LAUNCH.replace("- Story: As an admin I want a short notice so that I try the export\n", ""), "needs `- Story"),
    (LAUNCH.replace("- Criteria: shown once per user; can be dismissed; links to the feature\n", ""), "needs `- Criteria"),
    (LAUNCH.split("## In-Product Work")[0] + "## In-Product Work\n\nNone\n", "needs a reason"),
    (LAUNCH.split("## In-Product Work")[0] + "## In-Product Work\n\nsome text, no blocks\n", "no `### [type] title` block"),
])
def test_an_invalid_plan_writes_nothing(ctx_env, python_cmd, bad, expected):
    r = rec(bad, ctx_env, python_cmd, "x")
    assert r.returncode == EXIT_USAGE and expected in r.stdout, r.stdout
    assert not list((folder(ctx_env) / "docs").glob("*/cp-product-marketing-*.md"))


def test_a_plan_with_nothing_in_the_product_needs_a_reason_and_makes_no_cards(ctx_env, python_cmd):
    text = LAUNCH.split("## In-Product Work")[0] + "## In-Product Work\n\nnone — the launch is an e-mail to existing customers only\n"
    assert rec(text, ctx_env, python_cmd, "x").returncode == EXIT_OK
    r = run(["--cards", "--mode", "launch", "--epic-title", "E"], ctx_env, python_cmd)
    assert r.returncode == EXIT_USAGE and "no cards to create" in r.stdout


def test_a_document_of_unknown_mode_is_refused(ctx_env, python_cmd):
    r = rec("## Messaging\n\nhello\n", ctx_env, python_cmd, "x")
    assert r.returncode == EXIT_USAGE and "cannot tell the mode" in r.stdout


def test_cards_become_an_epic_and_one_story_per_item_with_numbered_criteria(ctx_env, python_cmd):
    rec(LAUNCH, ctx_env, python_cmd, "x")
    r = run(["--cards", "--mode", "launch", "--epic-title", "Launch CSV export"], ctx_env, python_cmd)
    assert r.returncode == EXIT_OK, r.stdout + r.stderr
    ctx = folder(ctx_env)
    epic, s1, s2 = cards.get(ctx, "EP-001"), cards.get(ctx, "ST-001"), cards.get(ctx, "ST-002")
    assert epic.type == "epic" and s1.type == "story" and s1.meta["parent"] == "EP-001"
    assert s1.title == "[changelog] Add the export entry" and s2.title == "[banner] Announce the export"
    assert "ST-002/AC-3" in s2.body and "can be dismissed" in s2.body
    assert s1.meta["source"] == "cp-product-marketing#cp-product-marketing-launch.md" and "1-backlog" == s1.status


def test_cards_need_a_recorded_plan_a_title_and_the_standard(ctx_env, clean_env, tmp_path, python_cmd):
    assert run(["--cards", "--mode", "launch"], ctx_env, python_cmd).returncode == EXIT_USAGE
    r = run(["--cards", "--mode", "launch", "--epic-title", "E"], ctx_env, python_cmd)
    assert r.returncode == EXIT_USAGE and "no recorded launch plan" in r.stdout
    env = dict(clean_env)
    env["RUP_CONTEXT_DIR"] = str(tmp_path / "p" / ".context")
    assert run(["--cards", "--mode", "launch", "--epic-title", "E"], env, python_cmd).returncode == EXIT_NEEDS_CONSENT
    assert rec(LAUNCH, env, python_cmd, "x").returncode == EXIT_NEEDS_CONSENT


def test_the_cards_skill_never_sends_anything():
    """The skill and its helper import nothing that reaches the network."""
    import re
    root = Path(__file__).resolve().parent.parent / "skills"
    for path in (root / "cp-product-marketing" / "scripts" / "run.py", root / "_shared" / "marketing.py"):
        text = path.read_text(encoding="utf-8")
        assert not re.search(r"\b(urllib|requests|http\.client|socket|smtplib|subprocess)\b", text), path


def test_infer_mode_reads_the_headings():
    assert marketing.infer_mode(LAUNCH) == "launch" and marketing.infer_mode(CAMPAIGN) == "campaign"
    assert marketing.infer_mode(LAUNCH + CAMPAIGN) is None
