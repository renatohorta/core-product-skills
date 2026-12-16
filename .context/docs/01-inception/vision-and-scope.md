# Product Vision — Core Product Skills

> Source of truth: `.context/`. Updated 2026-12-16.

## Status

- [x] Done (vision updated for the RUP family — ADR-0008, ADR-0010; execution skills, evidence, analytics and product marketing — ADR-0013 … ADR-0031)

## What it is

**Core Product Skills** is the canonical repository of the **`cp-*` skills**,
which implement the **Rational Unified Process** (Kruchten, *The Rational Unified
Process: An Introduction*, 3rd ed.) — 9 disciplines, 1 orchestrator and 21
roles — and the **execution skills** that carry a piece of work from the first
idea to a measured result: discovery and request triage, backlog, test-first
build, debugging, review with proof from the running app, security and UI
audits, developer evaluation, writing, product marketing (launch and
campaigns) and analytics (21 skills in all: 9 document and 12 execution).
**The agent running a skill (Claude Code, Kiro, Hermes) is the LLM** (ADR-0012):
the skills hand it a work packet and record its artifacts into the project's
`.context/`.

This repository is the **single source code**: any change is made here and
propagated to the consuming agents (**Hermes Agent**, **Kiro** and **Claude Code**) via
`scripts/install.sh`, or installed in Claude Code as a plugin (`.claude-plugin/`).

> History: the repository previously hosted the Software Factory family
> (also `cp-*`, different skills). It was deprecated (ADR-0007) and then removed (ADR-0010); it remains
> in the git history up to commit `6490694`.

## Problem it solves

Without this repository, each agent would have its own divergent copy of the
skills. That caused:

- **Divergence** between the skill installed in Hermes and the one installed in Claude.
- **Rework** when fixing the same bug in two places.

And running the RUP roles as a separate LLM pipeline (the former CrewAI crews)
meant a second model, its own API key or a proxy, cost on top of the agent's,
and the loss of the conversation context the agent already had (ADR-0012).

## Value proposition

| Pillar | How it materializes |
|--------|---------------------|
| **Single source of truth** | Skills edited in `skills/`, propagated by `install.sh` |
| **Single entry point** | `cp-orchestrator` governs the lifecycle and dispatches the disciplines |
| **Faithful to RUP** | Phases/milestones (LCO, LCA, IOC, PR), roles and artifacts from Kruchten |
| **Deterministic where possible** | Use Case Points computed in code, exposed to the agent as a tool |
| **Same LLM, same context** | The host agent plays the RUP roles itself — no API key, proxy or extra model |
| **Persisted** | Every artifact recorded in the project's `.context/` (ADR-0011) |
| **Evidence, not claims** | A delivery needs red evidence and a verification; a review separates spec from quality and can require proof from the running app; tests are measured by mutation (ADR-0016, ADR-0019, ADR-0029) |
| **From idea to measured result** | Discovery and triage in, launch and campaign plans and analytics out; an insight goes back to discovery (ADR-0030, ADR-0031) |
| **Reads outside, never writes outside** | External data (Google Sheets, Metabase, GitHub) is read-only, from sources the owner approved, with a receipt; nothing is sent or published (ADR-0023, ADR-0031) |
| **Portability** | Zero OS/machine paths and zero hardcoded personal values |

## Users

| Persona | Use |
|---------|-----|
| **Hermes Agent** | Consumes the skills installed in `$HERMES_SKILLS_DIR/creative/` |
| **Claude Code** | Consumes the skills installed in `~/.claude/skills/`, or as a plugin (`/plugin marketplace add renatohorta/core-product-skills`) |
| **Kiro** | Consumes the same folders in `~/.kiro/skills/` |
| **Product manager / owner** | Discovery, requirements, backlog, triage, launch and campaign plans, reading analytics |
| **Developer** | Test-first build, debugging, the in-product work of a plan as cards |
| **Tech lead / QA** | Review with proof, test-value audit, security and UI audits, developer evaluation |
| **Growth and lifecycle marketer** | Campaign briefs and measurement plans (a person publishes the texts) |
| **Developer/maintainer** | Edits the skills here and runs `install.sh` |
| **CLI operator** | Runs `run.py` by hand to read a packet or record a document |

## Scope

**In scope**
- Source code of the 21 `cp-*` skills (SKILL.md + `scripts/run.py` + `references/`)
- Shared helpers (`skills/_shared/`: registry, packet/record engine, `.context/` writer)
- Install/propagation script (`scripts/install.sh`) and the Claude Code plugin manifests and reviewer agent (`.claude-plugin/`, `agents/`)
- The landing page (`landing/`), the presentation deck and the AWS hosting (`site/`), and the tests, evals and validator that keep the set honest

**Out of scope**
- Agent runtime (Hermes Agent and Claude Code are separate projects)
- The target projects where the skills run
- Any LLM client, credential or endpoint — the host agent is the model
- Any integration that sends, publishes or configures something outside the machine (e-mail, ads, notifications), and any write to an external data source
- SEO as a skill (not decided; a new discovery first)

## Design principles

1. **Skill is self-contained** — each `run.py` embeds its own agents; it does
   not depend on an external agents directory.
2. **The orchestrator is the single interface** — the user talks to
   `cp-orchestrator`; it plans, sizes, emits Work Orders and dispatches.
3. **Uniform protocol** — packet (`"<briefing>" [--input] [--phase]`) → one
   document with `## <Artifact>` per required artifact → `--record`.
4. **Compute, don't guess** — deterministic formulas (UCP) run in code
   (`--estimate`); the packet tells the agent to use them.
5. **Documentation in `.context/`** — never in `.hermes/` or `.claude/`.
6. **Numbers over adjectives** — a metric without a target, an analysis without figures or a review without proof is refused by the recorder.
7. **Read outside, never write outside** — keys live in environment variables (only their names are stored); every external read leaves a receipt.

## Decisions

- **ADR-0001** — Source of truth in `.context/`.
- **ADR-0011** — Artifacts always persisted into `.context/`.
- **ADR-0008** — RUP family as the active product.
- **ADR-0009** — Use Case Points computed in the orchestrator.
- **ADR-0010** — legacy Software Factory `cp-*` removed; RUP skills flattened into `skills/`.
- **ADR-0014** — RUP skills renamed from `rup-*` to `cp-*`.
- **ADR-0012** — The host agent is the LLM; CrewAI, `llm.py`, proxy and chat removed.
- **ADR-0013** — Execution skills (context, discover, backlog, build, debug, review).
- **ADR-0016 / ADR-0018 / ADR-0019** — Test-value audit, audit closure, evidence gates.
- **ADR-0020 / ADR-0022 / ADR-0023** — Security audit, design system and UI audit, developer evaluation.
- **ADR-0024 / ADR-0025** — The board in GitHub, Jira import.
- **ADR-0026 … ADR-0028** — Measured quality of the set, `cp-writing`, minimal-change habits.
- **ADR-0029** — Proof from the running app, executable environment, context audit, red-test triage.
- **ADR-0030** — Analytics, request triage, plugin, reviewer agent, Common traps.
- **ADR-0031** — Product marketing; read-only external data for analytics.
