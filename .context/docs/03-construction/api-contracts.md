# API Contracts — Core Product Skills

> Updated 2026-11-19 (host-LLM model — ADR-0012; execution skills — ADR-0013; pentest and cp-ui — ADR-0020/0021/0022).

## Status

- [x] Done (derived from the code; enforced by `tests/`)

## Overview

The skills are **CLI tools** used by an agent (the LLM). The contracts are the
CLI, the work packet, the recorded document and the `.context/` files.

## CLI — every skill

```
run.py "<briefing>" | --input FILE          # work packet (stdout, read-only)
       [--phase {Inception,Elaboration,Construction,Transition}]   # default Elaboration
       [--context-dir DIR]
run.py --record FILE|-                      # validate + write .context/
       [--phase P] [--context-dir DIR] ["<briefing>" | --input FILE]
```

## CLI — `cp-orchestrator` (adds)

| Flag | Meaning |
|------|---------|
| *(default)* | Governance work packet (`--record` records the governance document) |
| `--discipline <key>` | That discipline's work packet (record with the discipline's own `run.py`) |
| `--auto` | Iteration protocol: step 0 governance + 8 disciplines, in order, with commands + status |
| `--status` | Recorded artifact per step for the phase, and the next pending step |
| `--list` | The disciplines |
| `--estimate [--sizing F] [--json]` | Use Case Points; also recorded as `cp-orchestrator-sizing.md` |
| `--sizing-template` | Empty sizing model |

Discipline keys: `environment`, `business-modeling`, `requirements`,
`analysis-design`, `implementation`, `test`, `ccm`, `deployment`.

## CLI — execution skills (ADR-0013)

All accept `--context-dir DIR`; all writing commands need the marker.

| Skill | Commands |
|-------|----------|
| `cp-context` | `--status` · `--init --authorized-by "<who>"` · `--import` · `--record-import FILE\|-` · `--audit [--project-root DIR]` (read-only packet) · `--record-audit FILE\|-` → `.context/audit/context-<date>.md` (ADR-0029) |
| `cp-discover` | `"<idea>"` packet (default phase Inception) · `--record FILE\|- ["<idea>"]` → `docs/01-inception/cp-discover.md` (sections Problem, Users, Goals, Non-goals, Anti-goals, Constraints, Open questions) · `--triage ["<request>"] [--input FILE]` packet · `--record-triage FILE\|-` → `inbox/requests/REQ-NNN.md` (sections Request, Class, Questions, Score, Path, Reply) · `--triage-queue` (ADR-0030) |
| `cp-backlog` | `--new {epic,story,task} --title T --doc FILE\|- [--parent ID] [--priority P] [--source S]` · `--show ID` · `--list [--column C] [--type T]` · `--move ID COLUMN --reason R` · `--derive [--phase P]` · `--release-new --title T [--milestone M] [--goal G] [--target-date D]` · `--iteration-new --release R --phase P --goal G [--start S] [--end E]` · `--plan EPIC --iteration I` · `--roadmap` |
| `cp-build` | `--start ID` · `--status [ID]` · `--debt [--project-root DIR]` · `--finish ID --delivery FILE\|- [--project-root DIR]` (optional `## Red triage`: `- <test>: bug\|stale\|flaky — <why>`) |
| `cp-debug` | `--open --title T --doc FILE\|- [--parent ST-NNN] [--priority P]` · `--diagnose BUG-NNN --doc FILE\|-` |
| `cp-review` | `ID [--project-root DIR]` (checklist packet) · `--record ID --doc FILE\|- [--project-root DIR]` (verdict; optional `## Runtime`: first line `pass\|fail\|not-applicable: <why>`, then `- Evidence: <file>`) · `--reject ID --finding T --reason R` · `--package ID` |
| `cp-environment` | the document-skill protocol, plus `--executable` (packet) · `--record-profile FILE\|-` → `.context/verify/profile.json` (ADR-0029) |
| `cp-analytics` | `--plan --baseline P --mde E [--relative] [--alpha] [--power] [--variants] [--daily-traffic]` · `--read --control-n --control-conv --treatment-n --treatment-conv [--alpha] [--planned-n]` · `--explain (--input FILE\|--source NAME) --before A --after B [--metric M]` · `--funnel (--input FILE\|--source NAME)` · `--source-add NAME --source-type sheets\|metabase --approved-by WHO [...]` · `--sources` · `--fetch NAME [--max-rows N]` · `--record FILE\|- --name T` (sections Question, Method, Result, Decision, Caveats; optional Next) (ADR-0030, ADR-0031) |
| `cp-product-marketing` | `"<briefing>" --mode launch\|campaign [--phase P]` packet · `--record FILE\|-` → `docs/04-transition/cp-product-marketing-<mode>.md` · `--cards --mode M --epic-title T` (ADR-0031) |
| `cp-writing` | `--check FILE` (ADR-0027) |
| `cp-operation-pentest` | `[REQUEST] [--path SUB]` packet · `--infra SCOPE.json` surface map · `--record FILE\|-` (assessment → BUGs, coverage ledger) · `--waive PATH\|GLOB --reason R` (ADR-0020, ADR-0021) |
| `cp-operation-devreview` | `--collect (--org O\|--repo O/R) [--desde D] [--ate D] [--repos G] [--autores a,b] [--excluir-autores g] [--saida DIR] [--dry-run]` · `--report [--anonimizar] [--ranking]` · `--views [--times github\|FILE]` · `--sample [--amostra N] [--max-prs N]` · `--record FILE\|-` (JSON list of reviews) · `--contest ID --reason R [--rejeitada]` (ADR-0023; needs `gh`, no `.context/` consent) |
| `cp-ui` | `--design-system ["<briefing>"] [--product N] [--out DIR]` · `--design-system --record FILE\|- --chosen-by NAME [--page P] [--force --reason R]` · `--audit ["<scope>"] [--path SUB] [--visual]` · `--audit --record FILE\|- [--by NAME]` · `--audit --verify BUG-NNN [--visual] [--evidence PATH]` (ADR-0022) |

