# Project Progress — Core Product Skills

> Last update: 2026-12-16.

## December 2026 — board in GitHub, quality gates, site, verification, analytics and product marketing (ADR-0024 … ADR-0031)

| Change | Status | Date |
|--------|--------|------|
| The board in GitHub (Issues and Project v2: `--github plan\|sync\|pull`), Jira CSV import, Issue/PR templates and CODEOWNERS (ADR-0024, ADR-0025) | ✅ Done | 2026-12-09 |
| Measured quality of the set: validator in CI, trigger eval, refusal rules in the skill body, generated routing block (ADR-0026) | ✅ Done | 2026-12-10 |
| `cp-writing`, a generic writing skill; every employer reference removed from the project and its history (ADR-0027) | ✅ Done | 2026-12-10/11 |
| Minimal-change habits: reuse first, `shortcut:` ledger, `## Skipped`, decided findings (ADR-0028) | ✅ Done | 2026-12-14 |
| Published site: landing page (TanStack Start, prerendered, fonts self-hosted), deck, CloudFront hosting with the CSP by script hash, coreproduct.io | ✅ Done | 2026-12-15 |
| Proof from the running app (`## Runtime`), verify profile, `cp-environment --executable`, `cp-context --audit`, `## Red triage` (ADR-0029) | ✅ Done | 2026-12-15 |
| `cp-analytics` (plan, read, explain, funnel), request triage in `cp-discover`, Claude Code plugin, `cp-reviewer` agent, `## Common traps`, stricter validator (ADR-0030) | ✅ Done | 2026-12-15 |
| `cp-product-marketing` (launch, campaign, cards of the in-product work); read-only Google Sheets and Metabase for `cp-analytics`, with a receipt (ADR-0031); discovery in `inbox/initiatives/product-marketing-and-analytics.md` | ✅ Done | 2026-12-16 |
| README, `skills/README.md`, CLAUDE.md/AGENT.md, deck, landing and every `.context/docs` file brought up to date: 21 skills | ✅ Done | 2026-12-16 |
| Suite | ✅ 1,067 passed | 2026-12-16 |
| **Not verified**: the Sheets and Metabase connectors were tested only against a local server, never against a real Metabase or a real Google Sheet | ⏳ Pending | — |
| **Not tracked as cards**: ADR-0029 … ADR-0031 were built from a conversation and recorded as ADRs and tests; no EP/ST/TK cards exist for them | ℹ️ Known | — |
| Not done: SEO (a skill or a mode of product marketing), a permanent product dashboard with fixed metrics, writing to an external source, channel integrations | ⏳ Deferred | — |

## cp-operation-devreview — developers evaluated from their PRs (ADR-0023, 2026-12-03)

| Change | Status | Date |
|--------|--------|------|
| Discovery and requirements recorded; EP-003..EP-005, ST-003..ST-007, TK-017..TK-024 | ✅ Done | 2026-12-03 |
| `_shared/ghcli.py` (read-only `gh`), `_shared/devreview.py`, `skills/cp-operation-devreview/` (`--collect --report --sample --record --contest`) | ✅ Done | 2026-12-03 |
| Router route and chain; README, CLAUDE.md, AGENT.md, `.context` docs | ✅ Done | 2026-12-03 |
| Not done: Jira as a card source, per-line overlap, protection rules and PR templates of each repo | ⏳ Deferred | — |

## cp-operation-pentest and cp-ui (ADR-0020, ADR-0021, ADR-0022, 2026-11-19)

| Change | Status | Date |
|--------|--------|------|
| `cp-operation-pentest`: white-box audit, one BUG per confirmed finding, coverage ledger and closure gate, `--waive`, `--infra` surface map; `eval/` harness (EP-001, ST-001, TK-001..TK-006) | ✅ Done | 2026-11-19 |
| `cp-ui`: design system (operator chooses), static/visual/checklist UI audit, `--verify`, hooks in build/debug/review/router, vendored UUPM data (EP-002, ST-002, TK-007..TK-016) | ✅ Done | 2026-11-19 |
| Docs brought up to date: 17 skills, new skills in README, CLAUDE.md/AGENT.md, `.context/` docs | ✅ Done | 2026-11-19 |
| Suite | ✅ 868 passed | 2026-11-19 |

## Skills learn from superpowers — ADR-0019 (2026-11-16)

Source: evaluation of `obra/superpowers` v7.0.2 (15 skills, prompt-only) against
the cp-* family. Imported the three disciplines that were measurably stronger;
rejected the rest (hook, voice, duplicate process skills).

