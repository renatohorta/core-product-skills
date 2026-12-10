#!/usr/bin/env python3
"""
cp-writing — check a text for signals that hide the point, the owner or the ask.

Usage:
  python run.py --check FILE|-  [--strict] [--json]
  python run.py                  (prints this help)

Read-only: it never writes to `.context/` and never rewrites the text. Exit 0 = no signals, 1 = signals found.
"""

import argparse
import json
import sys
from pathlib import Path

_SKILL_DIR = Path(__file__).resolve().parent.parent
for _root in (_SKILL_DIR.parent, _SKILL_DIR.parent.parent):
    if (_root / "_shared" / "discipline.py").is_file():
        if str(_root) not in sys.path:
            sys.path.insert(0, str(_root))
        break

from _shared import writing  # noqa: E402
from _shared.discipline import fail  # noqa: E402
from _shared.rup import EXIT_OK, setup_console  # noqa: E402


def main(argv=None) -> int:
    setup_console()
    p = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    p.add_argument("--check", metavar="FILE|-", help="text file to check, or - for stdin")
    p.add_argument("--strict", action="store_true", help="also look inside quotes and `code`")
    p.add_argument("--json", action="store_true", help="signals as JSON")
    args = p.parse_args(argv)
    if not args.check:
        print(__doc__)
        return EXIT_OK
    if args.check == "-":
        text = sys.stdin.read()
    else:
        try:
            text = Path(args.check).read_text(encoding="utf-8")
        except OSError as e:
            fail(f"cannot read {args.check}: {e}")
    signals = writing.check(text, strict=args.strict)
    if args.json:
        print(json.dumps(signals, ensure_ascii=False, indent=2))
    else:
        print(writing.format_signals(signals, "" if args.check == "-" else args.check))
    return 1 if signals else EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
