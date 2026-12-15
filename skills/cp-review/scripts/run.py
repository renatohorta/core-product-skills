#!/usr/bin/env python3
"""
cp-review — review a delivered task (or bug) and record the verdict.

Usage:
  python run.py ID [--project-root DIR] [--context-dir D]
  python run.py --record ID --doc FILE|- [--project-root DIR] [--context-dir D]
"""

import argparse
import io
import re
import sys
from contextlib import redirect_stdout
from datetime import datetime
from pathlib import Path

# _shared/ sits in the skills root: next to this skill (repo, Claude Code) or one
# level up when the agent nests skills in a category (Hermes: skills/<category>/).
_SKILL_DIR = Path(__file__).resolve().parent.parent
for _root in (_SKILL_DIR.parent, _SKILL_DIR.parent.parent):
    if (_root / "_shared" / "discipline.py").is_file():
        if str(_root) not in sys.path:
            sys.path.insert(0, str(_root))
        break

from _shared import cards, context, testcheck, uicheck, uikit, verifyprofile  # noqa: E402
from _shared.discipline import cmdline, fail, missing_artifacts, read_document  # noqa: E402
from _shared.rup import EXIT_OK, setup_console  # noqa: E402

REVIEW_COLUMN = "4-review"
VERDICTS = ("approved", "changes requested")
SPEC_VERDICTS = ("pass", "gap")
QUALITY_VERDICTS = ("approved", "changes")
RUNTIME_VERDICTS = ("pass", "fail", "not-applicable")
REQUIRED = ["Verdict", "Findings", "Spec", "Quality"]


def in_review(context_dir, card_id):
    card = cards.get(context_dir, card_id)
    if card.status != REVIEW_COLUMN:
        fail(f"{card_id} is in {card.status}; review needs {REVIEW_COLUMN}")
    return card


def bullets(text: str) -> list:
    """Bullet items of a section, backticks and whitespace stripped."""
    items = []
    for line in text.splitlines():
        m = re.match(r"^\s*[-*]\s+(.*\S)", line)
        if m:
            items.append(m[1].strip().strip("`").strip())
    return items


def delivery_of(card):
    """The card's stored delivery (nested one heading level down), parsed."""
    return testcheck.parse_delivery(
        testcheck.extract_delivery(cards.section_text(card, "Delivery")))


def parent_chain(context_dir, card) -> list:
    chain, seen = [], {card.id}
    all_cards = cards.load_all(context_dir)
    cur = all_cards.get(card.meta.get("parent"))
    while cur is not None and cur.id not in seen:
        chain.append(cur)
        seen.add(cur.id)
        cur = all_cards.get(cur.meta.get("parent"))
    return chain


def runtime_packet(context_dir, card, project_root) -> None:
    """How to exercise the running app for this card; the skill never starts it."""
    profile = verifyprofile.load(context_dir)
    if profile is None:
        print("No verify profile (`.context/verify/profile.json`): `## Runtime` is optional. To verify against the "
              "running app, run `cp-environment --executable` once.")
        return
    required = profile.get("required") is True
    print(f"Start: `{profile['start']}`" + (f" · stop: `{profile['stop']}`" if profile.get("stop") else ""))
    if profile.get("url"):
        print(f"Answers at: {profile['url']}")
    print(f"Driver: {profile['driver']}")
    if profile.get("checks"):
        print("Project regression commands: " + "; ".join(f"`{c}`" for c in profile["checks"]))
    print(f"Proof goes to: {profile.get('evidence_dir', verifyprofile.DEFAULT_EVIDENCE_DIR)}")
    print(f"`## Runtime` is {'REQUIRED for an approval' if required else 'optional'}. Start the app yourself "
          "(this skill never does), exercise each criterion of the card through the real interface, save the proof "
          "(screenshot, video, trace or response log) and write:\n")
    print("    ## Runtime\n\n    pass            <- or: fail, or: not-applicable: <why>\n\n"
          "    - Evidence: path/to/proof.png\n")
    print("`fail` forces `changes requested`. `not-applicable` needs a reason (for example a change with no "
          "user-visible behaviour). What you could not exercise is a `- Cannot verify:` finding, never a pass.")