Delivery document (`cp-build --finish`): `## What was done`, `## Files changed`,
`## Tests` (one line `- <path>::<test> — covers <ID>[, <ID>]`), `## Red evidence`
(one `### <path>::<test>` block with fenced output per test). Review document:
`## Verdict` (first line `approved` or `changes requested`) and `## Findings`.

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | Success |
| 1 | Usage error — missing briefing, unreadable `--input`/`--record` source, empty document, **missing required artifacts**, invalid sizing model, `--record` with `--discipline` |
| 4 | `.context/` not writable |
| 5 | Needs authorization — `.context/` has no `.rup-standard` marker; nothing was written. Ask the user, then `cp-context --init` |

Exit 1 also covers: invalid card/delivery/review/import document (the problems are
printed; nothing is written), unknown card ID or column, a move without a reason,
`--init` without `--authorized-by`.

## Recorded document

One markdown document per skill run:

```markdown
# <Role>                       ← one per role, in the packet's order
## <Artifact>                  ← one per required artifact (exact name)
...
```

Validation: each required artifact must appear in a level-2 heading (`## `);
matching ignores case, punctuation and parenthesised qualifiers
(`## Supplementary Specifications` satisfies "Supplementary Specifications (FURPS)").

## `.context/` files (mandatory — ADR-0011)

| Run | File |
|-----|------|
| discipline `<key>` in phase P | `.context/docs/<NN-P>/cp-<key>.md` |
| governance | `.context/docs/<NN-P>/cp-orchestrator.md` |
| `--estimate` | `.context/docs/<NN-P>/cp-orchestrator-sizing.md` |
| every write | one row in `.context/tracking/rup-log.md` |

```markdown
---
skill: cp-requirements
discipline: Requirements
phase: Elaboration
milestone: Lifecycle Architecture (LCA)
generated_at: 2026-11-03T14:30:00
---

# Requirements — Elaboration
## Briefing      (quoted, first 1500 chars)
## Artifacts     (the recorded document)
```

## Card files (`.context/kanban/<column>/<ID>.md`)

Frontmatter keys in order: `id, type, title, status, parent, priority, source,
created_at, updated_at` (epics add `release`, `iteration`; build adds `branch`).
Body: `# <ID> — <title>`, the type's sections, optional `## Delivery` /
`## Review`, then `## History` (always last). Schema: `data-dictionary.md`.

## Sizing model (`--sizing` file)

```json
{
  "actors":   [{"type": "simple|average|complex", "count": 0}],
  "usecases": [{"type": "simple|average|complex", "count": 0}],
  "technical_factors":     {"T1": 0, "...": "0..5, T1..T13, empty = neutral"},
  "environmental_factors": {"F1": 0, "...": "0..5, F1..F8, empty = neutral"},
  "productivity_hours": 20
}
```

Output: `uaw`, `uucw`, `uucp`, `tcf`, `ef`, `ucp`, `effort_hours` (+ inputs).

## Decisions

- Skills talk via `subprocess` + files, not Python import (ADR-0004).
