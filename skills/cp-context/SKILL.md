---
name: cp-context
description: "Use when a project needs its .context/ set up, checked, authorized, or existing docs imported, or the context the agents read (CLAUDE.md, AGENTS.md, skills) audited — the step before any other cp-* skill is allowed to write."
---

# cp-context — adopt the RUP standard in `.context/`

Every `cp-*` skill writes into `.context/`, but only after the user authorized
the RUP standard there (marker `.context/.rup-standard`). This skill detects the
state and, **only with the user's explicit approval**, adds what is missing.
It never overwrites or deletes existing files.

## Steps

1. Run `python scripts/run.py --status` (read-only).
2. Show the user what was found (exists, authorized, other doc dirs such as
   `.specs/` or `docs/`) and what `--init` will create (the `missing:` list,
   the marker, and a RUP pointer note in `CLAUDE.md` / `AGENT.md` — existing
   text is kept).
3. **Ask the user.** Run `--init` ONLY after they explicitly approve:
   `python scripts/run.py --init --authorized-by "<user name>"`
4. If `other doc dirs` is not "none", offer to import them (originals are never
   moved, changed or deleted). After authorization, run `--import`: it prints the
   inventory, the target list and the exact record command. Write ONE document
   with a `## <target path>` section per target (e.g.
   `## docs/01-inception/vision-and-scope.md`), the first line `Source: <original
   path(s)>`, then record it with `--record-import FILE|-`. A missing target is
   created; an existing one gets an appended `<!-- rup-import ... -->` block
   (existing lines untouched). An invalid section aborts with nothing written.

## Audit the context the agents read

`--audit` reads the project, never writes to it, and prints a packet: every `CLAUDE.md`, `AGENTS.md`, `.cursorrules`,
copilot-instructions and `SKILL.md` with its size, the weight loaded in every session, and what a script can find:
a root file longer than 150 lines (a manual, not a map), many absolute directives (NEVER, ALWAYS), the same line in
several files, and paths in backticks that do not exist. Verify each mechanical finding before you report it. Then do
the part only you can: conflicts between instructions, rules that should be judgment, facts that are no longer true and
knowledge the team has but never wrote down (the packet carries the rubric).

Write ONE report with `## Summary`, `## Findings` (`- [high|medium|low] [shift N|conflict|stale|missing] path:line —
text`, or `none`), `## Rewrites` and `## Open questions`, and record it with `--record-audit FILE|-`
(`.context/audit/context-<date>.md`). Change nothing in the project until the user approves specific fixes.

A good root file is a **map**: one-line overview, the few rules whose violation is costly, and a "where to look" table
that points to docs loaded on demand. The pointer note that `--init` adds follows that shape.

## Commands

- `--status` — report `context_dir`, `exists`, `authorized`, `missing`, `other doc dirs` (exit 0).
- `--init --authorized-by "<who>"` — create the missing standard tree, write the marker, add the pointer note.
- `--import` — import packet (needs authorization, exit 5 otherwise); "nothing to import" when no other doc dirs.
- `--record-import FILE|-` — validate and write the import document (exit 1 on unknown target or missing `Source:`).
- `--audit [--project-root DIR]` — context-audit packet; read-only on the project, no authorization needed.
- `--record-audit FILE|-` — validate the report and write `.context/audit/` (needs authorization, exit 1 on an invalid report).
- `--context-dir D` — target another `.context/` (default: auto-detect or `RUP_CONTEXT_DIR`).

Exit codes: 0 ok · 1 usage (e.g. `--init` without `--authorized-by`, or project root missing) · 4 not writable · 5 not authorized.
The standard tree is listed in `references/standard.md`.

## Common traps

- Running `--init` before the user approved it, or with no `--authorized-by`: it exits 1. Run `--status`, show the `missing:` list and ask first.
- Importing other doc directories by moving or deleting the originals. `--import` never changes them, and `--record-import` needs a `## <target path>` section and a `Source:` line for each target, otherwise it exits 1 with nothing written.
- Reporting an `--audit` mechanical finding (an overlong file, a "missing" path, a repeated line) without opening the file. Verify each one first, since the scan reads text and cannot judge it.
- Editing `CLAUDE.md`, `AGENTS.md` or a `SKILL.md` straight after `--audit`. The report goes through `--record-audit`, and the project changes only after the user approves specific fixes.
- Making the root file a manual of NEVER/ALWAYS rules. Keep it as a map: a short overview, the few costly rules and a table of where to look.