def packet(context_dir, card_id, project_root) -> None:
    card = in_review(context_dir, card_id)
    chain = parent_chain(context_dir, card)
    story = chain[0] if chain and chain[0].type == "story" else None
    delivery = delivery_of(card)
    me = Path(__file__).resolve()
    backlog = Path(__file__).resolve().parents[2] / "cp-backlog" / "scripts" / "run.py"

    print(f"# Review {card.id} — {card.title}\n")
    print("## 1. Criteria covered\n")
    wanted = [card.id] if card.type == "bug" else cards.covers(card)
    print(f"Required: {', '.join(wanted) or '(none)'}")
    print("Delivery tests:")
    for path, name, ids in delivery.tests:
        print(f"- {path}::{name} — covers {', '.join(ids)}")
    if not delivery.tests:
        print("- (none listed)")
    got = {i for _, _, ids in delivery.tests for i in ids}
    recheck = uicheck.ui_verified(context_dir, card)
    if recheck:
        print(f"Re-checked by cp-ui: {recheck['rule']} pass at {recheck['at']}")
        key = str(card.meta.get("ui_key", ""))
        for d in uicheck.dismissals_for(context_dir, *key.partition("::")[::2]):
            print(f"Dismissal of this rule/file: by {d.get('by')} at {d.get('at')} — "
                  f"{d.get('reason')}")
    else:
        print("Not covered by any delivery test: "
              + (", ".join(c for c in wanted if c not in got) or "none"))

    if uikit.touches_ui(card):
        def _audit_order(p):  # YYYY-MM-DD[-N].md: by date, then the numeric suffix
            m = re.match(r"^(\d{4}-\d{2}-\d{2})(?:-(\d+))?$", p.stem)
            return (m.group(1), int(m.group(2) or 1)) if m else (p.stem, 0)
        audits = sorted((Path(context_dir) / "ui" / "audits").glob("*.md"), key=_audit_order)
        head = "none yet"
        if audits:
            try:
                head = (audits[-1].read_text(encoding="utf-8").splitlines() or [""])[0] or head
            except (OSError, UnicodeDecodeError):
                pass
        print("\n## UI audit\n")
        print("This card touches the UI: run `cp-ui --audit` and weigh its findings.")
        print(f"Latest audit: {head}")

    print("\n## 2. Files\n")
    changed = bullets(delivery.section("Files changed"))
    targets = bullets(cards.section_text(card, "Target files"))
    outside = [f for f in changed if f not in targets]
    unchanged = [f for f in targets if f not in changed]
    print("Outside target files: " + (", ".join(outside) or "none"))
    print("Target files not changed: " + (", ".join(unchanged) or "none"))

    print("\n## 2b. Task brief (Interfaces / Constraints / Review focus)\n")
    brief = {name: cards.section_text(card, name).strip()
             for name in ("Interfaces", "Constraints", "Review focus")}
    for name, body in brief.items():
        if body:
            print(f"### {name}\n\n{body}\n")
    if not any(brief.values()):
        print("(none in the card: the brief is Description + Target files + Covers)")

    print("\n## 3. Test checks\n")
    problems = testcheck.check_delivery(delivery, card, story, Path(project_root),
                                        ui_verified=recheck is not None)
    if problems:
        print("Test checks: PROBLEMS")
        for problem in problems:
            print(f"- {problem}")
    else:
        print("Test checks: OK")

    print("\n## 4. Mutation of the changed lines\n")
    mutation = delivery.section("Mutation").strip()
    print(mutation if mutation else
          "Not run: the delivery has no `## Mutation`. Ask for it (cp-test --mutate --lines "
          "FILE:A-B) or check that every survivor is explained.")

    decisions = cards.section_text(card, "Decisions").strip()
    if decisions:
        print("\n## 4b. Findings already decided (do not raise them again unless the reason no longer holds)\n")
        print(decisions)
    print("\n## 5. Adversarial review (recommended for non-trivial cards)\n")
    print("Read the code the change touches, not only the diff. Each finding: what the code does, what goes wrong, "
          "how to fix it, what happens if it is skipped.\n")
    print("Have an agent WITHOUT the builder's context review the diff against the story: "
          "concurrency, retries/idempotency, transactions and migrations, queries without "
          "an index, wrong counts, stale data, error paths. A green suite does not answer "
          "these. Each real finding is a `changes requested` item that starts with a test "
          "that reproduces it.")

    print("\n## 5b. Existing tests that changed\n")
    touched = [f for f in changed if testcheck.looks_like_test_file(f)]
    print("Test files in `Files changed`: " + (", ".join(touched) or "none"))
    print("A test that was edited or deleted needs a line in the delivery's `## Red triage` "
          "(`bug`, `stale` or `flaky`, with the reason). Loosening or removing an assertion only to go green is "
          "`changes requested`, unless the card's contract changed and the diff shows it.")

    print("\n## 5c. Runtime verification (the running app)\n")
    runtime_packet(context_dir, card, project_root)

    print("\n## 6. Traceability\n")
    print(f"Source: {card.meta.get('source') or '(none)'}")
    print("Parent chain: " + (" -> ".join(f"{c.id} ({c.title})" for c in chain) or "(none)"))
    epic = next((c for c in chain if c.type == "epic"), None)
    print(f"Iteration: {(epic.meta.get('iteration') if epic else '') or '(none)'}")

    print("\n## 7. Integration toward 7-done\n")
    print(f"1. Merge the card's branch `{card.meta.get('branch') or '(not recorded)'}` "
          "into the main line (git, by you).")
    print("2. Run the project's full test suite on the merged result.")
    for step, col in enumerate(("5-testing", "6-staging", "7-done"), 3):
        move = cmdline([sys.executable, backlog, "--move", card.id, col, "--reason", "<why>"])
        print(f"{step}. As each stage is reached: `{move}`")

    print("\n## 8. Record the verdict\n")
    print("Write `## Verdict` (first line `approved` or `changes requested`), `## Spec` "
          "(first line `pass` or `gap`: does it do what the card asks, criterion by "
          "criterion?), `## Quality` (first line `approved` or `changes`: is this code the "
          "project wants to own?) and `## Findings` (references/review.md). Something you "
          "could not check without more context is a finding starting with "
          "`- Cannot verify:` — it is an open question, never a pass. Then:\n")
    print("    " + cmdline([sys.executable, me, "--record", card.id, "--doc", "FILE|-"]))


