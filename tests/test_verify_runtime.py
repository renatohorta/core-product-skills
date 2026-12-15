"""Verification against the running app (ADR-0029): the verify profile, `cp-environment --executable`, and `## Runtime` in cp-review."""
import json
from pathlib import Path

import pytest

from conftest import EXIT_OK, EXIT_USAGE
from test_context_persistence import run_skill
from test_rup_review import doc, proj, run  # noqa: F401  (proj is a fixture)

from _shared import cards, verifyprofile

PROFILE = {"app": "web", "start": "bash scripts/dev-local.sh up", "url": "http://localhost:3000",
           "driver": "playwright-cli", "checks": ["npm test"], "required": False}


def env_run(args, env, python_cmd, stdin=None):
    return run_skill("cp-environment", args, env, python_cmd, stdin=stdin)


def write_profile(ctx, **overrides):
    data = {**PROFILE, **overrides}
    path = verifyprofile.profile_path(ctx)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")


def runtime_doc(runtime, verdict="approved"):
    return doc(verdict, "none") + f"\n## Runtime\n\n{runtime}\n"


# ── the profile ────────────────────────────────────────────────────────────

def test_a_valid_profile_has_no_problems():
    assert verifyprofile.validate(PROFILE) == []


@pytest.mark.parametrize("change,expected", [
    ({"app": "desktop"}, "`app` must be one of"),
    ({"start": " "}, "`start` is required"),
    ({"driver": None}, "`driver` is required"),
    ({"url": "localhost:3000"}, "`url` must be an http(s) address"),
    ({"checks": "npm test"}, "`checks` must be a list"),
    ({"required": "yes"}, "`required` must be true or false"),
    ({"start": "API_KEY=sk-" + "a" * 24 + " npm start"}, "looks like a secret"),
])
def test_an_invalid_profile_says_what_is_wrong(change, expected):
    problems = verifyprofile.validate({**PROFILE, **change})
    assert any(expected in p for p in problems), problems


def test_a_cli_profile_needs_no_url():
    assert verifyprofile.validate({"app": "cli", "start": "./tool --help", "driver": "the CLI itself"}) == []


# ── cp-environment --executable / --record-profile ─────────────────────────

def test_executable_packet_explains_the_steps_and_the_record_command(ctx_env, python_cmd):
    r = env_run(["--executable"], ctx_env, python_cmd)
    assert r.returncode == EXIT_OK, r.stdout + r.stderr
    for phrase in ("Inventory before you add anything", "One command to start it", "Red triage",
                   "never loosen or delete", "--record-profile", '"required": false'):
        assert phrase.lower() in r.stdout.lower(), phrase


def test_record_profile_writes_defaults_and_logs(ctx_env, python_cmd):
    ctx = Path(ctx_env["RUP_CONTEXT_DIR"])
    r = env_run(["--record-profile", "-"], ctx_env, python_cmd,
                stdin=json.dumps({"app": "api", "start": "make run", "url": "http://localhost:8000", "driver": "curl"}))
    assert r.returncode == EXIT_OK, r.stdout + r.stderr
    saved = json.loads(verifyprofile.profile_path(ctx).read_text(encoding="utf-8"))
    assert saved["evidence_dir"] == ".context/verify/evidence" and saved["checks"] == [] and saved["required"] is False
    assert "verify profile recorded" in (ctx / "tracking" / "rup-log.md").read_text(encoding="utf-8")


def test_record_profile_rejects_bad_json_and_writes_nothing(ctx_env, python_cmd):
    ctx = Path(ctx_env["RUP_CONTEXT_DIR"])
    for text in ("not json", json.dumps({"app": "web"})):
        r = env_run(["--record-profile", "-"], ctx_env, python_cmd, stdin=text)
        assert r.returncode == EXIT_USAGE, r.stdout + r.stderr
    assert not verifyprofile.profile_path(ctx).exists()


def test_the_normal_environment_flow_still_works(ctx_env, python_cmd):
    r = env_run(["a briefing", "--phase", "Elaboration"], ctx_env, python_cmd)
    assert r.returncode == EXIT_OK and "Development Case" in r.stdout


# ── cp-review: the packet ──────────────────────────────────────────────────

def test_the_packet_without_a_profile_says_runtime_is_optional(proj, ctx_env, python_cmd):
    r = run(["TK-001"], ctx_env, python_cmd)
    assert "## 5c. Runtime verification" in r.stdout and "optional" in r.stdout
    assert "cp-environment --executable" in r.stdout


def test_the_packet_with_a_profile_shows_how_to_start_and_where_proof_goes(proj, ctx_env, python_cmd):
    ctx, _ = proj
    write_profile(ctx, required=True)
    out = run(["TK-001"], ctx_env, python_cmd).stdout
    assert "bash scripts/dev-local.sh up" in out and "http://localhost:3000" in out and "playwright-cli" in out
    assert "`npm test`" in out and ".context/verify/evidence" in out
    assert "REQUIRED for an approval" in out and "never does" in out


