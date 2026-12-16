# Architecture — Core Product Skills

> Updated 2026-12-16 (host-LLM model — ADR-0012; execution skills — ADR-0013; pentest — ADR-0020/0021; cp-ui — ADR-0022; devreview — ADR-0023; verification, audit, triage, analytics, marketing — ADR-0029/0030/0031).

## Status

- [x] Done (current architecture documented)

## Principle

**The agent running a skill is the LLM.** The skills never call a model: they
are deterministic, standard-library scripts that (1) compile a *work packet* for
the agent and (2) validate and record the agent's document into the project's
`.context/` (mandatory, ADR-0011). Same model, same conversation context, no API
key, proxy or extra dependency.

## Layered view

```
┌──────────────────────────────────────────────────────────────┐
│ HOST AGENT = the LLM (outside this repo)                     │
│   Claude Code: ~/.claude/skills/ or the plugin   Kiro: ~/.kiro/skills/
│   Hermes: <skills>/creative/
└──────┬─────────────────────────────────────────▲─────────────┘
       │ 1. run.py "<briefing>" --phase P         │ packet (stdout)
       │ 3. run.py --record doc.md --phase P      │ ok / missing artifacts
┌──────▼─────────────────────────────────────────┴─────────────┐
│ SKILLS (this repo, installed by scripts/install.sh)          │
│  cp-orchestrator   governance packet · --discipline · --auto │
│                     --status · --estimate (UCP)               │
│  cp-<discipline>×8 SPEC (roles, missions, artifacts as data) │
│  _shared/discipline.py  packet rendering + --record validation│
│  cp-{context,discover,backlog,build,debug,review,…}  execution │
│  _shared/context.py     .context/ resolution, writing, marker │
│  _shared/{consent,cards,roadmap,testcheck*,frontmatter}.py    │
│  _shared/rup.py         phases, ordered disciplines, exits    │
└──────────────────────────────┬───────────────────────────────┘
                               │ writes
                               ▼
        <project>/.context/docs/<NN-phase>/cp-<skill>.md
        <project>/.context/tracking/rup-log.md
```

## Components

| Component | Path | Responsibility |
|-----------|------|----------------|
| **Registry** | `skills/_shared/rup.py` | Phases, ordered `DISCIPLINES`, exit codes, `setup_console()` |
| **Engine** | `skills/_shared/discipline.py` | `render_packet()`, `prior_artifacts()`, `missing_artifacts()`, `record()`, shared CLI |
| **Context helper** | `skills/_shared/context.py` | `resolve_context_dir()`, `ensure_writable()`, `write_artifact()`, log, marker gate (`has_consent`, `require_consent`, `append_event`) |
| **Consent** | `skills/_shared/consent.py` | Detect state, `init_context`, import, pointer note in `CLAUDE.md`/`AGENT.md` |
| **Cards** | `skills/_shared/{frontmatter,cards}.py` | Card model, IDs, criteria, moves, History, roll-up, derivation from requirements |
| **Roadmap** | `skills/_shared/roadmap.py` | Releases/iterations, generated `06-roadmap.md` / `06-board.md` |
| **Test checks** | `skills/_shared/testcheck{,_py,_js}.py` | Value checks of declared tests (Python `ast`, JS/TS patterns) |
| **Execution skills** | `skills/cp-{context,discover,backlog,build,debug,review,analytics,product-marketing,writing,ui,operation-pentest,operation-devreview}/` | Authorization and context audit, discovery and request triage, cards/roadmap, TDD delivery, bugs, review with runtime proof, analytics, launch and campaign plans, writing, UI, security, developer evaluation |
| **Verification** | `skills/_shared/{verifyprofile,contextaudit}.py` | Verify profile and evidence checks; context audit (inventory, stale paths, duplicates) (ADR-0029) |
| **Triage** | `skills/_shared/triage.py` | Classes, five questions, priority, path, `REQ-NNN` queue (ADR-0030) |
| **Analytics** | `skills/_shared/{analytics,datasources}.py` | Experiment size and reading, mix/rate split, funnel; read-only Google Sheets and Metabase with guards and receipt (ADR-0030, ADR-0031) |
| **Marketing** | `skills/_shared/marketing.py` | Launch and campaign specs, `## In-Product Work` parser, epic and stories (ADR-0031) |
| **Plugin and agent** | `.claude-plugin/`, `agents/cp-reviewer.md` | Claude Code plugin and marketplace manifests; independent reviewer (ADR-0030) |
| **Published site** | `landing/`, `site/` | Landing page (prerendered), deck, AWS hosting with CSP by script hash (`site/deploy.sh`) |
| **Discipline skills** | `skills/cp-<discipline>/scripts/run.py` | `SPEC` (roles, missions, artifacts) + `discipline.main()` |
| **Orchestrator** | `skills/cp-orchestrator/scripts/run.py` | Governance spec, `--discipline`, `--auto` protocol, `--status`, UCP |
| **Installer** | `scripts/install.sh` | Copies every `skills/*/SKILL.md` dir + `_shared` to Hermes, Kiro (`CLAUDE_SKILLS_DIR`) and Claude |

## The protocol

1. **Packet** — `run.py "<briefing>" [--input F] --phase P [--context-dir D]`
   prints: instructions (one document, `# <Role>`, `## <Artifact>`, RUP rules,
   the exact `--record` command), the briefing, the earlier artifacts from
   `.context/`, and each role's goal/perspective/mission/artifacts. Read-only.
2. **Document** — the host writes it.
3. **Record** — `run.py --record FILE|- --phase P ["<briefing>"|--input F]`:
   every required artifact must have a level-2 heading containing its name
   (case, punctuation and parenthesised qualifiers ignored); otherwise it lists
   the missing ones, writes nothing and exits 1. Then `.context/` is written.

