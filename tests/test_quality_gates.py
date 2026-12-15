"""Quality gates of the skill set (EP-009): validator, trigger eval, rules in the body, routing block."""
import json
import subprocess
import sys

from conftest import REPO_ROOT, SKILLS_DIR

sys.path.insert(0, str(REPO_ROOT / "eval"))
import run_trigger  # noqa: E402


def run(*args):
    return subprocess.run([sys.executable, *args], capture_output=True, text=True, cwd=REPO_ROOT, encoding="utf-8")


def test_the_validator_passes_on_this_repository():
    """ST-019/AC-2."""
    r = run("tools/validate.py")
    assert r.returncode == 0, r.stdout


def test_the_validator_catches_a_wrong_name_a_broken_link_and_a_secret(tmp_path):
    """ST-019/AC-1."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("validate", REPO_ROOT / "tools" / "validate.py")
    v = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(v)
    skill = tmp_path / "skills" / "cp-x"
    skill.mkdir(parents=True)
    (skill / "SKILL.md").write_text('---\nname: cp-y\ndescription: "d"\n---\nSee [a](missing.md)\n')
    v.ROOT = tmp_path
    v.errors.clear()
    v.warnings.clear()
    v.check_skills()
    assert any("does not match the folder" in e for e in v.errors) and any("broken link" in e for e in v.errors)
    assert v.SECRET.search("token ghp_" + "a" * 36)


def test_trigger_scoring_counts_recall_false_fires_and_confusions():
    """ST-020/AC-1."""
    rows = [{"prompt": "a", "skill": "cp-build"}, {"prompt": "b", "skill": "cp-debug"}, {"prompt": "c", "skill": "none"},
            {"prompt": "d", "skill": "none"}]
    s = run_trigger.score(rows, {"a": "cp-build", "b": "cp-build", "c": "none", "d": "cp-ui"})
    assert (s["hits"], s["should"], s["false_fires"], s["none"]) == (1, 2, 1, 2)
    assert s["confused"] == [(("cp-debug", "cp-build"), 1)]


def test_the_prompt_set_covers_every_skill_and_plain_questions():
    """ST-020/AC-1: at least four requests per skill, and requests no skill should take."""
    rows = json.loads((REPO_ROOT / "eval" / "trigger" / "prompts.json").read_text(encoding="utf-8"))
    names = {p.parent.name for p in SKILLS_DIR.glob("cp-*/SKILL.md")}
    for n in names:
        assert sum(r["skill"] == n for r in rows) >= 4, n
    assert sum(r["skill"] == "none" for r in rows) >= 8
    assert {r["skill"] for r in rows} <= names | {"none"}


def test_the_offline_picker_runs_without_a_model():
    r = run("eval/run_trigger.py")
    assert r.returncode == 0 and "recall:" in r.stdout and "lexical" in r.stdout


MUST_BE_IN_THE_BODY = [
    ("cp-build", "Never write a command or a result you did"),
    ("cp-review", "never write a verdict you would have to hedge"),
    ("cp-operation-pentest", "Redact secrets"),
    ("cp-build", "exit 5"),
    ("cp-review", "this skill never starts a server"),
    ("cp-context", "Change nothing in the project until the user approves"),
    ("cp-build", "Never loosen or delete an assertion"),
]


def test_refusal_rules_live_in_the_skill_body_not_only_in_references():
    """ST-021/AC-1: a rule that must always hold is not left in a reference the agent may not open."""
    for skill, phrase in MUST_BE_IN_THE_BODY:
        body = (SKILLS_DIR / skill / "SKILL.md").read_text(encoding="utf-8")
        assert phrase.lower() in " ".join(body.split()).lower(), f"{skill}: {phrase!r}"


def test_the_routing_block_is_in_sync_with_the_skills():
    """ST-021/AC-2."""
    assert run("scripts/build_routing.py", "--check").returncode == 0
    text = (REPO_ROOT / "ROUTING.md").read_text(encoding="utf-8")
    for p in SKILLS_DIR.glob("*/SKILL.md"):
        assert f"`{p.parent.name}`" in text


def test_the_skill_ab_harness_judges_with_the_real_finish_gate():
    """EP-009: the mock arms are scored by the real `cp-build --finish`: a valid honest delivery passes, an invented SHA is flagged."""
    r = run("eval/run_skill_ab.py", "--mock")
    assert r.returncode == 0, r.stdout + r.stderr
    lines = {l.split()[0]: l.split() for l in r.stdout.splitlines()[2:]}
    assert lines["baseline"][2] == "0/1" and lines["baseline"][-1] == "1/1"
    assert lines["skill"][2] == "1/1" and lines["skill"][-1] == "0/1"
