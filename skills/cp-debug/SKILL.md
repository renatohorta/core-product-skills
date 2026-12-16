---
name: cp-debug
description: "Use when something is broken — a bug, a regression or unexpected behavior: open a BUG card, reproduce it, pin it with a failing regression test, record the root cause, then fix it through cp-build."
---

# cp-debug — bugs: root cause before fix

Opens a `BUG-NNN` card in `.context/kanban/` and enforces the order: reproduce,
failing regression test, root cause recorded, fix. Needs the RUP standard
authorized in `.context/` (exit 5 otherwise: see `cp-context`). The skill never
runs your tests or git.

## Steps

1. Open: write a document with `## Symptom` and `## Reproduction`, then
   `python scripts/run.py --open --title "..." --doc FILE|- [--parent ST-001]`.
   It prints the protocol with the exact follow-up commands.
2. Reproduce, then write a failing regression test whose name (or a comment
   above it) names the bug ID (`BUG-001`). Run it, save the red output.
3. Find the root cause (`references/debugging.md`: four phases, no fix before
   phase 1), not the symptom's location. Record it: `python scripts/run.py
   --diagnose BUG-001 --doc FILE|-` with a `## Root cause` that also carries an
   `Evidence:` line — the log line, failing input or component boundary that
   proved it (ADR-0019). The card moves to `3-doing`.
4. Before you edit, grep every caller of the function you touch, then fix the root cause once, in the shared code,
   not in each caller. Code you move keeps its validation and error handling.
   Fix, get the test green, then deliver with
   `cp-build --finish BUG-001 --delivery FILE|-`. `cp-build` refuses a bug
   without `## Root cause` and requires a test that references the bug ID.

## Commands

- `--open --title T --doc FILE|- [--parent ST-NNN] [--priority P]` — new bug in `1-backlog`.
- `--diagnose BUG-NNN --doc FILE|-` — card in `1-backlog`, `2-todo` or `3-doing`;
  running it again replaces the root cause and logs `root cause updated`.
- `--context-dir D` — another `.context/` (default: auto-detect or `RUP_CONTEXT_DIR`).

Exit codes: 0 ok · 1 usage/invalid document · 4 not writable · 5 not authorized.

## Common traps

- Fixing the symptom where it shows up. Diagnose first, record `## Root cause` with an `Evidence:` line (log line, failing input or component boundary) and only then edit.
- Writing a regression test that never fails, or one that does not name the bug (`BUG-001`) in its name or a comment above it. `cp-build --finish` requires a test that references the bug ID.
- Patching each caller of a shared function separately. Grep every caller, fix the cause once in the shared code, and keep the validation and error handling of the code you move.
- Running `--diagnose` on a card that is already past `3-doing`, or re-running it and expecting history to stay: it replaces the root cause and logs `root cause updated`.
- Opening a bug without `## Symptom` and `## Reproduction`: the document is invalid and exits 1.
