"""cp-discover --triage: scope an incoming request before any work starts (ADR-0030)."""
from pathlib import Path

import pytest

from conftest import EXIT_NEEDS_CONSENT, EXIT_OK, EXIT_USAGE
from test_context_persistence import run_skill

from _shared import triage


def doc(klass="decision", path="schedule", decision="Whether to keep the free plan, decided by the CEO",
        score="value: 4\nurgency: 3\neffort: 2", request="Can you look into churn?"):
    return (f"## Request\n\n{request}\n\n## Class\n\n{klass}\n\n"
            f"## Questions\n\n- decision: {decision}\n- audience: the CEO, not technical\n"
            "- definition: logo churn, monthly, paying accounts only\n- precision: a defensible number\n"
            f"- deadline: Friday, the board meets Monday\n\n## Score\n\n{score}\n\n## Path\n\n{path}\n\n"
            "## Reply\n\nI can have monthly logo churn by Friday. Which plans count as paying?\n")


def discover(args, env, python_cmd, stdin=None):
    return run_skill("cp-discover", args, env, python_cmd, stdin=stdin)


def test_the_packet_lists_classes_questions_and_paths(ctx_env, python_cmd):
    r = discover(["--triage", "can you pull the churn numbers?"], ctx_env, python_cmd)
    assert r.returncode == EXIT_OK, r.stdout + r.stderr
    for part in (*triage.CLASSES, *triage.PATHS, *triage.QUESTIONS, "can you pull the churn numbers?",
                 "no decision", "value x urgency / effort", "--record-triage"):
        assert part in r.stdout, part


def test_the_normal_discovery_packet_still_works(ctx_env, python_cmd):
    r = discover(["a new idea"], ctx_env, python_cmd)
    assert r.returncode == EXIT_OK and "Discovery Facilitator" in r.stdout


def test_recording_writes_a_numbered_request_with_its_priority(ctx_env, python_cmd):
    ctx = Path(ctx_env["RUP_CONTEXT_DIR"])
    r = discover(["--record-triage", "-"], ctx_env, python_cmd, stdin=doc())
    assert r.returncode == EXIT_OK, r.stdout + r.stderr
    assert "REQ-001" in r.stdout and "priority 6.0" in r.stdout and "cp-backlog --new task" in r.stdout
    text = (ctx / "inbox" / "requests" / "REQ-001.md").read_text(encoding="utf-8")
    assert "class: decision" in text and "priority: 6.0" in text and "status: open" in text
    assert "which plans count as paying" in text.lower()
    assert discover(["--record-triage", "-"], ctx_env, python_cmd, stdin=doc()).stdout.startswith("REQ-002")


def test_the_queue_is_sorted_by_priority(ctx_env, python_cmd):
    low = doc(score="value: 1\nurgency: 1\neffort: 5", request="Low one")
    high = doc(score="value: 5\nurgency: 5\neffort: 1", request="High one")
    for text in (low, high):
        assert discover(["--record-triage", "-"], ctx_env, python_cmd, stdin=text).returncode == EXIT_OK
    out = discover(["--triage-queue"], ctx_env, python_cmd).stdout.splitlines()
    assert "High one" in out[0] and "REQ-002" in out[0] and "Low one" in out[1]


def test_an_empty_queue_says_so(ctx_env, python_cmd):
    assert "No open requests" in discover(["--triage-queue"], ctx_env, python_cmd).stdout


@pytest.mark.parametrize("bad,expected", [
    (doc(klass="chat"), "`## Class` must be one of"),
    (doc(path="later"), "`## Path` must be one of"),
    (doc(score="value: 9\nurgency: 3\neffort: 2"), "between 1 and 5"),
    (doc(score="value: 4\nurgency: 3"), "needs `effort"),
    (doc().replace("- deadline: Friday, the board meets Monday\n", ""), "needs `- deadline"),
    (doc().replace("## Reply\n\nI can have", "## Notes\n\nI can have"), "missing `## Reply`"),
    (doc(klass="lookup", path="answer-now", decision="none"), "no decision behind the request"),
    (doc(klass="diagnostic", path="answer-now"), "`answer-now` fits a lookup"),
])
def test_an_invalid_triage_writes_nothing(ctx_env, python_cmd, bad, expected):
    ctx = Path(ctx_env["RUP_CONTEXT_DIR"])
    r = discover(["--record-triage", "-"], ctx_env, python_cmd, stdin=bad)
    assert r.returncode == EXIT_USAGE and expected in r.stdout, r.stdout
    assert not (ctx / "inbox" / "requests").exists()


def test_no_decision_means_exploration_and_scope_first(ctx_env, python_cmd):
    text = doc(klass="exploration", path="scope-first", decision="unknown")
    r = discover(["--record-triage", "-"], ctx_env, python_cmd, stdin=text)
    assert r.returncode == EXIT_OK, r.stdout + r.stderr
    assert "scope-first" in r.stdout and "wait for the answers" in r.stdout


def test_a_lookup_can_be_answered_now(ctx_env, python_cmd):
    text = doc(klass="lookup", path="answer-now", decision="Which plan to quote to a customer on a call")
    assert discover(["--record-triage", "-"], ctx_env, python_cmd, stdin=text).returncode == EXIT_OK


def test_recording_needs_the_standard_authorized(clean_env, tmp_path, python_cmd):
    env = dict(clean_env)
    env["RUP_CONTEXT_DIR"] = str(tmp_path / "p" / ".context")
    r = discover(["--record-triage", "-"], env, python_cmd, stdin=doc())
    assert r.returncode == EXIT_NEEDS_CONSENT
    assert not (tmp_path / "p" / ".context" / "inbox").exists()


def test_priority_is_value_times_urgency_over_effort():
    record, problems = triage.parse(doc(score="value: 3\nurgency: 5\neffort: 4"))
    assert problems == [] and record["priority"] == 3.8
