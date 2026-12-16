"""The Claude Code plugin packaging and the independent reviewer agent (ADR-0030)."""
import json
import re

from conftest import REPO_ROOT, SKILLS_DIR

PLUGIN = REPO_ROOT / ".claude-plugin"


def load(name):
    return json.loads((PLUGIN / name).read_text(encoding="utf-8"))


def test_the_manifest_names_the_plugin_and_its_marketplace_lists_it():
    plugin, market = load("plugin.json"), load("marketplace.json")
    assert plugin["name"] == "core-product-skills" and plugin["license"] == "MIT" and plugin["version"]
    assert [p["name"] for p in market["plugins"]] == [plugin["name"]]
    assert (REPO_ROOT / market["plugins"][0]["source"] / ".claude-plugin" / "plugin.json").is_file()


def test_the_descriptions_state_the_real_number_of_skills():
    n = len([p for p in SKILLS_DIR.glob("cp-*/SKILL.md")])
    assert f"{n} skills" in load("plugin.json")["description"]
    assert f"{n} skills" in load("marketplace.json")["plugins"][0]["description"]


def test_every_skill_has_its_script_next_to_the_shared_helpers():
    """A plugin copies the tree as it is: each skill must find `_shared/` one level up, as the install script lays it out."""
    assert (SKILLS_DIR / "_shared" / "discipline.py").is_file()
    for skill in SKILLS_DIR.glob("cp-*/SKILL.md"):
        assert (skill.parent / "scripts" / "run.py").is_file(), skill.parent.name


def test_the_manifests_carry_no_personal_email_or_secret():
    for name in ("plugin.json", "marketplace.json"):
        text = (PLUGIN / name).read_text(encoding="utf-8")
        assert "@" not in text.replace("https://", ""), name


def agent():
    return (REPO_ROOT / "agents" / "cp-reviewer.md").read_text(encoding="utf-8")


def test_the_reviewer_agent_is_well_formed_and_read_only_on_the_project():
    text = agent()
    meta = dict(re.findall(r"^(\w+):\s*(.+)$", text.split("---")[1], re.M))
    assert meta["name"] == "cp-reviewer" and len(meta["description"]) > 80
    assert "Edit" not in meta["tools"] and "Write" not in meta["tools"]


def test_the_reviewer_returns_the_format_cp_review_records_and_never_records():
    text = agent()
    for part in ("--package", "## Verdict", "## Spec", "## Quality", "## Findings", "Cannot verify:", "Red triage",
                 "Decisions", "verify profile", "--record"):
        assert part in text, part
    assert "Recording is the main agent's step" in text


def test_the_commands_the_agent_names_exist_in_cp_review():
    run = (SKILLS_DIR / "cp-review" / "scripts" / "run.py").read_text(encoding="utf-8")
    for flag in re.findall(r"cp-review/scripts/run\.py\s+(--[a-z]+)", agent()):
        assert f'"{flag}"' in run, flag
