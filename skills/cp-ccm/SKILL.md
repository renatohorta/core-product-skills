---
name: cp-ccm
description: "Use when the user needs configuration and change management: product configuration, version control conventions, baselines, change requests, defect workflow or the CCM plan (RUP Configuration & Change Management, 7/9)."
---

# cp-ccm — RUP Configuration & Change Management Discipline

This skill covers the RUP **Configuration & Change Management Discipline**: baselines, workspace policy and formal Change Requests.

Grounded in *The Rational Unified Process: An Introduction* (3rd ed.), Philippe
Kruchten. Part of the `rup` family — drive the whole lifecycle through
`cp-orchestrator`, or run this discipline directly.

## Agents (2)

| Agent (slug) | Role | Artifacts |
|--------------|------|-----------|
| `configuration-manager` | Configuration Manager | Configuration Management Plan, Baselines |
| `change-control-manager` | Change Control Manager | Change Request (CR) |

## Phase focus

All phases

## How to run this skill — you are the LLM

This skill does not call any model: **you, the agent running it, produce the
artifacts**. The script gives you the work packet and records your result.

1. **Get the work packet** (read-only):

   ```bash
   python scripts/run.py "<briefing>" --phase <Inception|Elaboration|Construction|Transition>
   python scripts/run.py --input briefing.md --phase Elaboration     # long briefings
   ```

   It prints the RUP roles of this discipline (goal, perspective, mission), the
   **exact list of artifacts** you must write, the briefing, and the artifacts
   already recorded in `.context/` that this discipline builds on (governance +
   the earlier disciplines of the same phase).

2. **Write ONE markdown document**: a `# <Role>` per role, and a level-2
   heading `## <Artifact>` for every artifact listed. Follow the RUP conventions,
   reuse names/IDs from the earlier artifacts, state assumptions explicitly.

3. **Record it — mandatory** (the packet prints the exact command):

   ```bash
   python scripts/run.py --record doc.md --phase Elaboration "<briefing>"
   cat doc.md | python scripts/run.py --record - --phase Elaboration --input briefing.md
   ```

   The recorder checks that every required `## <Artifact>` section exists (if not,
   it lists the missing ones, writes nothing and exits `1` — add them and record
   again) and writes `.context/docs/<NN-phase>/cp-ccm.md` with a provenance header,
   plus a row in `.context/tracking/rup-log.md`.

## CLI contract

| Argument | Meaning |
|----------|---------|
| `briefing` (positional) | Business demand / context for the discipline |
| `--input <file>` | Read the briefing from a file (alternative to positional) |
| `--phase {Inception,Elaboration,Construction,Transition}` | RUP phase (default: Elaboration) |
| `--context-dir <dir>` | The `.context/` (default: `$RUP_CONTEXT_DIR`, else the nearest up to the git root) |
| `--record <file\|->` | Validate your document and write it to `.context/` |

Exit codes: `0` success · `1` usage error / missing artifacts · `4` `.context/`
not writable. Standard library only — no LLM key, no `crewai`.

## Reference

Agent → artifact mapping and missions: `references/agents.md`.

## Common traps

- Writing a Change Request without the `## Change Request (CR)` heading, or a plan without `## Configuration Management Plan`: `--record` exits 1 and nothing is written.
- Defining baselines with no identifiable content (which artifacts, which commit or tag, who approved). Name them using the IDs and artifacts already recorded in `.context/`.
- Using this skill to open a bug or a task: bugs go through `cp-debug` and cards through `cp-backlog`. A CR here records a change to a baselined item and its impact.
- Recording one new CR and expecting the earlier ones to remain: each run regenerates `.context/docs/<NN-phase>/cp-ccm.md`, so repeat the CRs you want to keep.
- Recording before the user authorized `.context/`: it exits 5, so run `cp-context` and wait for the user's approval.
