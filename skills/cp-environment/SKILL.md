---
name: cp-environment
description: "Use when the user needs the development environment defined: tools, process, guidelines, hardware and software requirements, and the development case, or the app made startable and verifiable: one start command, system tests, verify profile (RUP Environment, 1/9)."
---

# cp-environment — RUP Environment Discipline

This skill covers the RUP **Environment Discipline**: tailoring the process and producing the Development Case, guidelines and templates.

Grounded in *The Rational Unified Process: An Introduction* (3rd ed.), Philippe
Kruchten. Part of the `rup` family — drive the whole lifecycle through
`cp-orchestrator`, or run this discipline directly.

## Agents (1)

| Agent (slug) | Role | Artifacts |
|--------------|------|-----------|
| `process-engineer` | Process Engineer | Development Case, Project-Specific Guidelines, Templates |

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
   again) and writes `.context/docs/<NN-phase>/cp-environment.md` with a provenance header,
   plus a row in `.context/tracking/rup-log.md`.

## Executable environment and verify profile

The Development Case describes the environment. This part makes it **run**, so an agent can start the app and a
reviewer can check a delivery against it (ADR-0029).

1. `python scripts/run.py --executable` prints the steps: inventory what exists and reuse it, find the services the app
   needs, write one command that starts everything, add system tests where there are none (real flow, a session helper,
   layered assertions, proof kept), and triage a red test before touching it (real bug, stale test or flaky; never loosen
   an assertion only to go green).
2. Write ONE JSON object (`app`, `start`, `driver`, and `url` for web and API; optional `stop`, `checks`, `evidence_dir`,
   `required`) and record it: `python scripts/run.py --record-profile FILE|-`. It is validated, then written to
   `.context/verify/profile.json`. A secret in it is refused: use the name of an environment variable.
3. `cp-review` reads the profile. With `required: true`, a review cannot approve a card without `## Runtime` proof.
   Start with `false`; turn it on when the team is ready.

The skills never start or stop a server and never run the profile's commands: they print them.

## CLI contract

| Argument | Meaning |
|----------|---------|
| `briefing` (positional) | Business demand / context for the discipline |
| `--input <file>` | Read the briefing from a file (alternative to positional) |
| `--phase {Inception,Elaboration,Construction,Transition}` | RUP phase (default: Elaboration) |
| `--context-dir <dir>` | The `.context/` (default: `$RUP_CONTEXT_DIR`, else the nearest up to the git root) |
| `--record <file\|->` | Validate your document and write it to `.context/` |
| `--executable` | Print the packet to make the app startable and verifiable |
| `--record-profile <file\|->` | Validate the verify profile (JSON) and write `.context/verify/profile.json` |

Exit codes: `0` success · `1` usage error / missing artifacts · `4` `.context/`
not writable. Standard library only — no LLM key, no `crewai`.

## Reference

Agent → artifact mapping and missions: `references/agents.md`.

## Common traps

- Missing one `## <Artifact>` heading (`## Development Case`, `## Project-Specific Guidelines` or `## Templates`): `--record` exits 1 and nothing is written.
- Writing a Development Case that describes the ideal process. It should tailor the process the team actually uses, with each deviation from the RUP standard and the reason.
- Setting `"required": true` in the verify profile before the team can produce `## Runtime` proof: `cp-review` then cannot approve any card. Start with `false` and turn it on when the team is ready.
- Putting a token, password or key value in the profile passed to `--record-profile`: it is refused. Write the name of an environment variable.
- Expecting `--executable` or `--record-profile` to start the app or run the profile's commands. They print the steps and validate the JSON, and starting the app is your job.