| Change | Status | Date |
|--------|--------|------|
| Trigger-first descriptions, ≤400 chars, no workflow summary; `tests/test_skill_contract.py` (trigger, length, 20 KB compaction cut, exit codes) | ✅ Done | 2026-11-16 |
| `cp-discover` conversation ritual (`references/brainstorming.md`): look first, approaches before writing, playback in chunks, sizing, gate | ✅ Done | 2026-11-16 |
| Task brief: optional `## Interfaces`, `## Constraints`, `## Review focus` on cards; printed by `--start`, checked by `cp-review` | ✅ Done | 2026-11-16 |
| `## Verification` (Command/Result/Commit) required in a delivery; `--finish` rejects without it; `## Rulings` format checked | ✅ Done | 2026-11-16 |
| `cp-review`: two verdicts (`## Spec` pass/gap, `## Quality` approved/changes), `Cannot verify:` findings, `--package ID` → `.context/reviews/ID.md`, merge verified on the merged result | ✅ Done | 2026-11-16 |
| `cp-debug`: four phases + boundary instrumentation; `## Root cause` requires `Evidence:` | ✅ Done | 2026-11-16 |
| `cp-build --status [ID]`: resume map (delivery, verification, mutation, last history) | ✅ Done | 2026-11-16 |
| `cp-build/references/dispatch.md`: subagent dispatch and reviewing its report | ✅ Done | 2026-11-16 |
| `docs/04-transition/skill-testing.md`: behaviour testing of a skill change (RED baseline, minimal rule, loopholes, form) | ✅ Done | 2026-11-16 |
| Behaviour test of the three new rules: 6 agents, old vs new skill text, graded by the real gates — 3/3 rules changed behaviour; found and fixed the `Commit:` rule (now accepts `none — <why>`) | ✅ Done | 2026-11-16 |
| Suite | ✅ 430 passed | 2026-11-16 |

## Audit closure — cp-test cannot look cleaner than the work behind it (ADR-0018, 2026-11-16)

Source: the coverage-closure gate of Claude-BugHunter (`engine/closure.py`), ported
to the test-value audit.

| Change | Status | Date |
|--------|--------|------|
| `_shared/auditclosure.py`: surface from `profile.source_extensions`, verdicts audited / waived / blocked / never_audited, report generated from the ledger | ✅ Done | 2026-11-16 |
| `cp-test --audit-closure` (A7, exits `1` while a module is silent) and `cp-test --waive PATH\|GLOB --reason "…"` (`closure-waivers.json`) | ✅ Done | 2026-11-16 |
| Packet: `tests/closure.md` embedded; Test Value Assessment must state the audit's own coverage | ✅ Done | 2026-11-16 |
| `profile.json`: `source_extensions`, `audit_exclude` | ✅ Done | 2026-11-16 |
| Fixed `--profile-template` (crashed on `Path(None)` before printing) | ✅ Done | 2026-11-16 |
| `references/audit.md` (A7 section), SKILL.md, READMEs, ADR-0018 | ✅ Done | 2026-11-16 |
| Suite | ✅ 357 passed | 2026-11-16 |

## cp-test measures the value of the tests — ADR-0016 (2026-11-04)