def _first_line(section: str) -> str:
    return next((l.strip().strip("`*").lower() for l in (section or "").splitlines() if l.strip()), "")


def runtime_check(context_dir, parsed, verdict, project_root) -> str:
    """Validate the optional `## Runtime` section; returns the line stored in the card ('' when absent)."""
    body = parsed.section("Runtime").strip() if "Runtime" in parsed.sections else ""
    required = verifyprofile.is_required(context_dir)
    if not body:
        if required and verdict == "approved":
            fail("this project requires `## Runtime` for an approval (`.context/verify/profile.json`): exercise the "
                 "running app and record `pass` with `- Evidence: <file>`, or `not-applicable: <why>`")
        return ""
    first = _first_line(body)
    kind = first.split(":", 1)[0].strip()
    if kind not in RUNTIME_VERDICTS:
        fail(f"the first line of `## Runtime` must be `pass`, `fail` or `not-applicable: <why>`, got {first!r}")
    if kind == "not-applicable":
        reason = first.partition(":")[2].strip()
        if len(reason.split()) < 2:
            fail("`not-applicable` needs a reason of at least two words, for example "
                 "`not-applicable: internal refactor, no user-visible behaviour`")
        return f"not-applicable — {reason}"
    if kind == "fail":
        if verdict == "approved":
            fail("`## Runtime` is `fail` but the verdict is `approved`: the running app did not do what the card asks")
        return "fail"
    evidence = [m[1] for m in (re.match(r"^\s*[-*]\s+Evidence:\s*(.+?)\s*$", l, re.I)
                               for l in body.splitlines()) if m]
    evidence = [e.strip("`") for e in evidence]
    problems = verifyprofile.evidence_problems(evidence, project_root)
    if problems:
        fail("`## Runtime` pass is not backed by proof:\n" + "\n".join(f"- {p}" for p in problems))
    return "pass — " + ", ".join(evidence)


def record(context_dir, card_id, source, project_root=None) -> None:
    context.ensure_writable(context_dir)
    project_root = project_root or Path(context_dir).resolve().parent
    card = in_review(context_dir, card_id)
    text = read_document(source)
    parsed = testcheck.parse_delivery(text)
    missing = missing_artifacts("\n".join(f"## {h}" for h in parsed.sections), REQUIRED)
    if missing:
        fail("the review document needs " + ", ".join(f"`## {m}`" for m in missing))
    first = next((l.strip() for l in parsed.section("Verdict").splitlines() if l.strip()), "")
    verdict = first.lower()
    if verdict not in VERDICTS:
        fail(f"the first line of `## Verdict` must be `approved` or `changes requested`, got {first!r}")
    spec = _first_line(parsed.section("Spec"))
    if spec not in SPEC_VERDICTS:
        fail(f"the first line of `## Spec` must be `pass` or `gap`, got {spec!r} "
             "(does the delivery do what the card asks, criterion by criterion?)")
    quality = _first_line(parsed.section("Quality"))
    if quality not in QUALITY_VERDICTS:
        fail(f"the first line of `## Quality` must be `approved` or `changes`, got {quality!r} "
             "(is the code something the project wants to own?)")
    findings = parsed.section("Findings").strip()
    if not findings:
        fail("`## Findings` is empty (write `none` if there is nothing to report)")
    if verdict == "approved" and (spec != "pass" or quality != "approved"):
        fail(f"`## Verdict` says approved but `## Spec` is {spec!r} and `## Quality` is "
             f"{quality!r}: an approval needs spec pass AND quality approved (ADR-0019)")

    runtime_line = runtime_check(context_dir, parsed, verdict, project_root)

    stamp = datetime.now().isoformat(timespec="seconds")
    previous = cards.section_text(card, "Review")
    entry = f"### {stamp} — {verdict}\n\n{findings}"
    if runtime_line:
        entry += f"\n\nRuntime: {runtime_line}"
    card = cards.set_section(card, "Review", f"{previous}\n\n{entry}" if previous else entry)
    if verdict == "approved":
        card = cards.move(context_dir, card_id, "5-testing", "review approved")
    else:
        line = next((l.strip() for l in findings.splitlines() if l.strip()), "")
        line = re.sub(r"^[-*]\s+", "", line)
        card = cards.move(context_dir, card_id, "3-doing", f"changes requested: {line}")
    print(f"{card.id} review recorded ({verdict}) -> {card.status}")


