---
name: cp-review
description: "Use when a card sits in 4-review: review the delivery (criteria, files, tests, mutation) and record a spec verdict and a quality verdict that move the card, with proof from the running app when the project has a verify profile."
---

# cp-review — checklist and verdict

Reviews a card in `4-review` (delivered by `cp-build`) and records the verdict
in the card. Needs the RUP standard authorized in `.context/` (exit 5 otherwise:
see `cp-context`). The skill never runs your tests or git. What you could not verify is a
`- Cannot verify:` finding, never a pass; never write a verdict you would have to hedge.

## Steps

1. Print the packet: `python scripts/run.py TK-001 [--project-root DIR]`. It
   lists criteria covered, files changed vs target files, a fresh test check,
   traceability (source, parent chain, iteration) and integration steps.
2. Review the code and tests against it (`references/review.md`). Read the code the change touches (callers, shared
   helpers, the files that import what changed), not only the diff: a rename can break a file nobody edited.
   Each finding says what the code does, what goes wrong, how to fix it and what happens if it is skipped.
   A finding the builder rejects goes to `--reject` with the reason, so the next reviewer does not raise it again.
   When the project has a verify profile (`.context/verify/profile.json`, from `cp-environment --executable`), the
   packet also says how to start the app, where it answers, how to drive it and where proof goes. Start the app
   yourself and exercise each criterion through the real interface: this skill never starts a server.
3. Write a document with `## Verdict` (first line `approved` or `changes
   requested`), `## Spec` (first line `pass` or `gap`), `## Quality` (first line
   `approved` or `changes`) and `## Findings` (`none` is fine when approved).
   `approved` requires spec `pass` **and** quality `approved` (ADR-0019). What
   you could not check without more context is a finding starting with
   `- Cannot verify:` — never a silent pass.
   Add `## Runtime` when you exercised the running app: first line `pass`, `fail` or `not-applicable: <why>`, then
   one `- Evidence: <file>` per proof (screenshot, video, trace, response log). `pass` needs files that exist and have
   content. `fail` forces `changes requested`. When the profile says `required: true`, an approval without `## Runtime`
   is refused. An existing test that was edited or deleted needs a `## Red triage` line in the delivery; loosening an
   assertion only to go green is `changes requested`.
4. Record it: `python scripts/run.py --record TK-001 --doc FILE|-`.
   - `approved` -> card moves to `5-testing`.
   - `changes requested` -> back to `3-doing`, first finding as the reason.
5. After approval, merge the branch, run the full suite and move the card on
   with `cp-backlog --move` through `6-staging` to `7-done`.

## Commands

- `ID [--project-root DIR]` — checklist packet; the card must be in `4-review`.
- `--record ID --doc FILE|- [--project-root DIR]` — verdict; appends to `## Review` (earlier reviews kept). Evidence paths are
  relative to the project root (default: parent of `.context/`).
- `--reject ID --finding T --reason R` — record a finding the builder rejected, in the card's `## Decisions`; the next
  packet and package list it ("already decided, do not raise again unless the reason no longer holds").
- `--package ID` — writes `.context/reviews/ID.md` (card, delivery, checks, evidence):
  hand that file to the reviewer instead of the session.
- `--context-dir D` — another `.context/` (default: auto-detect or `RUP_CONTEXT_DIR`).

Exit codes: 0 ok · 1 usage/invalid document · 4 not writable · 5 not authorized.

## Common traps

- Approving when the spec is `gap` or the quality verdict is `changes`: `approved` requires spec `pass` and quality `approved`.
- Writing `pass` in `## Runtime` without `- Evidence: <file>` lines whose files exist and have content (paths are relative to the project root). The record is rejected, and `fail` forces `changes requested`.
- Skipping `## Runtime` when the verify profile says `required: true`: the approval is refused. Start the app yourself, since the skill never starts a server.
- Reviewing only the diff. Read callers and shared helpers too, because a rename can break a file nobody edited.
- Writing a silent pass for something you could not check: use `- Cannot verify:`. Record a finding the builder rejected with `--reject`, so the next reviewer does not raise it again.
