#!/usr/bin/env python3
"""
cp-product-marketing — plan a launch or an engagement campaign, and turn its in-product work into cards (ADR-0031).

The agent running this skill is the LLM: the script prints the work packet and records the agent's document into
.context/. Two modes: `launch` (a product, or a feature of an existing product) and `campaign` (engagement and
activation, outside the product and inside it). Nothing is sent, published or configured outside the machine.

Usage:
  python run.py "briefing" --mode launch|campaign [--phase Transition]   # 1. print the work packet
  python run.py --record doc.md [--phase Transition] ["briefing"]        # 2. validate + write .context/
  python run.py --cards --mode launch|campaign --epic-title "Launch X"   # 3. the in-product work becomes cards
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

from _shared import context as ctx, discipline, marketing  # noqa: E402
from _shared.discipline import fail, missing_artifacts, read_briefing, read_document, render_packet  # noqa: E402
from _shared.rup import EXIT_OK, PHASES, setup_console  # noqa: E402


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="cp-product-marketing — launch or campaign plan, and the cards of its in-product work")
    p.add_argument("briefing", nargs="?", help="what is being launched, or the campaign (or use --input)")
    p.add_argument("--input", dest="input_file", help="file with the briefing")
    p.add_argument("--mode", choices=marketing.MODES, help="launch: a product or a feature · campaign: engagement and activation")
    p.add_argument("--phase", choices=PHASES, default="Transition", help="RUP phase (default Transition)")
    p.add_argument("--context-dir", help="the .context/ directory (default: auto-detect)")
    p.add_argument("--record", metavar="FILE|-", help="validate the document and write it to .context/")
    p.add_argument("--cards", action="store_true", help="create an epic and a story per `## In-Product Work` item from the recorded plan")
    p.add_argument("--epic-title", help="title of the epic (with --cards)")
    a = p.parse_args(argv)
    context_dir = ctx.resolve_context_dir(a.context_dir)

    if a.record:
        text = read_document(a.record)
        mode = a.mode or marketing.infer_mode(text)
        if mode is None:
            fail("cannot tell the mode from the document: it needs `## Positioning` (launch) or `## Engagement Goal` "
                 "(campaign), or pass --mode")
        spec = marketing.spec(mode)
        missing = missing_artifacts(text, discipline.required_artifacts(spec))
        problems = ([f"missing `## {m}`" for m in missing] if missing else []) + (marketing.validate(text, mode) if not missing else [])
        if problems:
            fail("the document is invalid, nothing was written:\n" + "\n".join(f"- {x}" for x in problems))
        ctx.ensure_writable(context_dir, a.phase)
        briefing = read_briefing(a, required=False) or "(briefing not provided at record time)"
        path = ctx.write_artifact(context_dir, text, skill=marketing.SKILL, title=spec["title"], phase=a.phase,
                                  briefing=briefing, suffix=marketing.SUFFIX[mode])
        print(f"🗂  Artifact written to {path}")
        items, _ = marketing.parse_items(marketing.sections(text)["In-Product Work"])
        if items:
            print(f"Next: {len(items)} in-product item(s) can become cards: `python {Path(__file__).name} --cards --mode {mode} "
                  f"--phase {a.phase} --epic-title \"<title>\"` (nothing is created until you run it).")
        return EXIT_OK

    if a.cards:
        if not a.mode or not a.epic_title:
            fail("--cards needs --mode launch|campaign and --epic-title")
        ctx.require_consent(context_dir)
        path = marketing.artifact_file(context_dir, a.phase, a.mode)
        if not path.is_file():
            fail(f"no recorded {a.mode} plan at {path}: record it first (--record)")
        try:
            created = marketing.create_cards(context_dir, discipline.artifact_body(path.read_text(encoding="utf-8")),
                                             a.epic_title, f"{marketing.SKILL}#{path.name}")
        except ValueError as e:
            fail(str(e))
        for c in created:
            print(f"{c.id}  {c.type:<5} {c.title}")
        print("In 1-backlog. Plan them with `cp-backlog --plan`, then build and review them like any card.")
        return EXIT_OK

    if not a.mode:
        fail("--mode launch|campaign is required to print the packet")
    briefing = read_briefing(a)
    packet = render_packet(marketing.spec(a.mode), skill=marketing.SKILL, script=str(Path(__file__).resolve()),
                           briefing=briefing, phase=a.phase, context_dir=context_dir,
                           briefing_file=str(Path(a.input_file).resolve()) if a.input_file else None)
    print(packet.replace(f"{marketing.SKILL}.md", f"{marketing.SKILL}{marketing.SUFFIX[a.mode]}.md", 1))
    return EXIT_OK


if __name__ == "__main__":
    setup_console()  # UTF-8 on stdout/stderr (Windows console is cp1252)
    sys.exit(main())