def test_the_packet_lists_changed_test_files(proj, ctx_env, python_cmd):
    out = run(["TK-001"], ctx_env, python_cmd).stdout
    assert "## 5b. Existing tests that changed" in out and "Red triage" in out


# ── cp-review: recording `## Runtime` ──────────────────────────────────────

def test_runtime_pass_with_real_evidence_is_stored_in_the_card(proj, ctx_env, python_cmd):
    ctx, root = proj
    (root / "proof.png").write_bytes(b"\x89PNG proof")
    r = run(["--record", "TK-001", "--doc", "-"], ctx_env, python_cmd,
            stdin=runtime_doc("pass\n\n- Evidence: proof.png"))
    assert r.returncode == EXIT_OK, r.stdout + r.stderr
    card = cards.get(ctx, "TK-001")
    assert card.status == "5-testing" and "Runtime: pass — proof.png" in card.body


@pytest.mark.parametrize("runtime,expected", [
    ("pass", "lists no `- Evidence"),
    ("pass\n\n- Evidence: missing.png", "evidence file not found: missing.png"),
    ("maybe", "must be `pass`, `fail` or `not-applicable"),
    ("not-applicable: no", "needs a reason"),
    ("fail", "verdict is `approved`"),
])
def test_runtime_problems_block_the_record_and_leave_the_card_alone(proj, ctx_env, python_cmd, runtime, expected):
    ctx, _ = proj
    r = run(["--record", "TK-001", "--doc", "-"], ctx_env, python_cmd, stdin=runtime_doc(runtime))
    assert r.returncode == EXIT_USAGE and expected in r.stdout, r.stdout
    assert cards.get(ctx, "TK-001").status == "4-review"


def test_an_empty_evidence_file_is_not_proof(proj, ctx_env, python_cmd):
    _, root = proj
    (root / "empty.png").write_bytes(b"")
    r = run(["--record", "TK-001", "--doc", "-"], ctx_env, python_cmd, stdin=runtime_doc("pass\n\n- Evidence: empty.png"))
    assert r.returncode == EXIT_USAGE and "evidence file is empty" in r.stdout


def test_runtime_fail_with_changes_requested_sends_the_card_back(proj, ctx_env, python_cmd):
    ctx, _ = proj
    d = (doc("changes requested", "- the booking button does nothing", spec="gap", quality="changes")
         + "\n## Runtime\n\nfail\n")
    r = run(["--record", "TK-001", "--doc", "-"], ctx_env, python_cmd, stdin=d)
    assert r.returncode == EXIT_OK, r.stdout + r.stderr
    card = cards.get(ctx, "TK-001")
    assert card.status == "3-doing" and "Runtime: fail" in card.body


def test_not_applicable_with_a_reason_is_accepted(proj, ctx_env, python_cmd):
    ctx, _ = proj
    r = run(["--record", "TK-001", "--doc", "-"], ctx_env, python_cmd,
            stdin=runtime_doc("not-applicable: internal refactor, no user-visible behaviour"))
    assert r.returncode == EXIT_OK, r.stdout + r.stderr
    assert "Runtime: not-applicable — internal refactor" in cards.get(ctx, "TK-001").body


def test_a_required_profile_blocks_an_approval_without_runtime(proj, ctx_env, python_cmd):
    ctx, _ = proj
    write_profile(ctx, required=True)
    r = run(["--record", "TK-001", "--doc", "-"], ctx_env, python_cmd, stdin=doc("approved", "none"))
    assert r.returncode == EXIT_USAGE and "requires `## Runtime`" in r.stdout
    assert cards.get(ctx, "TK-001").status == "4-review"


def test_a_required_profile_does_not_block_changes_requested(proj, ctx_env, python_cmd):
    ctx, _ = proj
    write_profile(ctx, required=True)
    r = run(["--record", "TK-001", "--doc", "-"], ctx_env, python_cmd,
            stdin=doc("changes requested", "- missing a test", spec="gap", quality="changes"))
    assert r.returncode == EXIT_OK, r.stdout + r.stderr


def test_an_optional_profile_lets_an_approval_through_without_runtime(proj, ctx_env, python_cmd):
    ctx, _ = proj
    write_profile(ctx, required=False)
    r = run(["--record", "TK-001", "--doc", "-"], ctx_env, python_cmd, stdin=doc("approved", "none"))
    assert r.returncode == EXIT_OK, r.stdout + r.stderr


def test_an_invalid_profile_is_ignored_not_trusted(proj, ctx_env, python_cmd):
    ctx, _ = proj
    verifyprofile.profile_path(ctx).parent.mkdir(parents=True, exist_ok=True)
    verifyprofile.profile_path(ctx).write_text('{"required": true}', encoding="utf-8")
    assert verifyprofile.load(ctx) is None and verifyprofile.is_required(ctx) is False
