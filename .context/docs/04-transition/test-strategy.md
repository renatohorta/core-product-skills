# Quality and QA — Core Product Skills

> Updated 2026-12-16 (host-LLM model — ADR-0012; execution skills — ADR-0013; … ADR-0029/0030/0031).

## Status

- [x] Done — suite green: **1,067 passed** (CI on `main`), about a minute, no LLM, no third-party runtime

## Current state

| Metric | Value |
|--------|-------|
| `cp-*` skills | 21: 9 document (orchestrator + 8 disciplines, 21 roles) + 12 execution |
| Automated tests | 1,067 |
| CI pipeline | ✅ GitHub Actions on `main` + PRs (Linux 3.12/3.13 blocking, Windows informative) |
| Dependencies | runtime: none · dev: `pytest` |
| Linter/formatter | ❌ None |

### Suite coverage

| File | What it guarantees |
|------|--------------------|
| `tests/test_smoke.py` | Per skill: `--help`; **stdlib only** (`python -S`); packet with roles, every artifact, briefing and the `--record` command; exit 1 on missing briefing/unreadable `--input`; `--input` reused in the record command; `SKILL.md` teaches `--record`; well-formed `SPEC` (9 skills, 21 roles). Orchestrator: registry == skill dirs, `--list`, `--discipline` packet and its `--record` refusal, `--auto` order and status, sizing instructions in the governance packet. UCP: hand-calculated reference, neutral factors, validation, CLI, template. `install.sh`: dry-run plan; installed copies produce packets in the Claude and Hermes layouts |
| `tests/test_context_persistence.py` | `.context/` resolution (explicit, env, walk-up, git-root stop, fallback), phase layout, provenance, log, curated docs untouched, briefing excerpt, exit 4. End to end: `--record` for all 9 skills (file and stdin), rejection of missing artifacts (nothing written), tolerant heading matching, empty document, record without briefing, packets read-only, **chaining in RUP order** (later never leaks into earlier, header stripped), per-phase isolation, cap on earlier artifacts, `--status`/`--auto` progress, caller's project resolution from `--discipline`, sizing artifact with clean `--json`, guard against writing into this repo |
| `tests/test_consent.py`, `tests/test_rup_context.py` | Marker gate: every writing command exits 5 without it and writes nothing; read-only packets warn; `--init`/upgrade only adds, never overwrites; pointer note added once; import creates missing files / appends delimited blocks, originals untouched |
| `tests/test_frontmatter.py`, `tests/test_cards.py` | Parser/writer round trip; ID sequences, parent rules, criteria numbering, `Covers` validation, History last, moves (skip warning, reason required), roll-up, derivation report |
| `tests/test_roadmap.py` | Release/iteration files, planning, generated views (header, progress, unplanned epics) |
| `tests/test_skill_contract.py` | Every `SKILL.md`: trigger-first description (≤400 chars, one line), the 20 KB compaction budget, and its exit-code contract (ADR-0019) |
| `tests/test_audit_closure.py` | Audit closure (ADR-0018): the declared surface (extensions, test code, ignored trees, `audit_exclude`), segment-aware globs, the four verdicts, `blocked` never closing, waivers requiring a reason, the generated caveats, and the CLI gate (fails while a module is silent, passes after a waiver) |
| `tests/test_testcheck.py` | Python (`ast`) and JS/TS checks: missing test, no criterion link, uncovered criterion, no assertion, constant assertion, no project call, missing red evidence |
| `tests/test_rup_{discover,build,debug,review}.py` | Discovery record; start/finish with good and bad deliveries (nothing written on rejection); bug flow (root cause before finish); review checklist and verdict moves |
| `tests/test_pentest_*.py`, `tests/test_scope_shared.py`, `tests/test_memory_shared.py` | cp-operation-pentest (ADR-0020, ADR-0021): packet, `--record` to BUG cards, coverage ledger and closure gate, `--waive`, `--infra` surface map, memory |
| `tests/test_devreview_*.py`, `tests/fake_gh.py` | cp-operation-devreview (ADR-0023) against a fake `gh` (`DEVREVIEW_GH`): incremental collection, `--dry-run`, retry on rate limit, refusal of any write, revert/rushed-fix/bug signals, metrics and anchored scores, reports, secret redaction, anonymisation, sample, `--record` validation, contestation, views (month, repository, dev, team, anonymisation) |
| `tests/test_eval_oracle.py`, `tests/test_eval_run_mock.py` | `eval/` oracle scoring and deterministic mock run (no model) |
| `tests/test_ui_*.py`, `tests/test_uikit.py`, `tests/test_uicheck_static.py` | cp-ui (ADR-0022): design directions and record (`--chosen-by`, `--force --reason`), static checks, visual audit (opt-in command), verify, hooks in build/debug/review/router, vendored UUPM data |
| `tests/test_verify_runtime.py`, `tests/test_context_audit.py`, `tests/test_red_triage.py` | Verify profile (valid and invalid), `cp-environment --executable` and `--record-profile`, `## Runtime` in reviews (evidence must exist and have content, `fail` blocks an approval, `required` blocks one without it), context audit (stale paths, duplicates, manual-not-map, read-only), red-test triage (ADR-0029) |
| `tests/test_triage.py` | Request triage: classes, five questions, score, the no-decision rule, queue order, nothing written on an invalid record (ADR-0030) |
| `tests/test_analytics.py` | Sample size against the textbook value (10% to 12% is about 3,841 per variant), p-value against an independent `erfc` calculation, mix + rate equal the exact change on random data, funnel warnings, the CLI and the recorded analysis (ADR-0030) |
| `tests/test_datasources.py` | Google Sheets and Metabase against a local HTTP server: the receipt, only saved questions are run, a redirect to another host is refused, 401/403/404 hints, the row and size limits, plain HTTP to a remote host never used, and **the key is never written to a project file** (ADR-0031) |
| `tests/test_product_marketing.py` | Launch and campaign packets and records (numbers required, item format), `--cards` creates an epic and stories, the skill imports nothing that reaches the network (ADR-0031) |
| `tests/test_plugin.py`, `tests/test_site.py` | Plugin manifests, the reviewer agent's format; the landing page numbers, skill lists and install lines match the repository, no external resource, CSP by script hash |
| `tests/test_quality_gates.py` | Validator (names, links, flags shown in a SKILL.md, `## Common traps`, plugin), trigger prompt coverage, refusal rules in the skill bodies, routing block in sync |
| `tests/test_e2e_flow.py` | The whole pipeline end to end |
| `tests/test_higiene.py` | No committed secrets, no machine paths, `.env` never tracked |

