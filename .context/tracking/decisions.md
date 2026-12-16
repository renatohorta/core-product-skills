# Decision Log (ADRs) — Core Product Skills

> Every important decision is recorded here with context and rationale.

---

## ADR-0001 — Source of truth in `.context/`

**Date**: 2026-08-18 · **Status**: Accepted

**Context**: The project context was spread across `.hermes/` and `.claude/`,
polluting the repository and tying the documentation to a specific agent.

**Decision**: All context is read and written in `.context/`. `CLAUDE.md` and
`AGENT.md` at the root are only pointers. Creating `.hermes/`/`.claude/` for
context is forbidden.

**Consequences**: Documentation portable across agents; a single place to
consult. `docs/` still exists for human-facing documentation — in case of
divergence, `.context/` prevails.

---

## ADR-0002 — `cp-full-dev` merged into `cp-orchestrator`

**Date**: before 2026-08-18 · **Status**: Superseded by ADR-0010 (the `cp-*` family was removed)

**Context**: The NEXUS pipeline (7 phases, 39 agents) lived in a separate skill,
triggered by the orchestrator via subprocess — an extra hop and two surfaces to
keep in sync.

**Decision**: NEXUS runs natively in the orchestrator via `NexusExecutor`; the
`cp-full-dev` skill was eliminated. Access is through the `full-dev` mode.

**Consequences**: Less indirection and automatic mode detection
(full/sprint/micro). In exchange, the orchestrator's `run.py` grew larger and
concentrates more responsibility.

---

## ADR-0003 — Provider-agnostic LLM resolution

**Date**: before 2026-08-18 · **Status**: Superseded by ADR-0012 (no LLM client in the skills)

**Context**: Without an explicit `llm=`, CrewAI falls into the OpenAI default and
fails with `OPENAI_API_KEY is required` even with another provider configured.

**Decision**: `skills/deprecated/_shared/llm.py` resolves the LLM in this order: agent env
vars → project `.env` → per-provider key detection → default
`gemini/gemini-2.5-flash`. Every skill uses `build_crew_llm()`.

**Consequences**: The skills work with the host agent's LLM (Hermes or Claude)
without code changes. `_shared` must be propagated to the **root** of each
agent's skills, not to the category.

---

## ADR-0004 — Communication between skills via subprocess + files

**Date**: before 2026-08-18 · **Status**: Accepted

**Context**: The orchestrator needs to trigger 14 other skills.

**Decision**: Triggering via `subprocess.run` with an argument list (no
`shell=True`), passing context by file (`_ctx_<phase>.txt`) and receiving
artifacts in `outputs/pipeline_<timestamp>/`.

**Consequences**: Each skill remains self-contained and independently
installable, and a skill that hangs does not bring down the orchestrator (600s
timeout per phase). In exchange, the CLI contract becomes implicit coupling —
hence the `invoke` metadata (and DT-03, which proposes validating it
automatically).

---

## ADR-0005 — Installation by destructive copy

**Date**: before 2026-08-18 · **Status**: Accepted

**Context**: Installed copies diverged from the repository when edited at the
destination.

**Decision**: `install.sh` does `rm -rf "$dst"` before copying; `__pycache__/`
and `outputs/` are removed from the destination after the copy.

**Consequences**: The install is always a faithful mirror of the repository and
local edits are discarded by design. Risk: pointing `HERMES_SKILLS_DIR`/
`CLAUDE_SKILLS_DIR` at a directory with its own content erases that content.

---

## ADR-0006 — Mode auto-detection instead of an optional flag

**Date**: before 2026-08-18 · **Status**: Superseded by ADR-0010 (applied to the removed `cp-*` family)

**Context**: Alternative skill modes controlled by an optional flag with
`default=False` were never triggered — the LLM calls the skill via function
calling and decides the parameters itself, without "remembering" the flag.

**Decision**: The correct mode is **detected** from the input content, not
declared by a flag.

**Consequences**: Skills work without extra instruction to the LLM. Requires
explicit, tested detection heuristics — and a clear fallback, to avoid falling
into a generic template without a signal that detection failed.

---

## ADR-0007 — All cp-* skills moved to `skills/deprecated/` (deprecated mode)

**Date**: 2026-10-04 · **Status**: Superseded by ADR-0010

**Context**: The 15 `cp-*` skills were the active product of the repository, but
the whole `cp-*` pipeline is being retired. Keeping them at the top of `skills/`
made `install.sh` and the test suite treat them as the current, installable
skills — the default `./scripts/install.sh` propagated them and `skills/cp-*`
glob was the implicit "the skills" location.

**Decision**: Every `cp-*` directory (and the `_shared` helper, which is not a
skill but is imported by all of them via the relative path
`.../scripts/run.py → parent³`) was moved with `git mv` into
`skills/deprecated/`. The skills are in **deprecated mode**: `install.sh`
installs **nothing** by default and only propagates them when given the explicit
`--deprecated` flag.

**Consequences**:

- `skills/` now contains a single subdirectory, `deprecated/`. The relative
  resolution (`parent³ = skills/deprecated`) is preserved because `_shared` moved
  together, so no skill had to change its imports.
- The test suite and `scripts/chat.py` point at `skills/deprecated/`
  (`tests/conftest.py`, `scripts/chat.py`).
- `install.sh` gained the `--deprecated` flag and a no-op default guard; the
  smoke test was split to assert both the no-op default and the opt-in listing.
- The skills are kept for historical reference; they are no longer an active
  pipeline. See `.context/docs/01-inception/vision-and-scope.md`.

---

## ADR-0008 — New active family: RUP skills under `skills/rup/`

**Date**: 2026-10-04 · **Status**: Accepted — layout (`skills/rup/`) amended by ADR-0010

**Context**: With the `cp-*` family retired (ADR-0007), the repository needed an
active skill family. The specification `~/Downloads/especificacao_agentes_rup.md`
defines a complete RUP agent team, strictly grounded in Kruchten's *The Rational
Unified Process: An Introduction* (3rd ed.): 9 disciplines, 1 orchestrator
(`RUP-Orchestrator`, base role Project Manager) and 20 specialized agents.

**Decision**: Create the **RUP family** under `skills/rup/` as the active family,
one skill per discipline (9 skills total):

- `rup-orchestrator` (governance + dispatcher)
- 8 discipline skills: `rup-environment`, `rup-business-modeling`,
  `rup-requirements`, `rup-analysis-design`, `rup-implementation`, `rup-test`,
  `rup-ccm`, `rup-deployment`.

Each skill follows the repository convention: `SKILL.md` + `scripts/run.py`
(self-contained CrewAI crew, agents embedded inline) + `references/` (agent →
artifact mapping, or the lifecycle for the orchestrator). The orchestrator
dispatches a discipline by running its `scripts/run.py` via `subprocess`
(same communication pattern as the deprecated orchestrator, ADR-0004).

**Consequences**:

- `install.sh` now installs the **active `rup` family by default**; the
  deprecated `cp-*` family requires `--deprecated` (both can be combined).
- `_shared/llm.py` is duplicated into `skills/rup/_shared/` (it is not a skill
  and is imported by every skill via the relative path
  `.../scripts/run.py → parent³ = skills/rup/`), keeping the two families
  independently installable.
- The test suite gained `tests/test_rup_smoke.py` (help/dry-run/exit codes,
  orchestrator registry == discipline skills); `tests/conftest.py` exposes
  `RUP_SKILLS_DIR`, `rup_skill_names()`, `rup_skill_script()`.
- Shared CLI across the family: `run.py "<briefing>" [--phase P] [--input F]
  [--output F] [--dry-run]`, plus `--discipline`/`--auto`/`--list` on the
  orchestrator. Provider-agnostic; exit codes 0/1/2/3 as the rest of the repo.
- Provenance: generated from the RUP specification; the family README and each
  `references/agents.md` record the discipline → agent → artifact mapping.

---

## ADR-0009 — Software Sizing & Effort Estimation (Use Case Points) in the orchestrator

**Date**: 2026-10-04 · **Status**: Accepted

**Context**: The RUP specification was updated to add, under the
`RUP-Orchestrator`'s strict responsibility, the artifact **Software Sizing &
Effort Estimation**: Function Point Analysis (FPA / IFPUG and NESMA), **Use Case
Points** (UCP: UAW/UUCW/UUCP, TCF/EF), and parametric estimates (COCOMO II,
SLOC/KLOC). The artifact feeds the Measurement Plan/Database and the Iteration
Plan, and matures across phases: preliminary/indicative in Inception (§3.1) and
baselined in Elaboration (§3.2).