Source: `MELHORIAS-cp-testes.md` (another project's session: 96% coverage, 76% mutation score).

| Change | Status | Date |
|--------|--------|------|
| `cp-test --audit`: protocol A0–A8 with the project's exact commands | ✅ Done | 2026-11-04 |
| `_shared/mutation.py`: AST mutants, parallel resumable runner in copies, changed-tree refusal, budget, `--lines`, report, triage skeleton + `--triage-check` | ✅ Done | 2026-11-04 |
| `_shared/testaudit.py`: no assert, trivial asserts, no project call, self-mock | ✅ Done | 2026-11-04 |
| Packet: mandatory measured evidence, new artifact Test Value Assessment, evidence files embedded | ✅ Done | 2026-11-04 |
| `references/audit.md` (protocol, profile, runner pitfalls), `references/triage.md` (classes, rules) | ✅ Done | 2026-11-04 |
| cp-build (mutate changed lines, `## Mutation` warning), cp-review (mutation + adversarial review), cp-debug (fix must kill its mutants), orchestrator (routing + metric) | ✅ Done | 2026-11-04 |
| Suite | ✅ 309 passed | 2026-11-04 |
| Not done from the document: P1 (`--record` overwrites a phase), P2 (commit hint), P3 (`--init` lists files outside `.context/`), P5 (estimate × actual) | ⏳ Open | — |

## Skills renamed `rup-*` → `cp-*` (2026-11-03)

| Change | Status | Date |
|--------|--------|------|
| 15 skill dirs, registry, SKILL.md, artifact names, docs and tests renamed (ADR-0014) | ✅ Done | 2026-11-03 |
| This repository's `.context/` authorized (`cp-context --init`) | ✅ Done | 2026-11-03 |
| Skills installed in Claude Code (`install.sh --claude`) | ✅ Done | 2026-11-03 |
| Root `docs/` removed; `.context/` is the only documentation (ADR-0015) | ✅ Done | 2026-11-03 |

## Execution skills — INIT-03 (2026-11-03)

| Change | Status | Date |
|--------|--------|------|
| Authorization gate: marker `.context/.rup-standard`, exit code 5 on every writing command | ✅ Done | 2026-11-03 |
| `cp-context`: `--status`, `--init`, `--import`, `--record-import`; pointer note in `CLAUDE.md`/`AGENT.md` | ✅ Done | 2026-11-03 |
| `cp-discover`: discovery conversation recorded as `cp-discover.md`, embedded first in later packets | ✅ Done | 2026-11-03 |
| `cp-backlog`: cards EP/ST/TK/BUG, moves with roll-up, derivation, releases/iterations, generated `06-roadmap.md`/`06-board.md` | ✅ Done | 2026-11-03 |
| `cp-build`, `cp-debug`, `cp-review`: TDD start/finish with test-value checks, bug flow, review verdict | ✅ Done | 2026-11-03 |
| Shared modules: `consent`, `frontmatter`, `cards`, `roadmap`, `testcheck{,_py,_js}` | ✅ Done | 2026-11-03 |
| Docs, ADR-0013, this `.context/` updated | ✅ Done | 2026-11-03 |
| Suite (no LLM, stdlib only, ~5 s) | ✅ 268 passed | 2026-11-03 |
| **Pending (owner)**: authorize this repository's `.context/` (`cp-context --init`), then uninstall superpowers if satisfied | ⏳ Open | — |

ADR: `.context/tracking/decisions.md` (ADR-0013). Closes INIT-03.

## Host agent is the LLM (2026-11-03)

| Change | Status | Date |
|--------|--------|------|
| Work packet + `--record` engine (`_shared/discipline.py`), registry (`_shared/rup.py`) | ✅ Done | 2026-11-03 |
| 8 disciplines rewritten as `SPEC` data (roles/missions/artifacts kept verbatim) | ✅ Done | 2026-11-03 |
| Orchestrator: governance packet, `--discipline`, `--auto` protocol, `--status`, UCP via `--estimate` | ✅ Done | 2026-11-03 |
| Removed: crewai, `llm.py`, `claude_proxy.py`, `chat.py`, `.env.example`, `--dry-run`, `--output`, exits 2/3 | ✅ Done | 2026-11-03 |
| `SKILL.md` of every skill teaches the agent the protocol | ✅ Done | 2026-11-03 |
| Suite (no LLM, stdlib only, ~3 s) | ✅ 138 passed | 2026-11-03 |

ADR: `.context/tracking/decisions.md` (ADR-0012).

## Artifacts always persisted into `.context/` (2026-11-03)

| Change | Status | Date |
|--------|--------|------|
| `skills/_shared/context.py`: resolution, phase layout, provenance, log | ✅ Done | 2026-11-03 |
| All 9 skills write `.context/docs/<NN-phase>/cp-<skill>.md` (+ `--context-dir`) | ✅ Done | 2026-11-03 |
| Writability checked before the LLM call — exit 4 | ✅ Done | 2026-11-03 |
| `--auto` chains through the `.context/` artifacts; `--estimate` writes the sizing | ✅ Done | 2026-11-03 |
| Fake crewai + end-to-end tests; suite | ✅ 138 passed | 2026-11-03 |

ADR: `.context/tracking/decisions.md` (ADR-0011). Closes INIT-02.

## `cp-*` removed, RUP flattened into `skills/` (2026-11-03)

| Change | Status | Date |
|--------|--------|------|
| `skills/deprecated/` deleted; `skills/rup/*` moved to `skills/` | ✅ Done | 2026-11-03 |
| `install.sh`: flat layout, no `--deprecated`, portable listing (no `find -printf`) | ✅ Done | 2026-11-03 |
| `_shared` found in Claude (flat) and Hermes (category) installs | ✅ Done | 2026-11-03 |
| `--auto`: chained context, one artifact per discipline, stop on failure | ✅ Done | 2026-11-03 |
| UCP as a CrewAI tool for the governance agent + sizing validation | ✅ Done | 2026-11-03 |
| `--dry-run` without crewai; exit 1 on unreadable `--input` | ✅ Done | 2026-11-03 |
| CI on `main`; `chat.py` on `cp-*`; docs and `.context/` rewritten | ✅ Done | 2026-11-03 |
| Suite | ✅ 108 passed | 2026-11-03 |

ADR: `.context/tracking/decisions.md` (ADR-0010).

## RUP family created (2026-10-04)

| Change | Status | Date |
|--------|--------|------|
| `skills/rup/` created (flattened on 2026-11-03): 9 skills (orchestrator + 8 disciplines), 21 agents | ✅ Done | 2026-10-04 |
| `install.sh` installs the active `rup` family by default | ✅ Done | 2026-10-04 |
| `tests/test_rup_smoke.py` + conftest RUP helpers | ✅ Done | 2026-10-04 |
| Software Sizing & Effort Estimation (Use Case Points) + `--estimate` CLI | ✅ Done | 2026-10-04 |
| Docs updated (README, docs/, .context) | ✅ Done | 2026-10-04 |

ADRs: `.context/tracking/decisions.md` (ADR-0008, ADR-0009).
Specified by `~/Downloads/especificacao_agentes_rup.md` (Kruchten, RUP 3rd ed.).

## Deprecation (2026-10-04)

| Change | Status | Date |
|--------|--------|------|
| All 15 `cp-*` skills moved to `skills/deprecated/` | ✅ Done | 2026-10-04 |
| `install.sh` no-op by default; `--deprecated` opt-in | ✅ Done | 2026-10-04 |
| Tests + `chat.py` repointed to `skills/deprecated/` | ✅ Done | 2026-10-04 |
| Documentation updated to deprecated mode | ✅ Done | 2026-10-04 |
| Suite green after the move | ✅ 232 passed, 1 skipped | 2026-10-04 |

ADR: `.context/tracking/decisions.md` (ADR-0007).

## Documentation initialization

| Phase | Status | Date | Artifact |
|-------|--------|------|----------|
| `.context/` structure | ✅ Done | 2026-08-18 | `.context/` + `CLAUDE.md` + `AGENT.md` |
| Product vision | ✅ Done | 2026-08-18 | `docs/00-vision.md` |
| Requirements | ✅ Done | 2026-08-18 | `docs/01-requirements.md` |
| Architecture | ✅ Done | 2026-08-18 | `docs/02-architecture.md` |
| Security/LGPD | ✅ Done | 2026-08-18 | `docs/03-security-lgpd.md` |
| Quality/QA | ✅ Done | 2026-08-18 | `docs/04-quality-qa.md` |
| DevOps/Operations | ✅ Done | 2026-08-18 | `docs/05-devops-operations.md` |
| Kanban | ✅ Done | 2026-08-18 | `docs/06-kanban.md` |

## Product state

| Area | State |
|------|-------|
| `cp-*` skills | ✅ 21 skills: 9 document (orchestrator + 8 disciplines, 21 agents) + 12 execution (adds `cp-operation-pentest`, `cp-ui`, `cp-operation-devreview`, `cp-writing`, `cp-analytics`, `cp-product-marketing`) |
| Authorization | ✅ Marker `.rup-standard` gates every write (exit 5); this repo's `.context/` is authorized |
| Cards / roadmap | ✅ `EP/ST/TK/BUG-NNN`, `.context/roadmap/`, generated views |
| Execution model | ✅ The host agent is the LLM: work packet → document → `--record` |
| Orchestration | ✅ Front door `--route` (ADR-0017), governance packet, `--discipline`, `--auto` protocol, `--status` |
| Sizing | ✅ UCP deterministic (`--estimate`); FPA/COCOMO II estimated by the agent |
| Dependencies | ✅ None at runtime (stdlib only) |
| Distribution | ✅ `install.sh` (Hermes, Claude, Kiro through `CLAUDE_SKILLS_DIR`) and a Claude Code plugin (`.claude-plugin/`, validated with `claude plugin validate .`) |
| Automated tests | ✅ 1,067 tests, about a minute, end to end through `.context/` |
| Persistence | ✅ Every artifact written to `.context/` (ADR-0011) |
| CI/CD | ✅ GitHub Actions on `main` + PRs: Linux 3.12/3.13 + Windows informative |

## Suggested next steps

1. **Deterministic FPA / COCOMO II** — same pattern as UCP (code + agent tool).
2. **`.gitattributes`** (`* text=auto eol=lf`) — avoids whole-file CRLF diffs on Windows.
3. **Skill versioning** — no way to know which version is installed in an agent (the plugin carries a version; the copied skills do not).
4. **Try the connectors for real** — one Metabase saved question and one Google Sheet, with the owner's approval; fix what a real server shows.
5. **Discovery for the next areas** — SEO, and a permanent product dashboard with fixed metrics (`cp-discover`).
6. **Cards for new work** — put EP/ST/TK cards in `kanban/` before building, so the board shows the work.