The host's writing quality (the artifact content) is not tested — it is the
agent's job; the suite guarantees the contract around it. A change meant to alter
agent **behaviour** is measured separately: `skill-testing.md` (baseline without
the change, then with it).

## Test strategy

| Level | Scope | How |
|-------|-------|-----|
| **Smoke (P0)** | Every skill's CLI and packet | `pytest` parametrized over `skills/cp-*/scripts/run.py` |
| **Contract (P0)** | Registry == skills; required artifacts in packet and enforced by `--record` | specs imported from `run.py` |
| **E2E (P0)** | packet → document → record → `.context/`, chaining, status | fixed documents built from each `SPEC` (`conftest.full_document`) |
| **Unit (P1)** | UCP, sizing validation, `.context/` helpers, heading matching | direct imports |
| **Integration (P1)** | `install.sh` + installed copies in both agent layouts | temp `HERMES_SKILLS_DIR`/`CLAUDE_SKILLS_DIR` |
| **Flow (P0)** | Execution skills end to end: authorize, create cards, move, plan, start/finish, review | fixed documents in a temp `RUP_CONTEXT_DIR` |

Every test runs with `RUP_CONTEXT_DIR` pointing to a temp dir (`clean_env`).

## Quality checklist per change

- [ ] `.venv/bin/python -m pytest` green (about a minute), `python tools/validate.py` 0 errors, `python scripts/build_routing.py --check`, and `claude plugin validate .` when the plugin changed
- [ ] A role/artifact change is made in the skill's `SPEC` (not in the engine)
- [ ] A new execution skill: `SKILL.md` <= ~60 lines, `run.py` with the `_shared` bootstrap and `setup_console()`, writing commands behind the marker gate, tests with `python -S`
- [ ] A new discipline: entry in `_shared/rup.py` `DISCIPLINES` + skill dir + `SKILL.md`
- [ ] No third-party import in `skills/` (the `python -S` test enforces it)
- [ ] `./scripts/install.sh --dry-run` lists the skill
- [ ] A new skill: `## Common traps` at the end of its SKILL.md, at least four trigger prompts in `eval/trigger/prompts.json`, a route in `_shared/router.py`, and the count in the README, landing, deck and plugin description (the tests catch a stale one)
- [ ] `git status --short` before committing; `.context/docs/` updated

## Durable pitfalls (recorded lessons)

1. **`git status --short` before committing** — commits come out incomplete when
   not all files were staged.
2. **Do not let the LLM do arithmetic** — deterministic formulas go in code
   (`--estimate`) and the packet tells the agent to run them.
3. **Shared output path in a loop** — writing every iteration to the same file
   silently keeps only the last one (the old `--auto` bug).
6. **A second LLM is a liability** — a separate pipeline (CrewAI + key/proxy)
   lost the host's context, broke tool calls through the proxy and cost twice;
   the host agent is the LLM (ADR-0012).
4. **GNU-only shell flags** — `find -printf` silently returned nothing on macOS
   (hidden by `|| true`); prefer bash globs.
5. **"Correct code but no effect in the app"** — confirm which clone/installed
   copy the process is running from before debugging the logic.

## Documentation

| Artifact | Location |
|----------|----------|
| Overview and quick install | `README.md` |
| Install and operation | `.context/docs/04-transition/devops-infra.md` |
| Architecture | `.context/docs/02-elaboration/architecture.md` |
| Skills catalog | `skills/README.md` and each `SKILL.md` |
| Canonical context | `.context/` |
| Agent pointers | `CLAUDE.md`, `AGENT.md` |

> `.context/` is the single source of documentation (ADR-0015).

## Decisions

- Test the contract around the agent (packet, validation, persistence,
  chaining), never the agent's prose.