**Decision**: Implement the **Use Case Points** calculation as a deterministic,
pure-Python function in `rup-orchestrator/scripts/run.py` (`compute_ucp`),
exposed through the CLI so it runs with **no LLM and no crewai**:

- `--estimate [--sizing <file>] [--json]` — compute UCP from a JSON sizing model
  (actors, use cases, TCF/EF factors, productivity h).
- `--sizing-template` — print an empty sizing model to fill in.
- `--list` was moved before `require_crewai()` so these deterministic commands
  never need the library or a credential.

The LLM-produced artifacts (FPA, COCOMO II/SLOC) remain part of the governance
Task; UCP is computed exactly in code because it is a deterministic formula.

**Consequences**:

- The neutral convention: **empty TCF/EF maps mean exactly neutral** (TCF = EF =
  1.0), and missing individual factors default to their mid-point (T = 2, F = 3).
- New reference `rup-orchestrator/references/sizing-estimation.md` documents the
  formulas, the 13 TCF and 8 EF factors, and a worked example
  (UUCP=185 → UCP=185 → 3700 h @ 20 h/UCP).
- Tests added in `tests/test_rup_smoke.py`: hand-calculated UCP match, neutral
  empty-factor behavior, and CLI `--estimate`/`--sizing-template` without an LLM.
- SKILL/docs updated (orchestrator SKILL.md, `skills/rup/README.md`,
  `docs/SKILLS.md`, `docs/ARCHITECTURE.md`).

---

## ADR-0010 — `cp-*` family removed; RUP skills flattened into `skills/`

**Date**: 2026-11-03 · **Status**: Accepted

**Context**: After ADR-0007/0008 the repository kept two families: the retired
`cp-*` skills under `skills/deprecated/` and the active RUP skills under
`skills/rup/`, each with its own copy of `_shared/`. The deprecated family was
dead weight — tests, `chat.py`, CI and docs still revolved around it — and the
extra `rup/` level only existed to separate the two. A review of the RUP family
also found defects: `--auto` wrote every discipline to the same `--output` (only
the last survived) and passed only the original briefing (no traceability
between disciplines); the governance prompt told the agent to use `compute_ucp`
without giving it any way to call it; `--dry-run` required crewai; `install.sh`
listed skills with GNU-only `find -printf` (nothing on macOS); installed skills
could not find `_shared` in Hermes' `skills/<category>/` layout; CI only ran on
pushes to `master` (the branch is `main`).

**Decision**:

- Delete `skills/deprecated/` (all `cp-*` skills and their `_shared`). They stay
  in the git history up to commit `6490694`.
- Move `skills/rup/*` to `skills/` (`skills/rup-*`, `skills/_shared/`,
  `skills/README.md`). `install.sh` installs every `skills/*` dir that has a
  `SKILL.md`; the `--deprecated` flag is gone.
- Each `run.py` looks for `_shared/` next to the skill and one level up, so the
  same copy works in the repo, in Claude Code (flat) and in Hermes (category).
- `--auto` chains the disciplines: each receives the briefing plus the earlier
  artifacts (`--input`, capped at 12 000 chars each), writes its own file
  (`<stem>.NN-<key>.md`) and the run stops at the first failure.
- The governance agent gets the `use_case_points_calculator` CrewAI tool
  (wrapping `compute_ucp`, with input validation); the task orders it to call
  the tool instead of computing by hand.
- `--dry-run` works without crewai (lists the planned agents); unreadable
  `--input` and invalid sizing models exit 1; `--output` creates parent dirs.
- CI triggers on `main`; `chat.py` targets the `rup-*` skills.

**Consequences**:

- The suite dropped the `cp-*` tests (contract `invoke`, quality gate, internal
  units, kanban flow) and gained coverage for the items above: 108 tests, no
  credentials. `tests/test_rup_smoke.py` became `tests/test_smoke.py`;
  `conftest.SKILLS_DIR` is `skills/`.
- The `.context/kanban/` flow is manual — the `cp-agile` daemon no longer exists.
- Writing the RUP artifacts into a target project's `.context/` was left open
  here and decided in ADR-0011.

---

## ADR-0011 — RUP artifacts are always persisted into `.context/`

**Date**: 2026-11-03 · **Status**: Accepted — recording mechanics amended by ADR-0012 (`--record`; no crew, no `--output`)

**Context**: The `rup-*` skills only printed their result and, optionally,
wrote it to `--output`. The RUP artifacts (Vision, SRS, SAD, Test Plan, Work
Orders, sizing…) therefore never became part of the project's source of truth,
`.context/` (ADR-0001), unless someone copied them by hand (INIT-02). The owner
decided persistence must be **mandatory**, not an opt-in flag.

**Decision**:

- Every real run of every `rup-*` skill writes its artifact to
  `.context/docs/<NN-phase>/rup-<skill>.md` — the phase folders already used by
  `.context/docs/` — and appends a row to `.context/tracking/rup-log.md`.
  `--estimate` writes `rup-orchestrator-sizing.md`. `--output` became an extra copy.
- **Naming**: the `rup-` prefix separates generated artifacts from the curated
  docs (`requirements.md`, `architecture.md`, …), which are never overwritten.
- **Policy**: regenerate the file per run and phase, with a provenance
  frontmatter (skill, discipline, phase, milestone, timestamp) and a briefing
  excerpt; history lives in git, the log keeps every write.
- **Which `.context/`**: `--context-dir` > `RUP_CONTEXT_DIR` > nearest
  `.context/` walking up from cwd, stopping at the git root (never escapes the
  repository) > `<git root or cwd>/.context`, created on first write. The
  orchestrator resolves it once and passes `--context-dir` to each child,
  because children run with cwd = the skills root.
- **Fail before paying**: writability is checked before `kickoff()`; failure
  exits with the new code **4** and no LLM call is made.
- `--auto` chains through `.context/`: each discipline receives the body (after
  `## Artifacts`) of the earlier disciplines' `.context/` files.
- Single implementation in `skills/_shared/context.py` (stdlib only).

**Consequences**:

- Running a skill always changes the project's working tree (new/updated
  `rup-*.md` + log). Commit them like any other context change.
- `--dry-run`, `--help`, `--list` and `--sizing-template` write nothing.
- Tests: a fake `crewai` (`tests/fakes/crewai/`) lets the suite run every skill
  end to end without an LLM; `clean_env` points `RUP_CONTEXT_DIR` to a temp dir
  and a guard test fails if anything lands in this repository's `.context/`.
  Suite: 138 passed.

---

## ADR-0012 — The host agent is the LLM; CrewAI, `llm.py`, proxy and chat removed

**Date**: 2026-11-03 · **Status**: Accepted

**Context**: The RUP skills ran CrewAI crews that needed their own LLM. The
agent invoking a skill (Claude Code, Hermes) does not pass its model or
credentials to subprocesses, so the crews had two options: an API key resolved
by `_shared/llm.py` (paid separately; with only `ANTHROPIC_API_KEY` set it still
picked the Gemini default model and failed), or `scripts/claude_proxy.py`
(`claude -p` per call: dropped the assistant turns CrewAI's loop relies on,
ignored `tools` — so the UCP tool could not be called — slow and quota-hungry).
Either way it was a **second** LLM, without the conversation context the agent
already had.

**Decision**: The agent running the skill is the only LLM. The skills became
deterministic, standard-library programs with a two-step protocol:

1. **Work packet** — `run.py "<briefing>" --phase P` prints the roles (goal,
   perspective, mission), the exact required artifacts, RUP rules, the briefing,
   the earlier artifacts recorded in `.context/` (governance + earlier
   disciplines of the phase) and the exact `--record` command.
2. **Record** — `run.py --record FILE|- --phase P` checks that every required
   artifact has a `## <Artifact>` section (else lists them, writes nothing,
   exit 1) and writes `.context/` (ADR-0011).

- Each discipline's `run.py` is now its `SPEC` (roles/missions/artifacts as
  data, extracted verbatim from the former crews) + `_shared/discipline.py`.
