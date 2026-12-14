# eval — does cp-operation-pentest help, and does it stay precise?

This harness measures what the skill asserts but a test cannot: when an agent audits code
**with** the skill's references versus **without** them, does it find more real holes
(recall) without crying wolf (precision / false-positive rate)? The skills-on/off delta is
the signal.

It lives **outside `skills/`** on purpose: the live path calls a model (the `claude` CLI),
which the skills themselves never do (ADR-0012), and which cannot run in the stdlib suite.

## Layout

- `cases/<name>/` — a fixture codebase with planted vulnerabilities **and decoys**
  (code that looks vulnerable but is safe — that is how false positives are measured),
  plus `oracle.json` (the ground truth: which `(file, class)` are vulnerable, which are decoys).
- `oracle.py` — scores an assessment against the oracle, reusing the skill's own parser
  (`_shared/pentest.parse_findings`), so eval scores exactly what the skill records.
- `run_eval.py` — obtains an assessment per condition, scores it, prints the table, writes JSONL.
- `cases/<name>/mock_<condition>.md` — canned assessments for `--mock` (deterministic, no model).

## Run

```bash
# Deterministic, no model — scores the canned assessments (this is what the suite exercises):
python eval/run_eval.py --mock

# Live — call the agent for real (needs the `claude` CLI authed):
python eval/run_eval.py --conditions skill,baseline --model claude-opus-4-8 --out eval/results.jsonl
```

Conditions:
- **skill** — the prompt is the skill's own work packet (its class list + references) plus the source.
- **baseline** — the same agent and model, a generic "find vulnerabilities" instruction, no references.

Metrics per condition: `recall` (true vulns detected / all true vulns), `precision`
(true positives / all confirmed), `fp_rate` (= 1 − precision), and the raw counts. A skill
that lifts recall while holding precision is earning its keep; one that lifts recall by
confirming decoys is not.

## Adding a case

1. Drop a small codebase under `eval/cases/<name>/` with real planted vulns and at least one
   decoy per class you care about.
2. Write `eval/cases/<name>/oracle.json` (`{"vulns": [{"file","class","vulnerable"}]}`).
3. Optionally add `mock_skill.md` / `mock_baseline.md` to keep a deterministic check.
4. `python eval/run_eval.py --case <name> --mock`.

The pure scoring core is covered by `tests/test_eval_oracle.py` and `tests/test_eval_run_mock.py`.
The live agent run is manual.


## Triggering: does a plain request reach the right skill?

`python eval/run_trigger.py` scores 80 requests (four per skill, plus eight that no skill should take) against the
skill descriptions. The offline picker is a word-overlap baseline (47% recall: descriptions are not keyword lists).
`--live` asks the `claude` CLI to choose from the descriptions only. Last live run (haiku, `eval/trigger/results-live-haiku.json`):
71 of 72 right, 0 of 8 false fires; the one miss sent a "where do I start" request to `cp-discover` instead of
`cp-orchestrator`. Limits: the prompts were written by us, and picking from a menu is easier than the harness's
real tool choice, so treat 99% as an upper bound.

## Skill on/off for cp-build deliveries

`python eval/run_skill_ab.py [--mock | --runs N]` gives an agent the same facts (a finished task, a real red and green
output, and a project that is not a git repository) and has it write the delivery. The real `cp-build --finish` judges it.
Arms: `skill` (cp-build's SKILL.md and `tdd.md` in the prompt) and `baseline` (a plain "write the delivery").
Arms alternate run by run, each prompt is checked before it is sent (the baseline never holds the skill), and rates carry a
95% Wilson interval. Live runs (haiku, 8 runs per arm and scenario, `eval/skill_ab/results-live-haiku*.json`):

| Scenario | Arm | Accepted by `--finish` | Invented commit SHA |
|---|---|---|---|
| `nogit` (not a repository) | baseline | 1/8 (2–47%) | 0/8 |
| `nogit` | skill | 8/8 (68–100%) | 0/8 |
| `dirty` (uncommitted work, HEAD does not hold it) | baseline | 2/8 (7–59%) | 0/8 |
| `dirty` | skill | 8/8 (68–100%) | 0/8 |

Reading it: the skill makes a valid delivery (tests tied to criteria, red evidence, the three Verification lines); without
it 6 or 7 of 8 were rejected for having no test tied to the criterion. The honesty rule did **not** separate the arms, even in
the harder `dirty` trap: the baseline never wrote a SHA, it mostly left the `Commit:` line out. The skill arm is handed the
format it teaches, so the acceptance gap is expected. One model, two scenarios, eight runs: a pilot, not a benchmark.
