"""
verifyprofile.py — how this project's running app is verified (ADR-0029).

`.context/verify/profile.json` records the facts a reviewer needs to exercise the real
app instead of only reading tests: how to start it, where it answers, which driver
exercises it, the project's own regression commands and where the proof goes. The agent
investigates the project and writes the profile (`cp-environment --record-profile`);
`cp-review` reads it. The skills never start or stop a server and never run these
commands: they print them and check the proof the agent saved.

Pure standard library.
"""

import json
import re
from pathlib import Path

PROFILE_RELATIVE = Path("verify") / "profile.json"
APP_KINDS = ("web", "api", "cli", "other")
DEFAULT_EVIDENCE_DIR = ".context/verify/evidence"
_SECRET = re.compile(r"(sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{30,}|AKIA[0-9A-Z]{16}|xox[bp]-[A-Za-z0-9-]{20,})")


def profile_path(context_dir) -> Path:
    return Path(context_dir) / PROFILE_RELATIVE


def validate(data) -> list:
    """Problems with a profile object; [] means valid."""
    if not isinstance(data, dict):
        return ["the profile must be a JSON object"]
    out = []
    kind = data.get("app")
    if kind not in APP_KINDS:
        out.append(f"`app` must be one of {', '.join(APP_KINDS)}, got {kind!r}")
    for key in ("start", "driver"):
        if not isinstance(data.get(key), str) or not data[key].strip():
            out.append(f"`{key}` is required: " + (
                "the command that starts the app" if key == "start"
                else "how the app is exercised (e.g. playwright-cli, curl, the CLI itself)"))
    if kind in ("web", "api"):
        url = data.get("url")
        if not isinstance(url, str) or not re.match(r"^https?://\S+$", url):
            out.append("`url` must be an http(s) address where the running app answers")
    for key in ("stop", "evidence_dir"):
        if key in data and (not isinstance(data[key], str) or not data[key].strip()):
            out.append(f"`{key}` must be a non-empty string when present")
    checks = data.get("checks", [])
    if not isinstance(checks, list) or not all(isinstance(c, str) and c.strip() for c in checks):
        out.append("`checks` must be a list of the project's own regression commands (strings)")
    if "required" in data and not isinstance(data["required"], bool):
        out.append("`required` must be true or false")
    if _SECRET.search(json.dumps(data)):
        out.append("the profile contains something that looks like a secret: use an environment variable name instead")
    return out


def load(context_dir):
    """The profile dict, or None when absent or unreadable/invalid."""
    try:
        data = json.loads(profile_path(context_dir).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return data if not validate(data) else None


def is_required(context_dir) -> bool:
    profile = load(context_dir)
    return bool(profile and profile.get("required") is True)


def write(context_dir, text) -> Path:
    """Validate the agent's JSON and write the profile. Raises ValueError listing every problem."""
    try:
        data = json.loads(text)
    except ValueError as e:
        raise ValueError(f"the profile is not valid JSON: {e}")
    problems = validate(data)
    if problems:
        raise ValueError("\n".join(f"- {p}" for p in problems))
    data.setdefault("evidence_dir", DEFAULT_EVIDENCE_DIR)
    data.setdefault("checks", [])
    data.setdefault("required", False)
    path = profile_path(context_dir)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def evidence_problems(lines, project_root) -> list:
    """Problems with the `Evidence:` paths of a runtime verification; [] means every file exists and has content."""
    out = []
    root = Path(project_root)
    if not lines:
        return ["`## Runtime` says pass but lists no `- Evidence: <file>`"]
    for rel in lines:
        path = Path(rel)
        path = path if path.is_absolute() else root / path
        if not path.is_file():
            out.append(f"evidence file not found: {rel}")
        elif path.stat().st_size == 0:
            out.append(f"evidence file is empty: {rel}")
    return out


PACKET = """\
# Executable environment — make the app startable and verifiable

You are the LLM. Investigate this project and leave it able to be started and exercised by an agent,
then record the facts so `cp-review` can verify a delivery against the RUNNING app. This skill writes
nothing outside `.context/`; the files below are yours to create in the project, with the user's consent.

## Step 0 — Inventory before you add anything
Look for each capability, whatever its name. Reuse what works, extend what is partial, create only what is missing:
- a way to start the app (script, Makefile or Procfile target, docker compose, package script)
- a driver for its interface (browser automation for a web app, an HTTP client for an API, the CLI itself)
- tests that exercise the whole system, and the project's regression commands (type check, lint, unit)
- a place where proof is kept

## Step 1 — Investigate, do not guess
Which services does the app need (ports, databases, queues)? Is the main flow behind a login, and is there a way to
get a session without repeating the login in every test? Which command is the project's own regression check?

## Step 2 — One command to start it
If nothing starts the whole stack, write a launcher (for example `scripts/dev-local.sh` with `up`, `down`, `status`,
`logs`, `restart`) that runs every service and prints where the app answers. Keep it small and idempotent.
Never put a secret in it: read it from the environment.

## Step 3 — System tests, when the project has none
- Real flow over shortcuts: one test proves login itself; the others reuse a session helper.
- Assertions in layers: what the user sees, what the server holds, and the business outcome.
- Stable selectors (role, label, text); fresh data per run; proof (video, trace, screenshot) kept out of git.
- External services run in their test mode, and the test refuses to run when it detects a live key.
- A red test is information. Classify it first: a real bug (fix the code), a stale test (the contract changed on
  purpose: update the test and say what changed) or flaky/environment (fix the robustness). Never loosen or delete
  an assertion just to go green. `cp-build --finish` checks the `## Red triage` section of a delivery.

## Step 4 — Record the profile
Write ONE JSON object and record it:

    {"app": "web|api|cli|other",
     "start": "<command that starts the app>",
     "stop": "<optional command>",
     "url": "<http(s) address, for web and api>",
     "driver": "<how it is exercised>",
     "checks": ["<regression command>", "..."],
     "evidence_dir": ".context/verify/evidence",
     "required": false}

`required: true` makes `cp-review` refuse an approval without a `## Runtime` section that has proof. Start with
`false` and turn it on when the team is ready.

    {record}
"""