- `_shared/rup.py` is the single registry (phases, ordered disciplines, exits).
- Orchestrator: governance packet (with the exact `--sizing-template` /
  `--estimate` commands — UCP is never computed by the model), `--discipline`
  (that skill's packet), `--auto` (iteration protocol, in order), `--status`.
- **Removed**: `crewai` dependency, `_shared/llm.py`, `scripts/claude_proxy.py`
  (and its tests), `scripts/chat.py`, `.env.example`, `--dry-run`, `--output`,
  exit codes 2 and 3.

**Consequences**:

- Same model and context as the conversation; no key, proxy or extra cost;
  real tool use by the host (it runs `--estimate` itself).
- No runtime dependency (tests run the skills with `python -S`); suite from ~50 s
  to ~3 s; the fake crewai is gone — E2E tests record fixed documents.
- The skills can no longer run unattended without an agent (CI, cron): the
  artifacts are written by whoever runs the protocol.
- `--auto` no longer executes anything: it prints the protocol; the agent runs
  the steps in order (each packet embeds the earlier steps' artifacts).
- Security surface shrank: no socket, no credential read (SEC-02 closed).

---

## ADR-0013 — Execution skills, authorization gate, cards and roadmap in `.context/`

**Date**: 2026-11-03 · **Status**: Accepted — amends ADR-0011 (silent creation of `.context/`); extends ADR-0012 (same protocol, host agent is the LLM)

**Context**: The owner ran the whole development cycle (discovery, planning,
TDD, debugging, review, git hygiene) with the *superpowers* plugin. Its
documentation is hard to follow and it writes outside `.context/`
(`docs/superpowers/...`). The owner wants the state of the work readable in
`.context/` (epics, stories, tasks, a roadmap, cards that move between columns)
and tests that prove something. Separately, ADR-0011 created `.context/` and
wrote into it silently, which is unsafe in projects that already have
documentation (`.specs`, `.doc`, `docs/`, a non-standard `.context/`).
Design: `INIT-03-rup-execution-skills-design.md` (approach B: keep the 9
document skills, add focused execution skills).

**Decision**:

- **Authorization gate (amends ADR-0011).** A `.context/` is authorized when it
  holds the marker `.context/.rup-standard` (version, who, when). Every writing
  command of every skill checks it in `_shared/context.py`; without it nothing
  is written and the skill exits with the new code **5**, printing what was
  found, what would change and "ask the user; on approval run
  `rup-context --init`". Read-only packets still work, with a warning. Any
  `.context/` without the marker counts as non-standard, including this
  repository's own: one authorized `--init` per project.
- **`rup-context`**: `--status` (read-only), `--init --authorized-by "<who>"`
  (adds missing folders and skeleton files, the marker, and a RUP pointer block
  in `CLAUDE.md`/`AGENT.md`; never overwrites or deletes), `--import` /
  `--record-import` (existing docs are appended in `<!-- rup-import -->` blocks
  or create missing files; originals untouched).
- **Six execution skills** replace the plugin: `rup-context`, `rup-discover`
  (conversation, records `rup-discover.md`, embedded first in later packets),
  `rup-backlog` (cards, moves, roadmap, views), `rup-build` (TDD start/finish),
  `rup-debug` (bug cards, root cause before fix), `rup-review` (checklist and
  verdict). They reuse the packet -> document -> record protocol or plain
  state-changing commands. The 9 document skills are unchanged except for the
  marker check (shared code), `rup-discover.md` in `prior_artifacts()` and one
  governance instruction (allocate epics to iterations with `rup-backlog`).
- **Cards**: `EP-NNN`, `ST-NNN`, `TK-NNN`, `BUG-NNN`, IDs assigned by the skill,
  one file per card in `.context/kanban/<column>/<ID>.md`, frontmatter + fixed
  sections validated on creation, `## History` always last. Acceptance criteria
  get stable IDs `ST-NNN/AC-n`; a task's `## Covers` references them; stories
  and epics roll up automatically. Derivation from `rup-requirements` only adds
  cards.
- **Roadmap**: `.context/roadmap/R<n>.md` (releases) and `R<n>-I<m>.md`
  (iterations, with a RUP phase); epics are planned into iterations. Generated
  views `docs/06-roadmap.md` and `docs/06-board.md` are rewritten after every
  change and never hand-edited; the curated `06-kanban.md` is left alone.
- **Declaration-based moves**: `--move ID COLUMN --reason` is enough, any move
  is legal, a skipped column only warns in History. No proof is required.
- **Test-value checks** (`rup-build --finish`): the tests listed in the delivery
  must exist, reference a criterion of the parent story (or the bug ID), cover
  every `Covers` criterion, assert something non-constant, call project code and
  carry red evidence. Python is analysed with `ast`, JS/TS by pattern, other
  languages by name only. A failure records nothing (exit 1).
- **No git, no test runs in the skills.** Packets tell the agent which branch
  and commits to make; the card records the branch.
- **Triggering** replaces the superpowers session hook: the pointer block added
  by `--init`, no hook installed (works in Claude Code and Hermes).

**Consequences**:

- Exit code 5 joins 0/1/4. Every project, including this repository, needs one
  authorized `rup-context --init` before skills write again.
- 15 skills (9 document + 6 execution) plus `_shared` (adds `consent.py`,
  `frontmatter.py`, `cards.py`, `roadmap.py`, `testcheck*.py`); still stdlib
  only and tested with `python -S`. Suite: 268 passed.
- Old card schema (`TASK-NNN`, `task|bug|tech-debt|initiative`) is superseded;
  existing cards are not migrated automatically.
- Test checks are a brake on declared tests, not proof that they ran or pass.
- Uninstalling the superpowers plugin remains the owner's call.

---

## ADR-0014 — RUP skills renamed from `rup-*` to `cp-*`

**Date**: 2026-11-03 · **Status**: Accepted

**Context**: The owner asked for every skill to use the `cp-` prefix (Core
Product) instead of `rup-`. The prefix was already used by the legacy Software
Factory family removed in ADR-0010; those skills only exist in the git history,
so the names are free again.

**Decision**: Rename all 15 skills (`skills/rup-<name>` → `skills/cp-<name>`,
`git mv`) and every reference to their names: `SKILL.md` frontmatter, the
registry in `_shared/rup.py`, generated artifact names
(`.context/docs/<NN-phase>/cp-<skill>.md`, `cp-orchestrator-sizing.md`),
derivation sources (`cp-requirements#<heading>`), the pointer note, docs and
tests. Internal identifiers that are not skill names keep their names: the
marker `.context/.rup-standard`, the log `tracking/rup-log.md`, the
`<!-- rup-import -->` / `<!-- rup-skills:… -->` markers, `RUP_CONTEXT_DIR`,
`RUP_SKILLS_PYTHON` and the module `_shared/rup.py` (they name the RUP method,
not a skill). Historical records (ADR-0001…0013, `inbox/processed/`,
`translation-map.md`) are not rewritten.

**Consequences**:

- Agents must invoke `cp-orchestrator`, `cp-context`, `cp-backlog`, etc.;
  reinstall with `./scripts/install.sh` (old `rup-*` installed copies, if any,
  must be removed by hand — `install.sh` never deletes other skills).
- Artifacts recorded before the rename (`rup-<skill>.md`) are not migrated.
- Older ADRs mention `cp-*` meaning the legacy Software Factory; from ADR-0014
  on, `cp-*` means the RUP skills.

---

## ADR-0015 — Root `docs/` removed; `.context/` is the only documentation

**Date**: 2026-11-03 · **Status**: Accepted

**Context**: The repository kept two documentation trees: `.context/` (source
of truth for agents, ADR-0001) and a root `docs/` (`ARCHITECTURE.md`,
`INSTALLATION.md`, `SKILLS.md`) as a human-facing presentation copy. Every
change had to be written twice, and the copies drifted.

**Decision**: Delete the root `docs/`. `.context/` is the only documentation
of the project; the human entry points are `README.md` (overview, install,
tests) and `skills/README.md` + each `SKILL.md` (catalog). The content of the
removed files already lived in `.context/docs/02-elaboration/architecture.md`,
`.context/docs/04-transition/devops-infra.md` and the skill READMEs.

**Consequences**: Links now point into `.context/docs/`. `cp-context --status`
no longer reports `docs` as another documentation directory in this repository.
The removed files remain in the git history.

---

## ADR-0016 — cp-test measures the value of the tests (mutation testing)

**Date**: 2026-11-04 · **Status**: Accepted

**Context**: In a real project (Django + DRF, 577 tests), the cp-test packet asked
for the RUP test artifacts but never for measured numbers, and had no way to
answer "are our tests worth anything?". Line coverage was 96%; a mutation run
done by hand outside the skills scored 76%, with whole modules under 50%, and
an independent review found 12 real defects with the suite green. The scripts
were improvised (`MELHORIAS-cp-testes.md`).

**Decision**:

- The cp-test packet demands measured evidence (command, SHA, duration, result
  for every execution) and a new Test Manager artifact, **Test Value
  Assessment**. It embeds `.context/tests/{baseline,static-audit}.md` and
  `tests/mutation/{report,triage}.md` when they exist.
- `cp-test --audit` prints the protocol A0–A8 (profile, baseline, inventory,
  static audit, module choice, mutation, triage, action, record).
- Deterministic tools in `_shared/mutation.py` and `_shared/testaudit.py`
  (stdlib): Python AST mutants; a parallel, resumable runner in disposable copies
  of the project; per-module report; triage table checked against fixed rules
  (equivalent / real gap / dead code / out of scope, each with a reason; real gap
  → card; dead code → CR).
- **Exception to "the skills never run the project's tests"**: `cp-test --mutate`
  runs the suite command the agent wrote in `.context/tests/profile.json`, only in
  copies (the original is never written). Git is still never run: the SHA is read
  from `.git`. The run fingerprints every non-test file and refuses to continue
  if the code under test changed (test files may change: that is how a gap is
  closed, re-running the survivors).
- cp-build asks for mutation of the changed lines (`## Mutation` in the
  delivery; its absence is a warning, not a rejection); cp-review shows it and
  recommends an adversarial review; cp-debug requires the fix's mutants to die;
  the orchestrator routes test-value demands to `--audit` and adds the mutation
  score to the Measurement Plan.

**Consequences**: Mutation can take hours: `--budget` and resume, `--mutation-status`.
Non-Python projects use their ecosystem tool (Stryker, PIT, go-mutesting,
cargo-mutants) with the same protocol and JSONL format. The `## Mutation`
warning in cp-build can become a gate later. Items P1, P2, P3 and P5 of the
source document (record overwrites a phase, commit hint, `--init` summary,
estimate × actual) are not part of this decision.

## ADR-0017 — cp-orchestrator is the front door: the agent routes, the user never names a skill

**Date**: 2026-11-04 · **Status**: Accepted

**Context**: The team guide showed that a user had to know and call each skill
by name (`cp-discover` for discovery, `cp-requirements` for requirements, …).
The orchestrator only knew governance and the 8 disciplines; it did not know
the execution skills (discover, backlog, build, debug, review, test audit) and
did not route a plain request.

**Decision**:
- `cp-orchestrator --route "<request>"` prints a read-only routing packet: the
  request, the project state read from `.context/` (authorization, discovery,
  requirements, governance, board per column, open bugs), a suggested next step,
  every route with its exact command, the standard chains and the gates.
- Classification stays with the agent (ADR-0012): no keyword matching in code.
  The code only reads state and suggests, in this order: authorize → review →
  finish what is in 3-doing → open bugs → discover → requirements → derive the
  backlog → build what is in 2-todo → plan the backlog → ask the user.
- The agent runs the chain itself and stops only at the gates: authorizing
  `.context/`, the discovery conversation, confirming derived cards, a real
  ambiguity (one question), destructive or outward-facing actions. It never
  answers "call cp-xxx".
- The orchestrator SKILL.md description says it is the front door for any
  project request; the pointer note in CLAUDE.md / AGENT.md starts with the
  `--route` line, and `cp-context --init` refreshes an outdated pointer block
  between its markers (text outside the markers is never touched).

**Consequences**: The other skills keep working when called directly. Projects
initialized before this decision get the new pointer note by running
`cp-context --init` again (it only adds what is missing, plus the refresh).

---

## ADR-0018 — the audit owes a verdict for every module it discovered (audit closure)

**Date**: 2026-11-16 · **Status**: Accepted

**Context**: ADR-0016 gave cp-test a mutation score per module, and A6 triage
forces a verdict for every survivor. What stayed silent is the surface the audit
never touched: a report saying "mutation score 87%" over three modules reads as
"the tests are fine" while forty modules were never mutated. That is the same
failure mode ADR-0016 fixed for line coverage, one level up — and the most
dangerous default a Test Value Assessment can have, because a clean-looking
report implies the rest was checked. The pattern was proven in a sibling codebase
(Claude-BugHunter, `engine/closure.py`): a hard closure gate where a discovered
`(host, class)` pair owes a verdict, `blocked` is not covered, and the caveats in
the report are generated from the ledger instead of being written by hand.

**Decision**:

- `cp-test --audit-closure` (step A7, between triage and action) builds the
  ledger of the audit's own coverage: every source module in the declared surface
  — `profile.source_extensions` (default `[".py"]`), minus test files, minus
  `copy_ignore` trees, minus the new `profile.audit_exclude` globs — gets exactly
  one verdict: `audited` (a mutant was graded), `waived` (explicit, with reason),
  `blocked` (mutants ran, none was graded: all `error<N>`/`invalid`) or
  `never_audited`.
- The gate is hard: while any module is `blocked` or `never_audited` the command
  exits `1` and writes `.context/tests/closure.md` with a "Not audited — do not
  read as passing" section generated from the ledger.
- The escape hatch is explicit and reasoned: `cp-test --waive <path|glob>
  --reason "…"` records the decision in `.context/tests/closure-waivers.json`.
  A reason under 12 characters is rejected. A waiver is a decision that ships in
  the report, not a silent omission.
- `closure.md` joins the evidence files the packet embeds, and the packet's
  instructions require the Test Value Assessment to state the audit's own
  coverage: a score over a subset is never a statement about the code it did not
  touch.
- Pure standard library (`_shared/auditclosure.py`, functions over
  `results.jsonl` + the waivers file), testable without running a mutant.
- Fixed along the way: `--profile-template` crashed (`TypeError` on `Path(None)`)
  because the early return came after the project-root resolution, even though
  A0 of the protocol points at it.

**Consequences**: An audit that covers a subset now says so, and the Test Value
Assessment cannot look cleaner than the work behind it. Projects with large
surfaces will see `--audit-closure` fail until they either mutate the modules or
waive them with a reason — that is the point, and the waiver file makes the
trade-off auditable. The surface is declared in the profile, so non-Python
projects declare their extensions instead of the module guessing.


---

## ADR-0019 — the skills learn from superpowers: trigger-first descriptions, a task brief, the verification gate and two verdicts

**Date**: 2026-11-16 · **Status**: Accepted

**Context**: `obra/superpowers` (v7.0.2) was evaluated against the `cp-*` family
to see what is worth importing. It is the opposite architecture — prompt-only, no
state, no deterministic tooling — so most of it does not fit: we already have the
persistence (`.context/`), the gates and the measurement (mutation, closure) it
lacks. But three of its disciplines are stronger than ours, and they were measured
there rather than asserted:

- the **`description` is the only text a harness always shows**, so it must state
  when to use the skill and never summarize its workflow (an agent that reads the
  summary follows the summary instead of opening the skill);
- a **task brief** with exact interfaces, verbatim constraints and a review focus
  is what lets a task be executed (or dispatched) without the whole conversation;
- **evidence before claims** (verification-before-completion) and **two separate
  verdicts** (spec compliance vs code quality) with a review package handed to the
  reviewer as a file, not as a session.

**Decision**:

- Every `SKILL.md` description opens with the trigger (`Use when …`), stays under
  400 characters and says nothing about the workflow; `cp-orchestrator`'s drops
  from 775 to 327 characters. `tests/test_skill_contract.py` enforces the trigger,
  the length and the 20 KB compaction budget (Claude Code truncates a re-attached
  skill past 20,000 characters).
- `cp-discover` gains the conversation ritual it was missing
  (`references/brainstorming.md`): look before asking, echo the request, lay out
  the approaches **before** writing, play back in 200-300 word chunks, size the
  work, and do not build before approval.
- A card may carry `## Interfaces`, `## Constraints` and `## Review focus`
  (`cp-backlog` `references/cards.md`). They are the task brief: optional, never
  invented by the skill, printed by `cp-build --start` and checked by `cp-review`.
- A delivery now needs `## Verification` — `Command:`, `Result:` and `Commit:` of
  the green run — on top of the red evidence (ADR-0016). `cp-build --finish`
  rejects it without those three lines, and `## Rulings` records every deviation
  as `what — why — what it costs`. `Commit:` accepts `none — <why>` when the
  project is not a git repository: the first behavioural run showed the gate
  demanding a SHA that cannot exist (skill-testing.md).
- `cp-review` records **two** verdicts: `## Spec` (`pass`/`gap`) and `## Quality`
  (`approved`/`changes`). `approved` requires both; a thing the reviewer could not
  check is a `- Cannot verify:` finding, never a pass. `--package ID` writes
  `.context/reviews/<ID>.md` — the file the reviewer reads — and the merge step
  now requires the full suite green **on the merged result**.
- `cp-debug` gets the four phases and boundary instrumentation
  (`references/debugging.md`), and `## Root cause` must carry an `Evidence:` line;
  `--diagnose` rejects the document without it.
- `cp-build --status [ID]` answers "where was I" from the cards (delivery,
  verification, mutation, last history line) — the resume map that survives a
  compaction.
- `cp-build/references/dispatch.md` documents handing a card to a subagent (Claude
  Code's Task, Hermes' `delegate_task`): five-part dispatch, no nested reviewers,
  verify the report instead of trusting it.
- Skill changes are tested as behaviour, not only as contracts:
  `docs/04-transition/skill-testing.md` (RED baseline without the change, minimal
  rule, close the loopholes, match the form to the failure).

**Consequences**: Two of the three new gates (verification, spec+quality) will
reject work that used to pass — that is the point, and the messages say what is
missing. Existing deliveries and reviews in `.context/` keep their old shape:
gates apply to what is written after this decision. Not imported: the
SessionStart hook (our install + pointer note covers it, and a bash hook per
harness is a maintenance cost we are not paying), the "your human partner" voice,
and the 15 process skills that would duplicate `cp-discover`, `cp-backlog`,
`cp-build` and `cp-review`.


---

## ADR-0020 — cp-operation-pentest: the operation family begins with a white-box code security audit

**Date**: 2026-11-19 · **Status**: Accepted

**Context**: The cp-* skills stop at delivery (Inception→Transition). The product needs
a factory that continues into operation/sustainment (monitoring, maintenance, infra,
security). Separately, the sibling `Claude-BugHunter` repo (Sachin Sharma, MIT + CC-BY-4.0)
holds strong vulnerability-detection knowledge (58 `hunt-*` skills, the 7-Question Gate,
evidence hygiene, a coverage-closure engine). Only its closure gate had been mined so far
(ADR-0018). The team's security need is defensive and white-box: find holes in our *own*
polyglot code, not attack third parties.

**Decision**: Start a `cp-operation-*` family; its first member is `cp-operation-pentest`,
v1 = source-code security audit, mirroring `cp-test --audit`:

- `run.py` prints a work packet (vulnerability classes + `references/` + the discovered
  source surface + the assessment format); the agent (the LLM) audits the source and writes
  one assessment document; `--record` validates it, opens one `BUG-NNN` per confirmed finding
  (deduped; a "cannot verify"/killed verdict opens none), and closes the coverage ledger.
- Coverage is tracked per `(module × vulnerability-class)` pair, cumulative across `--record`
  runs; the gate exits 1 while any pair is never audited and not waived
  (`.context/operation/pentest/closure.md`). `--waive PATH|GLOB --reason "…"` is the reasoned
  escape hatch. Modelled on BugHunter's `engine/closure.py` (host × class), like ADR-0018.
- "Audited" comes from the agent's declared `## Coverage` (there are no mutants), cross-checked
  against the walked surface. Same trust model as the rest of cp-*.
- The surface is polyglot: `cp-operation-pentest/profile.json` declares `source_extensions`
  (`.py .js .ts .tsx .java .kt` …) so the gate sees the whole codebase, not just `.py`.
- The 11 class `references/*.md`, `triage.md` (7-Question Gate) and `evidence.md` are condensed
  from and credited to Claude-BugHunter in `NOTICE` (no verbatim redistribution).
- `cp-orchestrator` routes to it via a `pentest` route + a security chain in `_shared/router.py`;
  the family is registered for routing so future members (`cp-operation-monitor`, …) slot in.
- Confirmed findings become BUG cards (kanban, phase-independent), so the **5th "Operation"
  lifecycle phase is deferred** until an operation skill needs a phase-doc artifact.
- No label field added to `cards.py` in v1: security metadata goes in the BUG body + a
  `[security]` title prefix.

Not in v1 (deferred): the `--infra URL` mode (running-service/DAST audit, reusing BugHunter's
`scope.py`); the rest of the BugHunter engine (`agent.py`/`engine.py`) stays out — it dispatches
models (ADR-0012 forbids it).

**Consequences**: Security review becomes a routed, defensive, white-box step that feeds the
existing pipeline instead of a side report. A clean finding list can no longer hide unaudited
code. The operation family has a pattern the next members follow. Pure stdlib, `python -S`.


---

## ADR-0021 — cp-operation-pentest --infra: a map-only, deterministic surface map

**Date**: 2026-11-19 · **Status**: Accepted (extends ADR-0020)

**Context**: ADR-0020 shipped the code-audit mode and deferred the running-infra mode. The
team wants to audit its own running services too, defensively. BugHunter's engine maps a
target deterministically (recon → arsenal map, $0, no agents) and only probes under an
opt-in `--hunt`. Our repo is stdlib and offline-testable, so a crawler (gau/katana/httpx)
does not belong in a skill.

**Decision**: `cp-operation-pentest --infra SCOPE.json` is **map-only and deterministic**:

- Scope is a JSON file (`name`, `in_scope`, `out_of_scope`, `seeds`, `endpoints`, optional
  `openapi`), enforced by `_shared/scope.py` — an allowlist with **deny-wins** and
  **default-deny** (exact host, `*.wildcard`, CIDR). Adapted from BugHunter's `engine/scope.py`.
- The surface is **declared, not crawled**: endpoints come from the scope file's `endpoints`
  or a parsed OpenAPI file. No network, no probing, nothing touched — safe by construction,
  and testable offline.
- Each in-scope endpoint is mapped to the vulnerability classes worth auditing via a
  path/param-name heuristic (`pentest.infer_classes`, always non-empty); out-of-scope
  endpoints are listed and not mapped. The map is a hint for the auditor, never a limit.
- Findings are recorded exactly as in the code mode (`--record` → one BUG per confirmed
  finding). Active probing (an opt-in `--hunt`, curl-first, read-only) and endpoint-level
  coverage are a deferred future mode; the rest of BugHunter's engine (agent dispatch) stays
  out (ADR-0012).

**Consequences**: The team can point the skill at a scope file and get a scoped, safe map of
which checks apply where, feeding the same pipeline. `_shared/scope.py` is now available to any
cp-operation-* member. No crawler dependency; still pure stdlib, `python -S`.


---

## ADR-0022 — cp-ui: design system before code, UI audit after code

**Date**: 2026-11-19 · **Status**: Accepted (second exception to "skills never run the project's commands"; the first is ADR-0016)

**Context**: Products built through the cp-* pipeline come out **generic** (no visual identity
is ever decided; the agent falls back to the same defaults per screen) and **full of UI bugs**
(nothing in the pipeline looks at the interface: low contrast, no focus ring, horizontal
scroll at 360 px, missing states reach `7-done`). UI exists only as a role inside
`cp-analysis-design`. The sibling repo `ui-ux-pro-max-skill` (UUPM, MIT, NextLevelBuilder)
has curated styles, palettes, font pairings, UX rules and a Playwright audit worth mining.
Design: `inbox/processed/cp-ui-design.md`.

**Decision**: Approach A — one new skill, `cp-ui`, with two moments, plus small hooks.

- **Four operator decisions.** (1) Each product's identity is chosen by the skill operator,
  never by the skill: `--design-system` proposes 2-3 distinct accessible directions with an
  HTML preview each, a person picks/mixes/edits, and `--record` requires `--chosen-by` and a
  filled `## Decision`; replacing needs `--force --reason`. (2) Playwright is optional: the
  audit works without it and says so. (3) Findings do not block: each confirmed finding is a
  `BUG-NNN` (grouped one per rule x file, deduped against open BUGs; a finding after the BUG
  reached `7-done` opens a new one) and the delivering card moves on. (4) For BUGs opened by
  cp-ui the fix evidence is a re-check, `cp-ui --audit --verify BUG-NNN`, accepted by
  `cp-build --finish` instead of a regression test (cards carry `source: cp-ui`). Order: `cp-build --start` → `cp-debug --diagnose` (Root cause
  with evidence) → fix → `cp-ui --audit --verify` → `cp-build --finish`.
- **Audit in three layers with an honest header** (static / visual / checklist): static regex
  candidates the agent must confirm or dismiss; the product's optional visual audit; an
  evidence checklist where `not-verified` stays visible. `0 files` or an unanswered item is
  never reported as "clean".
- **UUPM v2.15.0 (2de1134) vendored verbatim** in `skills/cp-ui/vendor/uupm/` with its
  `LICENSE` and a `NOTICE` entry, loaded in-process, offline, `python -S`; our direction
  composer, `_shared/uikit.py` (MASTER.md parse/validate/tokens) and `_shared/uicheck.py`
  (static checks, visual, verify) sit around it. `tokens.json` is derived from MASTER.md.
  `templates/ui-audit.mjs` is adapted from UUPM's `design-audit.mjs`.
- **Hooks**: `cp-build` packet gains a UI section (tokens, top rules, or a warning when no
  design system exists); `cp-review` and `cp-analysis-design` point to the audit / the design
  system; `cp-orchestrator` has `ui-design` and `ui-audit` routes.

Rulings made while implementing (they changed the design):

- **The visual audit runs only with explicit `--visual`.** A cloned repo's
  `.context/ui/profile.json` must never execute on a plain `--audit` (security). Without the
  flag the status is `skipped (--visual not given)`. The report path is confined to the
  project root; the run is persisted to `.context/ui/visual-last.json` and `--record` never
  re-runs it; `ran` is only claimed from that file for a matching scope.
- **Verify cannot pass vacuously.** A deleted, renamed, excluded, ignored or non-UI file, a
  missing design system for `raw-color`, a viewport the report never exercised, or checklist
  evidence that is not an existing file inside the project is a `fail`, not a pass.
- **UTC-strict timestamps.** Times are UTC with offset; a verify record counts only if
  strictly later than `cp-build --start` (`ui_verify_after`), for the same BUG and rule.
- **Dismissals made after `--start` are ignored by verify**, so a BUG cannot be "fixed" by
  dismissing its candidate; `--finish` says why a verify was rejected.
- **A confirmed static finding must match a scanner candidate** at `--record` (by line or by
  snippet in the evidence); what the scanner cannot see is filed as `checklist:<id>`.
- Candidates the agent leaves unaddressed are listed as not verified and counted in the header.

**Second command-running exception.** `cp-ui --audit --visual` (and `--verify --visual`) runs
the single command declared as `visual_audit.command` in `.context/ui/profile.json`, opt-in per
call, with a timeout (default 120 s), in the live project tree; the packet prints the exact
command and cwd first. The command only opens the URL of an app the operator already started
and writes a report; the skill never starts or stops servers. CLAUDE.md rule 6 lists it next
to `cp-test --mutate` (ADR-0016).

**Consequences**: UI identity becomes an explicit, attributed, recorded decision, and UI
quality becomes a routed, non-blocking step that feeds the existing pipeline. Playwright and
Node are optional (the visual layer reports `not configured` without them). Trust model:
verify records and dismissals are plain files, **not tamper-proof**; they stop honest mistakes
and vacuous passes, not a determined forger, so `cp-review` shows `Re-checked by cp-ui` and
reviewers read them. Static checks are heuristics; false positives are dismissed with a reason
and remembered. Deferred: a screen x rule coverage ledger, refreshing the vendored data from
upstream, native-app visual audit, measuring the effect in `eval/`.

## ADR-0023 — cp-operation-devreview: evaluate developers from the PRs they open

**Date**: 2026-12-03 · **Status**: Accepted (first skill that depends on a program outside Python: the GitHub CLI)

**Context**: The team wants feedback on each developer's work that rests on evidence, not
impression, across the organization's repositories (247 active). The signals exist in GitHub
(reverts, rushed fixes, review threads, CI) and in the repositories that use `.context/kanban`
(BUG cards whose root cause cites a PR), but nobody joins them to the author. Design:
`~/Downloads/especificacao-skill-avaliacao-devs-por-prs.md` (v0.1).

**Decision**: a new skill in the cp-operation family, `cp-operation-devreview`, delivered in two
layers that follow ADR-0012 (the skill never calls a model).

- **Scripts collect, count and write; the agent reads.** `--collect` (read-only GitHub via `gh`,
  incremental cache), `--report` (automatic metrics, scores and reports), `--sample` (a stratified
  sample without the author's name), `--record` (JSON verdicts of the deep read, validated),
  `--contest`. The spec's sub-agents become the agent running the skill; the spec's dollar ceiling
  becomes `--max-prs` and `--amostra`, because a script cannot see model cost.
- **`gh` is a declared external prerequisite**, called by `subprocess` in `_shared/ghcli.py`
  (override with `DEVREVIEW_GH`; the tests use a fake). The wrapper refuses anything that is not
  a read: an allowlist of `repo list`, `auth status` and `api`; no non-GET method, no GraphQL
  mutation, no `--input`. Nothing is ever written to GitHub. Python stays standard library only.
- **Evidence over opinion.** A score needs 5 merged PRs; without data a dimension says "sem
  evidência suficiente". Automatic scores cover Correção, Testes (capped at 4: a test being
  present is not proof it works), Escopo and Revisão. Segurança de operação and Disciplina exist
  only after the deep read. Only `confirmado` serious findings count; `plausivel` is listed as
  "a confirmar"; a developer's accepted contestation removes the finding.
- **Privacy.** Reports stay local (default `~/Downloads/avaliacao-devs-<date>/`); nothing is sent
  anywhere; secret-like text is redacted in every output; no ranking unless `--ranking`, with a
  warning; `--anonimizar` swaps names in the organization summary; the reviewer packet hides the
  author. The note is feedback input, never the only criterion for promotion, dismissal or pay.

Rulings made while implementing:

- **Rushed fix by file overlap, not line overlap** (more than 50% of the original PR's files,
  within 7 days, `fix`/`hotfix`/`BUG-` title). The collection has no per-line diff; the method
  file says so.
- **No `git blame` in the collection**: code that a PR only touched may be attributed to it; the
  reviewer prompt asks the agent to check before confirming.
- **A revert by title matches the latest merge with that title before the revert** (titles repeat).
- The spec's open questions are answered by assumption, listed in the discovery: 90 days, leadership
  sees the organization, weights 25/20/15/15/15/10, reviews done for others as context only, no Jira
  in v1.

- **Views (added 2026-12-04)**: `--views` writes one self-contained HTML page and CSVs per dev, team,
  repository and month (and their crosses). Teams come from the org's GitHub teams (`--times github`,
  read-only) or a JSON file; a person counts once, in the smallest team that has them. The month of a
  PR is its merge month, and monthly cells show counts, not scores (a month rarely has 5 PRs per dev).
- **Report page (added 2026-12-04)**: `visoes/index.html` is a template (`assets/relatorio.html`) filled with
  embedded JSON and plain inline JavaScript (no external resource): tabs, filters, sorting, pagination, CSV
  export, a detail drawer and shareable state in the URL hash. The palette is neutral (a blue accent, system font stack), with no brand of any
  organization.
- **Monthly scores**: each dev gets the automatic score of the month's merged PRs and a cumulative score up to
  the month, both with the 5-PR minimum (below it the score is empty and the PR count is shown); only the
  three automatic dimensions (Correção, Testes, Escopo), since the deep read is per PR. Also in `nota_dev_mes.csv` and in each dev report.
- **Rubric v2 (2026-12-04)**: the first rubric scored Correção by counts (3 incidents gave 1 whether the dev
  made 30 or 700 PRs) and averaged size with description in Escopo (small PRs hid missing descriptions). On
  the first real run Correção fell with volume (4.78 for 5-30 PRs, 3.67 for 300+) while the incident rate also
  fell (0.68 to 0.13 per 100 PRs). Now: scores use per-PR rates pulled toward the organization average with
  the weight of K PRs (volume is evidence, never a penalty and never a dimension); continuous scales; Escopo
  is 40% size and 60% description; Revisão has weight 0 because review is increasingly done by bots (the
  thread-resolution rate mostly measured bot threads, and rewarding manual review was not wanted), and stays as
  context. Context also shows PRs without incident and a volume confidence label. After the change the Correção
  average is flat across volume bands (4.54, 4.55, 4.54, 4.33). The two reference cases: 3 incidents and 57
  rushed fixes in 679 PRs now scores 4.0 (was 1), 16 rushed fixes in 114 PRs scores 4.3 (was 5), and Escopo
  separates 10% from 72% described PRs by about one point. `references/rubrica.md` holds the formulas.
- **Lean deep read (2026-12-07)**: the sample is 8, 12 or 20 PRs by volume with flagged PRs capped at the sample
  size (reverts and bugs first), and a reader sees only the main production files of each PR (60% of the lines, at
  most 5, plus up to 3 tests; no documents, lockfiles, generated files, migrations or JSON) through `--diff`.
  A pilot with 5 devs (40 PRs, 4 serious findings, 3 confirmed by an independent second pass) showed that the
  first deep scoring still capped everyone: any medium finding capped Correção at 4. The read now moves each
  dimension by a weighted findings-per-PR-read rate instead of a worst-finding cap, and `n/a` is allowed when a
  test does not apply (CI, Dockerfile). Accounts that look like automation are listed, not removed.
- **Monthly score consistency (2026-12-07)**: the monthly series was automatic only (Testes capped at 4, no Operação
  or Disciplina), so a dev with overall 4.33 never passed 4.02 in any month. Monthly cells now use the overall
  score's dimensions and weights: Correção and Escopo of the month minus the period's deep-read penalty, and
  Testes, Operação and Disciplina from the period's deep read (a month has too few PRs read). The cumulative score of
  the last month equals the overall score (checked for all 47 fully read devs).
- **Collection reads the repository's own list (2026-12-07)**: the first collections used GitHub's search, which
  returns at most 1000 results per query and, found while cross-checking a year of PRs downloaded earlier, also
  hides PRs (about 5% of an organization's merged and closed ones; example: a PR closed in October absent from
  `state:closed` results while `gh pr list` has it). Collection now pages `repository.pullRequests` ordered by
  `UPDATED_AT` and stops at the first PR last touched before the window (or the last collect), so it is complete
  and incremental. The dry-run estimate still uses search counts and says it undercounts. Reports made before this
  change undercount PRs by that margin.
- **Archived repositories and the year view (2026-12-07)**: `--incluir-arquivados` brings in repositories archived
  later, because the work done there is still work (they held ~130 PRs of the first ten months). With them, PRs opened
  and people per month match a year of PRs downloaded by hand earlier (a hand-made export) exactly from January to
  October, and the overview has a chart of people who opened PRs against PRs opened per month (created month, no
  bots). The deep read of the first half used the same rules as the second (365 PRs, 32 serious findings, 24
  confirmed, 2 plausible, 6 refuted).
- **Query cost**: the GraphQL query leaves out per-commit authors and per-thread comments (nested
  connections multiplied the cost about 40 times); co-authors come from the `Co-Authored-By` trailer.

**Consequences**: the team gets a repeatable, local, auditable evaluation. Limits are stated in
every `metodo.md`: it does not see pair programming, mentoring, architecture work, incident support
or anything outside GitHub; merges with branch-protection bypass are invisible to the API used; BUG
attribution only works in repositories with `.context/kanban`. Deferred: Jira as a card source,
per-line overlap, reading the repositories' protection rules and PR templates, a trend across
several windows.

## ADR-0024: GitHub kanban mirror (`cp-backlog --github`)

**Decision**: the card file stays the source of truth; GitHub Issues are a mirror. `plan` never writes; `sync`
writes only with `--yes` (and `.context/` consent). The repo is pinned in `.context/github/map.json` after the first
sync, `--expect-user` refuses the wrong account, nothing is ever deleted (orphans are only reported). Each card gets
labels `cp:<type>`, `prio:<p>`, `col:<column>`, the iteration as milestone, a `<!-- cp-card:ID -->` marker, parent and
children links; cards in 7-done close their Issue. A per-card hash makes re-runs idempotent; a lost map is rebuilt by
adopting Issues titled `[ID] ...`.
A write-capable `gh` wrapper (`ghkanban.Gh`) is separate from the read-only one used by devreview, with an allowlist
of subcommands. Validated on this project's own repository (8 Issues, second run: nothing to do).

**Project v2**: `--project N --owner O` creates the single-select field `Coluna` (eight columns), adds each Issue
as an item and sets the column; only `project field-list/field-create/item-add/item-edit/list/view` are allowed (no
create or delete). Without the `project` scope the Issues sync and the Project step is refused with the
`gh auth refresh -s project` instruction. Validated on `renatohorta/core-product-skills` (Project 1, 8 items).

**Deferred**: GitHub-to-card pull.

## ADR-0025: closing the board loop (pull, Jira import, templates)

**Decision**: three more `cp-backlog` entries, all dry-run unless `--yes`.
`--github pull` moves a card to the column set on the Project board only when the card did not change since the last
sync (the map keeps the last synced column); if both sides changed it is a conflict, listed and not moved.
`--jira-import CSV` creates cards from a Jira export, marks what Jira cannot supply (acceptance criteria, target
files) as "a refinar", keeps the Jira key in `source` for idempotence, and parks epic-less stories under an umbrella
epic. `--github-templates DIR` copies Issue forms, a PR template matching `## Delivery` and CODEOWNERS without
overwriting anything.
Validated on this repository: templates installed, a card dragged on Project 1 came back to its file by `pull`.
The Jira importer writes cards straight to their column (an export has thousands; going through `cards.create` re-scans the board per card). Run on the real Jira export of the company (5,523 rows, pt-BR headers and statuses): 5,518 cards, every column count equal to the Jira status counts, 5 sub-tasks whose parent is not a story skipped with a warning; re-running creates nothing.

**Deferred**: publishing the landing page and deck on the personal AWS account (needs the account ID).

## ADR-0026: measured quality of the skill set (validator, trigger eval, rules in the body, routing block)

**Decision**: borrow four habits from a public product-skills repository (reviewed 2026-12-09) and keep ours stricter
where code is involved.
- `tools/validate.py` runs in CI: `name` equals the folder, links and named `references/` exist, no secret-looking
  strings, no banned term from the local untracked `.staging/banned-terms.txt` (the place for company names).
- `eval/run_trigger.py` scores whether a plain request reaches the right skill from the descriptions alone (80 prompts).
  Live haiku: 71/72 right, 0/8 false fires; offline word-overlap baseline 47%. The prompts are ours and a menu pick is
  easier than the real tool choice, so the number is an upper bound.
- Rules that must always hold are in `SKILL.md`, not only in `references/` (an agent opens a reference in a minority
  of runs): `cp-build` (never write a command or result not run) and `cp-review` (no hedged verdict) were promoted; a test
  keeps the list from regressing.
- `ROUTING.md` is generated from the skills (`scripts/build_routing.py`), a test fails when it is stale; it can be
  pasted into CLAUDE.md/AGENTS.md or printed by a SessionStart hook.

**Skill on/off, cp-build (added 2026-12-10)**: `eval/run_skill_ab.py` judges deliveries with the real `--finish`. Haiku, 5 runs per arm:
accepted 1/5 without the skill and 5/5 with it; invented commit SHA 0/5 in both, so the honesty rule is not shown to
matter for this model and scenario. It is a pilot. Not done: the same for `cp-review` and `cp-debug`, a harder honesty trap, and
product skills (strategy, pricing, experimentation) as input to `cp-discover`.

## ADR-0027: cp-writing, a generic writing skill (replaces a company-specific proposal)

**Decision**: a pull request proposed a writing skill built on one company's Slack vocabulary. The project stays free of
any employer's names, terms and data, so the PR is not merged. What was good in it is kept as a generic skill,
`cp-writing`, written from scratch: the point first, one subject, an ask with one person and one date, explicit
decisions, numbers over adjectives, formats by kind of text (card, bug, delivery/PR, decision, status, request,
incident, release notes, question), a catalogue of filler in English and PT-BR, and a read-only checker
(`--check`) that finds crutch words, empty phrases, calques, rhetorical headings, an ask without an addressee, a
greeting as first line and a date that does not match its weekday. A signal is a hint, never a rule.
Not carried over: the company glossary and "ambiguous words" lists, the "swap this word for ours" tables, the
holiday calendar, and the copy detector against the skill's own examples.
**Integration**: a `writing` route in `cp-orchestrator --route`; `cp-build --finish` prints one `✍` line when the
"What was done" text has signals (never blocks). A person who wants a company-specific vocabulary keeps it in a
private skill outside this repository, installed next to the cp-* skills.

## ADR-0028: habits from a minimal-change workflow (reuse first, debt ledger, decided findings)

**Decision**: after reading a public skill that makes an agent write the smallest complete change (reviewed 2026-12-13),
keep what fits a process-and-traceability family and leave its code-size goal alone.
- `cp-build`: before writing, list every place the change must reach; take the first option that works (not needed,
  already in the codebase, standard library, an installed dependency, the minimum); a deliberate shortcut is a comment
  `shortcut: <limit>, <when to upgrade>` and `--debt` lists them. A delivery ends with `## Skipped` (what was skipped or not
  checked, any risk); its absence is a warning, not a rejection.
- `cp-debug`: grep every caller before editing and fix the root cause once, in the shared code.
- `cp-review`: read the code the change touches, not only the diff; a finding says what the code does, what goes wrong, the fix
  and the cost of skipping it. `--reject` stores a rejected finding with its reason in the card's `## Decisions`, and the next
  packet lists it, so a fresh reviewer does not raise it twice.
- The routing block is an asset of `cp-orchestrator` (`assets/routing-block.md`), generated and tested, for a SessionStart hook that only
  prints it. Nothing edits the user's settings.
- `eval/run_skill_ab.py`: arms alternate, prompts are verified, rates carry a Wilson interval, and a second scenario
  (`dirty`) was added. Result: acceptance 8/8 vs 1/8 and 2/8, no invented SHA in either arm: the honesty rule is still unproven.

**Tension kept visible**: that workflow skips tests for trivial changes; ours stays test-first for every card. Where they
conflict, the card's rules win.
**Not adopted**: its usage band and board (cost per task), its 20-agent adapters, the unattended 10-round PR loop (the user
approves each merge here).

## ADR-0029: verify against the running app, executable environment, context audit, red-test triage

**Decision**: after reading a public skill set about "loop engineers" and codebase harnesses (reviewed 2026-12-15), keep four
ideas that fit a process-and-traceability family, rewritten from scratch (the source has no license file): no new skill, so the
skill count and the routing stay as they are.
- `cp-review` verifies the **running app**, not only the tests. `.context/verify/profile.json` records how the app starts, where
  it answers, how it is driven, the project's regression commands and where proof goes. A review document may carry `## Runtime`
  (`pass` with `- Evidence: <file>` that exists and has content, `fail`, or `not-applicable: <why>`). `fail` forces `changes
  requested`. With `required: true` in the profile, an approval without `## Runtime` is refused. Default is optional.
- `cp-environment --executable` prints the steps to make the app startable and verifiable (inventory first, one start command,
  system tests, red-test triage); `--record-profile` validates the JSON and writes the profile. The Development Case still
  describes the environment; this part makes it run.
- `cp-context --audit` audits the context the agents read (CLAUDE.md, AGENTS.md, skills): a script inventories sizes, the
  always-loaded weight, directives, duplicates and paths that do not exist, and prints the six-point rubric; the agent finds
  conflicts and missing knowledge; `--record-audit` stores the report in `.context/audit/`. Read-only on the project. A root
  file over 150 lines is flagged as a manual, not a map.
- `cp-build --finish` checks an optional `## Red triage`: `- <test>: bug|stale|flaky — <why>`; `cp-review` lists the test files a
  delivery changed and sends the card back when an assertion was loosened only to go green.

**Boundaries kept**: the skills never start or stop a server and never run the profile's commands (ADR-0022 holds): they print
them and check the proof the agent saved. A profile with a secret is refused.
**Not adopted**: per-agent cloud boxes (third-party service), delegation through tmux, recurring loops with triggers (no
scheduler here), media skills. SEO and marketing are a product discipline this family does not have yet: to decide in `cp-discover`.

## ADR-0030: analytics, request triage, plugin packaging, reviewer agent, "Common traps" (from a data-analytics skill library)

**Decision**: after reviewing a public data-analytics skill library (MIT, reviewed 2026-12-15), take what fits a product and
delivery family and rewrite it in our own words and in the standard library.
- **`cp-analytics`** (the 20th skill, an execution skill): `--plan` (sample size and duration of an experiment, two-proportion
  test, Bonferroni for more than two variants), `--read` (z-test, interval, warns on an early stop and on uneven groups),
  `--explain` (a rate's change split into mix and rate effect by segment, exact to the decimal, flags a flat metric and a
  segment that exists in one period only), `--funnel` (step and overall conversion, flags a step larger than the one before),
  `--record` (a decision document in `.context/analytics/`: `ship`, `iterate`, `stop` or `inconclusive`, with figures).
  The arithmetic is the script's; no pandas, no network. The source's scripts need pandas, so none was copied.
- **Request triage in `cp-discover`**: `--triage` / `--record-triage` / `--triage-queue`. Six classes, five questions (decision,
  audience, definition, precision, deadline), a score value x urgency / effort, four paths. No decision behind the request
  means `exploration` and `scope-first`, enforced by the recorder. Written to `.context/inbox/requests/REQ-NNN.md`.
- **Routes** in `cp-orchestrator --route` for triage, analytics and context audit; the routing block is regenerated.
- **Validator**: `tools/validate.py` now fails when a `SKILL.md` shows a `--flag` that no script defines, when a description
  exceeds 1024 characters, when a skill has no `## Common traps`, and when the plugin manifests or the agent are malformed.
- **`## Common traps`** at the end of every `SKILL.md`: the mistakes an agent realistically makes with that skill, each grounded
  in a rule the skill enforces.
- **Claude Code plugin** (`.claude-plugin/plugin.json`, `marketplace.json`): `/plugin marketplace add
  renatohorta/core-product-skills`, then `/plugin install core-product-skills@core-product`. `claude plugin validate .` passes;
  the plugin loads 20 skills and one agent. `install.sh` stays for Hermes and for Kiro.
- **`agents/cp-reviewer.md`**: an independent reviewer that reads `cp-review --package ID` without the builder's context and
  returns a verdict in the `cp-review` format. It has no write tools and never records the verdict.

**Not adopted**: the SQL guardrail hook (data-specific, and a plugin hook runs without the user choosing it), the analyst output
style, visualization and time-series skills, and anything that needs pandas.
**Open**: SEO and marketing as a product discipline of this family (decide with `cp-discover`); the landing page does not show the
plugin install yet.

## ADR-0031: product marketing, and external read-only data for cp-analytics (from a discovery with the owner)

**Discovery**: held with the owner, one question per message, recorded in `.context/inbox/initiatives/product-marketing-and-analytics.md`
(it replaces the earlier "provisional" status of `cp-analytics`: the scope below was confirmed step by step). It was not recorded
with `cp-discover --record`, which would overwrite the project's single Inception artifact.
**Decision**
- **`cp-product-marketing`** (the 21st skill, an execution skill, not a RUP discipline: the discipline count stays 9). One skill,
  two modes, chosen over two skills because a launch and a campaign share audience, messages and metrics. `launch`: a product, or a
  feature of an existing product (Positioning, Audience and Segments, Launch Plan, Messaging, Success Metrics, Risks and
  Dependencies, In-Product Work). `campaign`: engagement and activation, outside the product and in it (PLG) (Engagement Goal,
  Segments and Triggers, Campaign Brief, Messaging, Measurement Plan, In-Product Work). Each mode is recorded in its own file
  (`cp-product-marketing-launch.md`, `-campaign.md`). Success Metrics and Measurement Plan must contain a number. `--cards` turns the
  `## In-Product Work` blocks (notification, walkthrough, banner, changelog, other) into one epic and one story per item, in
  `1-backlog`. **No integration with marketing channels**: nothing is sent, published or configured outside the machine.
- **`cp-analytics` reads external data, read-only** (option C of three: the agent exports a CSV; native connectors; both). A source is
  registered by `--source-add` only with `--approved-by` (the owner approves before the first read) in `.context/analytics/sources.json`;
  `--fetch` writes `data/<name>.csv` and a receipt (source, time, rows, sha256, approver); the calculators take `--source NAME`.
  Google Sheets: a sheet shared by link, or a token in an environment variable (Sheets API). Metabase: a **saved question by id**
  (`/api/card/<id>/query/json`), never free SQL, so Metabase's own permissions apply. Any other source lands in the same CSV folder
  by the agent exporting it.
- **Guards**: HTTPS only (plain HTTP to localhost only), an allowlist of hosts that redirects cannot leave, a 30 s timeout, a 50 MB cap
  and a row cap (100,000, `--max-rows`). The key is read from an environment variable; only its NAME is stored; the value is never
  written, printed or logged (a test greps the project files after a fetch).
- **Insight to discovery**: a recorded analysis may end with `## Next` (`triage`, `discover`, `none`); the command that sends it back
  to `cp-discover` is printed.
- Routes `marketing` in `cp-orchestrator --route`, and a chain "launch a product or feature / activate users".

**Changes a rule**: "nothing leaves the machine" becomes "reads from outside, never writes, only from sources the owner approved".
`cp-operation-devreview` already reads GitHub the same way (ADR-0023).
**Not done**: SEO as a mode or a skill (decide with a new discovery); a permanent product dashboard with fixed metrics; writing to any
external source; any channel integration.