## Chaining

`prior_artifacts()` embeds, from `.context/docs/<NN-phase>/`: for a discipline,
the governance artifact + the disciplines **before** it in RUP order; for
governance, every discipline of the phase. Bodies only (after `## Artifacts`),
each capped at 12 000 chars. Doing the steps in order therefore gives each one
the output of the previous ones; `--auto` prints that order with the commands
and `--status` the progress.

`--discipline <key>` runs the discipline's skill in a subprocess (ADR-0004) with
an explicit `--context-dir` (the child's cwd is the skills root, so it must not
resolve `.context/` itself).

## Artifacts in `.context/` (mandatory — ADR-0011)

- `.context/docs/<NN-phase>/cp-<skill>.md` (+ `cp-orchestrator-sizing.md` from
  `--estimate`), with provenance frontmatter; regenerated per run; curated docs
  never touched.
- `.context/tracking/rup-log.md`: one row per write.
- Resolution: `--context-dir` > `RUP_CONTEXT_DIR` > nearest `.context/` up to the
  git root > `<git root or cwd>/.context`. Unwritable → exit 4; not authorized
  (no marker) → exit 5.

## Authorization gate (ADR-0013)

Every writing command checks `.context/.rup-standard`; without it: no write,
exit **5**, and a message with what was found, what would change and "ask the
user; on approval run `cp-context --init`". Read-only packets work with a
warning. `--init` adds missing folders/skeletons, the marker and the pointer
block in `CLAUDE.md`/`AGENT.md`; it never overwrites or deletes.

## Execution flow (ADR-0013)

```
cp-context (authorize) → cp-discover (cp-discover.md) → cp-requirements …
  → cp-backlog --derive/--new (EP → ST → TK) → --plan into releases/iterations
  → cp-build --start (3-doing) … --finish (checks tests, 4-review)
  → cp-review (5-testing | back to 3-doing) → --move … 7-done
cp-debug --open/--diagnose → cp-build --finish for BUG cards
cp-operation-pentest (audit → --record) → one BUG per confirmed finding → cp-debug/cp-build → cp-review
cp-operation-devreview --collect (read-only gh) → --report → --sample → agent reads + verifies → --record → --report → feedback
cp-discover --triage (request that just arrived) → answer-now | schedule | scope-first | redirect
cp-environment --executable → --record-profile (verify profile) → cp-review ## Runtime (proof from the running app)
cp-context --audit → agent's report → --record-audit (read-only on the project)
cp-product-marketing --mode launch|campaign → --record → --cards (epic + stories) → cp-backlog --plan → build → review
cp-analytics --source-add (owner approves) → --fetch (receipt) → --explain|--funnel|--read|--plan → --record → ## Next (triage | discover)
cp-ui --design-system (operator picks) … cp-ui --audit → one BUG per finding → cp-build --start → cp-debug --diagnose → fix → cp-ui --audit --verify → cp-build --finish
```

State: cards in `.context/kanban/<column>/`, `.context/roadmap/R<n>*.md`, views
`docs/06-roadmap.md` / `06-board.md` regenerated after every change. Moves are
declarations; the test brake is in `--finish` (declared tests exist, tie to a
criterion, are non-trivial, carry red evidence). The skills never run git or the
project's tests. `_shared/discipline.py` `prior_artifacts()` embeds
`cp-discover.md` first in every later packet.

## Software sizing

`compute_ucp` + `ucp_from_model` (validation) behind `--estimate`. The governance
packet carries the exact `--sizing-template` / `--estimate` commands and forbids
computing UCP by hand; FPA and COCOMO II are the host's estimates.

## Architectural decisions

- **ADR-0004** — Skills talk via `subprocess` + files, not Python import.
- **ADR-0005** — `install.sh` does `rm -rf` on the destination before copying.
- **ADR-0008** — RUP family: orchestrator + 8 discipline skills.
- **ADR-0009** — UCP computed deterministically in the orchestrator.
- **ADR-0010** — legacy Software Factory `cp-*` removed, `rup-*` flattened into `skills/`.
- **ADR-0014** — RUP skills renamed from `rup-*` to `cp-*`.
- **ADR-0011** — Artifacts always persisted into `.context/`.
- **ADR-0012** — The host agent is the LLM; CrewAI, `llm.py`, proxy, chat removed.
- **ADR-0013** — Execution skills, authorization gate (amends ADR-0011), cards,
  roadmap and generated views, test-value checks.
- **ADR-0015** — Root `docs/` removed; `.context/` is the only documentation.
- **ADR-0016** — `cp-test` measures test value (mutation in disposable copies).
- **ADR-0017** — Front door: `cp-orchestrator --route`.
- **ADR-0018** — Audit closure: a verdict for every discovered module.
- **ADR-0019** — Trigger-first descriptions, task brief, verification gate, two review verdicts.
- **ADR-0020** — `cp-operation-pentest`: white-box code security audit.
- **ADR-0021** — `cp-operation-pentest --infra`: map-only surface map.
- **ADR-0022** — `cp-ui`: design system before code, UI audit after code.
- **ADR-0023** — `cp-operation-devreview`: developers evaluated from their PRs (read-only `gh`).
- **ADR-0024 … ADR-0028** — The board in GitHub and Jira import; measured quality of the set; `cp-writing`; minimal-change habits.
- **ADR-0029** — Proof from the running app, executable environment, context audit, red-test triage.
- **ADR-0030** — `cp-analytics`, request triage, Claude Code plugin, `cp-reviewer`, Common traps, stricter validator.
- **ADR-0031** — `cp-product-marketing`; read-only external data for analytics (Google Sheets, Metabase).

Full record: `.context/tracking/decisions.md`.
