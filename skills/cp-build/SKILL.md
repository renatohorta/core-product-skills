---
name: cp-build
description: "Use when implementing a kanban task or bug test-first: start it (branch, packet, TDD rules) and finish it with a delivery whose tests are checked for value and evidence."
---

# cp-build — start and finish a task

Takes a task (or bug) card from `.context/kanban/` to `4-review` with tests
that prove its acceptance criteria. Needs the RUP standard authorized in
`.context/` (exit 5 otherwise: see `cp-context`). The skill never runs your
tests or git; it checks what you declare. Never write a command or a result you did
not run (`Commit: none — <why>` when there is no commit).

## Before you write

Read the card and the code it touches, then list every place the change must reach: callers, tests, fixtures, config,
exports, and what it could break for users (data it would destroy or expose). That list is the scope; extra features
are not. Then take the first option that fully works:

1. Does it need to exist? Skip what nobody asked for, and say so.
2. Is it already in this codebase (helper, component, service, pattern)? Use it the way the surrounding code does.
3. The standard library or a platform feature? Use it, unless the project has its own.
4. A dependency already installed? Use it. Never add one for a few lines.
5. Otherwise the minimum code that works. Never cut validation at trust boundaries, error handling that prevents
   data loss, security or accessibility.

A deliberate shortcut with a known limit gets a comment `shortcut: <the limit>, <when to upgrade>`;
`--debt` lists them so "later" does not become "never".

## Steps

1. Start: `python scripts/run.py --start TK-001`. The card moves to `3-doing`,
   gets a `branch`, and the skill prints the packet: card, parent story with
   its criteria, earlier RUP artifacts, TDD rules and the exact `--finish` command.
2. Create the branch, then per criterion: write the test first and run it, see it
   fail (save the output), implement, run it again (green), commit.
3. Write the delivery document (format in `references/tdd.md`). It needs
   `## Verification` — `Command:`, `Result:` and `Commit:` of the green run — and
   a `## Rulings` line for every deviation (`what — why — what it costs`). End it with `## Skipped`: what you skipped or
   could not check and any risk the reviewer must know (`nothing skipped` is valid; its absence is a warning).
   If an existing test went red or you edited or deleted one, add `## Red triage` with one line per test:
   `- <test or file>: bug|stale|flaky — <why>`. `bug`: the product broke and the code was fixed. `stale`: the contract
   changed on purpose, and the reason says what changed. `flaky`: environment, timing or data, and the reason names the
   cause. Never loosen or delete an assertion only to make a test pass. A line without a class or a real reason is rejected.
4. Finish: `python scripts/run.py --finish TK-001 --delivery FILE|-`. Problems
   are printed under `Delivery rejected:` and nothing is written (exit 1): fix
   and rerun. On success the card gets `## Delivery` and moves to `4-review`.

## References

`references/tdd.md` — delivery format, the verification gate, the task brief.
`references/dispatch.md` — handing a card to a subagent (when the harness has one)
and reviewing its result.

## Commands

- `--start ID` — task/bug in `1-backlog`, `2-todo` or `blocked`.
- `--debt [--project-root DIR]` — read-only ledger of every `shortcut:` comment (file, line, limit, upgrade trigger).
- `--status [ID]` — read-only: what is in `3-doing`, with delivery, verification and
  mutation state, and the next command (the resume map after a compaction).
- `--finish ID --delivery FILE|- [--project-root DIR]` — card in `3-doing`;
  project root defaults to the parent of `.context/`. Bugs also get `## Fix`
  and `## Regression test`, and need a `## Root cause` first (`cp-debug --diagnose`).
  A BUG opened by cp-ui may be proven by `cp-ui --audit --verify ID` (pass, made after
  `--start`) instead of a regression test; other bugs still need a test.
- `--context-dir D` — another `.context/` (default: auto-detect or `RUP_CONTEXT_DIR`).

Exit codes: 0 ok · 1 usage/rejected delivery · 4 not writable · 5 not authorized.

## Common traps

- Writing the test after the code: the red evidence is then invented or missing, and `--finish` rejects the delivery.
- Listing a test that asserts only constants or never calls project code: the test check flags it as trivial.
- Loosening or deleting an assertion only to get green, or leaving the edit out of `## Red triage`: classify each edited test as `bug`, `stale` or `flaky` with a real reason, and fix the code when the product broke.
- Writing `Command:`, `Result:` or `Commit:` for a run you did not make. The skill never runs your tests or git, so use `Commit: none — <why>` when there is no commit.
- Adding a feature or dependency the card did not ask for. Record deliberate shortcuts as `shortcut: <limit>, <when to upgrade>` so `--debt` lists them, and name unfinished work under `## Skipped`.
