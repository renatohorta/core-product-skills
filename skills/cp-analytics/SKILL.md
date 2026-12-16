---
name: cp-analytics
description: "Use when something has shipped and you need to know whether it worked, or a metric moved and you need to know why: plan an experiment (sample size, duration, guardrails), read its result, split a metric movement into mix and rate by segment, or find where a funnel loses people."
---

# cp-analytics — did it work, and why did the number move?

The calculations a product team needs after a change ships, done by a script so the arithmetic is never the model's guess.
You bring the question and the data; the script gives the numbers; you explain them and write the decision. Pure standard
library: no pandas. The calculations write nothing; `--source-add`, `--fetch` and `--record` write, and need the RUP standard
authorized in `.context/` (exit 5 otherwise: see `cp-context`). Data can come from a CSV you have, or from an external source
the owner approved, read-only (Google Sheets, Metabase).

## Which command answers which question

| The question | Command |
|---|---|
| "How many users, for how long, to test this?" | `--plan` |
| "The test ended: did the variant win?" | `--read` |
| "Why did conversion (or revenue per user, or any rate) change?" | `--explain` |
| "Where do people drop out?" | `--funnel` |

## External data (read-only, with a receipt)

1. **Ask the owner first.** A source is registered only after the owner approves it:
   `--source-add NAME --source-type metabase --base-url https://metabase.example.com --card-id 42 --api-key-env METABASE_API_KEY
   --approved-by "<who>"`, or `--source-type sheets --spreadsheet-id <id> [--gid N]` for a sheet shared with "anyone with
   the link", or `--auth token --token-env GOOGLE_TOKEN --range "Sheet1!A1:F500"` for a private one.
2. **The key stays in the environment.** Only the NAME of the variable is stored in `.context/analytics/sources.json`; the
   value is never written, printed or logged. Ask the user to set the variable; never ask them to paste a key into the chat.
3. `--fetch NAME [--max-rows N]` reads it (read-only: a Metabase saved question by id, or one sheet), writes
   `.context/analytics/data/NAME.csv` and a receipt (source, time, rows, hash). `--sources` lists them.
4. Use it like a file: `--explain --source NAME ...` or `--funnel --source NAME`; the receipt is printed above the result.

Only HTTPS (plain HTTP only to this machine), only the approved host, a timeout, and a size and row limit. Any other source
(a database, another tool) enters by the agent exporting a CSV, and the calculators read it the same way.

## Steps

1. **Define before you calculate** (`references/analytics.md`): the metric (numerator, denominator, period, filters), the
   one decision it feeds, and what result means ship, iterate or stop. Without a decision it is exploration: stop and ask.
2. **Run the command.** Plan an experiment before launch: `python scripts/run.py --plan --baseline 0.12 --mde 0.02
   --daily-traffic 800`. Read it only when the planned sample is reached: `--read --control-n 5000 --control-conv 480
   --treatment-n 5100 --treatment-conv 530 --planned-n 6000`. Explain a movement with a CSV of `segment,period,numerator,
   denominator`: `--explain --input moves.csv --before 2026-10 --after 2026-11 --metric conversion`. A funnel is a CSV of
   `step,count` in order: `--funnel --input funnel.csv`.
3. **Rule out a data problem first** when a metric moved: a late load, a changed definition, a tracking change. A
   decomposition of bad data is a precise wrong answer.
4. **Explain in words a decision-maker uses**: the number, the comparison, what it means for the decision. Name the segment
   and the effect (mix: traffic moved between segments; rate: segments converting better or worse).
5. **Record the analysis**: write `## Question`, `## Method`, `## Result` (with the figures), `## Decision` (first line
   `ship`, `iterate`, `stop` or `inconclusive`) and `## Caveats`, then `python scripts/run.py --record FILE|- --name "title"`.
   It is written to `.context/analytics/<date>-<title>.md`. An insight that points to something new ends with `## Next`
   (`triage` or `discover`): the command that sends it back to `cp-discover` is printed.

## Commands

- `--plan --baseline P --mde E [--relative] [--alpha A] [--power W] [--variants K] [--daily-traffic N]` — users per variant,
  total and days. With more than two variants the alpha is divided by the number of comparisons.
- `--read --control-n N --control-conv C --treatment-n N --treatment-conv C [--alpha A] [--planned-n N]` — rates, lift,
  interval, p-value; warns on an early stop and on groups of different size.
- `--explain --input FILE --before LABEL --after LABEL [--metric NAME]` — mix and rate effect, per segment, with a headline.
- `--funnel --input FILE` — step-to-step and overall conversion, the biggest drop, steps with more users than the one before.
- `--source-add NAME --source-type T --approved-by WHO [...]` — register a Google Sheets or Metabase source; no key is stored.
- `--sources` — list the sources and the last receipt of each.
- `--fetch NAME [--max-rows N]` — read the source into `.context/analytics/data/NAME.csv` with its receipt.
- `--record FILE|- --name TITLE [--context-dir D]` — validate and write the analysis (optional `## Next`: `triage`, `discover` or `none`).

Exit codes: 0 ok · 1 usage, invalid input or invalid document · 4 not writable · 5 not authorized.

## Common traps

- Looking at the result before the planned sample is reached and stopping when it turns significant: false positives
  inflate. `--read --planned-n` warns, and the warning means do not decide.
- Reading "not significant" as "no effect": an under-sized test cannot see a small effect. Compare the interval with the
  smallest change you cared about.
- Picking the segment that looks good after seeing the data and calling it a finding: it is a hypothesis for the next test.
- Explaining a movement with `--explain` before checking the data: a changed definition or a late load moves every number.
- Passing percentages as the numerator and denominator: the columns are counts (users, orders), so shares are weighted right.
- Registering a source without the owner's approval, or asking the user to paste a key into the chat: the key lives in an environment variable, and `--source-add` stores only its name.
- Fetching a source on an unchecked sheet or question: the calculators trust the columns. Look at the receipt (rows, time) before explaining a number.
- Writing `## Result` with adjectives ("a strong lift"): the record is rejected without a number.
