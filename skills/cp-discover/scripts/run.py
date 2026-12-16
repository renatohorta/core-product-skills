#!/usr/bin/env python3
"""
cp-discover — discovery conversation before anything new is built (host-LLM, ADR-0012).

The agent running this skill is the LLM: this script prints the work packet and
records the agent's document into .context/ (mandatory, ADR-0011). The agent
first TALKS with the user (one question per message), plays the answers back,
and writes the document only after the user confirms.

Usage:
  python run.py "idea or demand"                       # 1. print the work packet (Inception)
  python run.py --record doc.md "idea or demand"       # 2. validate + write .context/
  python run.py --triage "request as received"         # triage packet for an incoming request (ADR-0030)
  python run.py --record-triage FILE|-                 # validate + write .context/inbox/requests/REQ-NNN.md
  python run.py --triage-queue                         # open requests, highest priority first
"""

import argparse
import sys
from pathlib import Path

# _shared/ sits in the skills root: next to this skill (repo, Claude Code) or one
# level up when the agent nests skills in a category (Hermes: skills/<category>/).
_SKILL_DIR = Path(__file__).resolve().parent.parent
for _root in (_SKILL_DIR.parent, _SKILL_DIR.parent.parent):
    if (_root / "_shared" / "discipline.py").is_file():
        if str(_root) not in sys.path:
            sys.path.insert(0, str(_root))
        break

from _shared import context, discipline, triage  # noqa: E402
from _shared.discipline import cmdline, fail, read_document  # noqa: E402
from _shared.rup import setup_console  # noqa: E402

SPEC = {
    "key": None,
    "title": "Discovery",
    "default_phase": "Inception",
    "instructions": [
        "Talk with the user BEFORE writing anything: ask one question per message, "
        "build each question on the last answer, and say why you ask when it is not obvious.",
        "Play back each part of the discovery in your own words and ask what is wrong or "
        "missing. Write and record the document only after the user confirms the playback.",
    ],
    "agents": [
        {"slug": "discovery-facilitator",
         "role": "Discovery Facilitator",
         "goal": "Turn a raw idea into a confirmed shared understanding of the problem, "
                 "the people, the goals and the limits, before any requirement is written.",
         "backstory": "Facilitator who listens first: you ask short, focused questions, "
                      "challenge vague answers kindly, and never fill a gap with your own guess.",
         "mission": "Run the discovery conversation with the user and record what they "
                    "confirmed: problem, users, goals, non-goals, anti-goals, constraints "
                    "and what is still unknown.",
         "artifacts": ["Problem", "Users", "Goals", "Non-goals", "Anti-goals",
                       "Constraints", "Open questions"]},
    ],
}


def triage_main(argv) -> int:
    """Scope an incoming request: packet, record, queue (ADR-0030)."""
    p = argparse.ArgumentParser(description="cp-discover — request triage")
    p.add_argument("--triage", nargs="?", const="", metavar="REQUEST", help="print the triage packet for a request")
    p.add_argument("--record-triage", metavar="FILE|-", help="validate the triage document and write the REQ card")
    p.add_argument("--triage-queue", action="store_true", help="open requests, highest priority first (read-only)")
    p.add_argument("--input", metavar="FILE", help="read the request from a file (with --triage)")
    p.add_argument("--context-dir", help="target .context/ (default: auto-detect)")
    args = p.parse_args(argv)
    context_dir = context.resolve_context_dir(args.context_dir)
    if args.record_triage:
        context.ensure_writable(context_dir)
        record, problems = triage.parse(read_document(args.record_triage))
        if problems:
            fail("the triage document is invalid, nothing was written:\n" + "\n".join(f"- {x}" for x in problems))
        path = triage.record(context_dir, record)
        context.append_event(context_dir, skill="cp-discover", what=f"request triaged: {path.stem} ({record['path']})")
        print(f"{path.stem} recorded: {record['class']}, priority {record['priority']}, path {record['path']}\n{path}")
        print("Next: " + triage.NEXT_STEP[record["path"]])
        return 0
    if args.triage_queue:
        rows = triage.queue(context_dir)
        if not rows:
            print("No open requests.")
        for req_id, klass, path, priority, first in rows:
            print(f"{req_id}  priority {priority:>4}  {klass:<11} {path:<11} {first}")
        return 0
    request = Path(args.input).read_text(encoding="utf-8") if args.input else (args.triage or "")
    print(triage.packet(request, cmdline([sys.executable, Path(__file__).resolve(), "--record-triage", "FILE|-"])))
    return 0


if __name__ == "__main__":
    setup_console()  # UTF-8 on stdout/stderr (Windows console is cp1252)
    if any(a in ("--triage", "--record-triage", "--triage-queue") or a.startswith(("--triage=", "--record-triage=")) for a in sys.argv[1:]):
        sys.exit(triage_main(sys.argv[1:]))
    discipline.main(SPEC, script=__file__)