def reject(context_dir, card_id, finding, reason) -> None:
    """Record a finding the builder rejected, so the next (fresh) reviewer does not raise it again."""
    context.ensure_writable(context_dir)
    finding, reason = (finding or "").strip(), (reason or "").strip()
    if not finding or not reason or "\n" in finding + reason:
        fail("--reject needs a one-line --finding and a one-line --reason")
    card = cards.get(context_dir, card_id)
    old = cards.section_text(card, "Decisions").strip()
    line = f"- Rejected: {finding} — {reason} ({datetime.now().date().isoformat()})"
    cards.set_section(card, "Decisions", (old + "\n" if old else "") + line)
    context.append_event(context_dir, skill="cp-review", what=f"finding rejected on {card_id}")
    print(f"{card_id}: decision recorded")


def package(context_dir, card_id, project_root) -> None:
    """Write `.context/reviews/<ID>.md`: what the reviewer reads instead of the session."""
    context.ensure_writable(context_dir)
    buf = io.StringIO()
    with redirect_stdout(buf):
        packet(context_dir, card_id, project_root)
    header = (f"> Review package for {card_id} — generated by cp-review. Hand THIS file to "
              "the reviewer: it carries the card, the delivery, the checks and the evidence.\n"
              "> The reviewer reads the files it names. Regenerate it after a re-delivery.\n\n")
    path = Path(context_dir) / "reviews" / f"{card_id}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(header + buf.getvalue(), encoding="utf-8")
    context.append_event(context_dir, skill="cp-review", what=f"review package {card_id}")
    print(f"🗂️  {path}")
    print("Give this file to the reviewer; `Cannot verify:` items are open questions, not passes.")


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="RUP review — checklist packet and verdict record")
    p.add_argument("id", nargs="?", metavar="ID", help="card in 4-review: print the checklist packet")
    p.add_argument("--record", metavar="ID", help="record the verdict and move the card")
    p.add_argument("--doc", metavar="FILE|-", help="review document (with --record)")
    p.add_argument("--reject", metavar="ID", help="record a finding the builder rejected (with --finding, --reason)")
    p.add_argument("--finding", help="the rejected finding, one line (with --reject)")
    p.add_argument("--reason", help="why it was rejected, one line (with --reject)")
    p.add_argument("--package", metavar="ID",
                   help="write .context/reviews/ID.md — the file the reviewer reads")
    p.add_argument("--project-root", help="project root holding the tests (default: parent of .context/)")
    p.add_argument("--context-dir", help="target .context/ (default: auto-detect)")
    args = p.parse_args(argv)
    context_dir = context.resolve_context_dir(args.context_dir)

    if args.reject:
        reject(context_dir, args.reject, args.finding, args.reason)
        return EXIT_OK
    if args.package:
        package(context_dir, args.package,
                args.project_root or Path(context_dir).resolve().parent)
        return EXIT_OK
    if args.record:
        if not args.doc:
            fail("--record needs --doc FILE|-")
        record(context_dir, args.record, args.doc, args.project_root)
        return EXIT_OK
    if args.id:
        packet(context_dir, args.id, args.project_root or Path(context_dir).resolve().parent)
        return EXIT_OK
    p.print_help()
    return EXIT_OK


if __name__ == "__main__":
    setup_console()  # UTF-8 on stdout/stderr (Windows console is cp1252)
    sys.exit(main())
