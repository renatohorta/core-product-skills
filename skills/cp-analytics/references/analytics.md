# Analytics notes

## Define first

- **Metric**: numerator, denominator, period, filters, time zone. "Conversion" is not a definition.
- **Decision**: who decides what with it. No decision means exploration: scope it down before calculating.
- **Comparison**: a number alone means little. Compare with the previous period, the target or the normal range.

## Experiments

- One primary metric, chosen before launch. Guardrails are metrics that must not get worse (revenue, errors, support
  contacts, load time); a win that breaks a guardrail is not a win.
- **Minimum detectable effect**: the smallest change worth acting on, not the change you hope for. Halving it roughly
  quadruples the sample.
- Run whole weeks: weekdays behave differently, so a test that covers Monday twice and Sunday once is biased.
- Assign users, not sessions or page views, or the same person is counted many times.
- A group split that should be even but is not (more than about 5% apart) is a sample ratio mismatch: the assignment is
  broken and the result cannot be trusted.
- Decision rule, written before the data: ship when the primary metric improves by at least the MDE and no guardrail
  worsens; stop when it is flat or worse; iterate when the interval is wide and the direction is promising;
  inconclusive when the sample was too small to say.
- Many variants or many metrics raise the chance of a false positive. `--variants` adjusts the alpha; read extra metrics
  as hints.

## Why a metric moved

Rule out data first: a late or partial period, a changed definition, a tracking change, a deploy that dropped events.
Then split the change of a rate (orders per visit, revenue per user):

- **Mix effect**: traffic or customers moved between segments with different rates. No segment got worse; the average did.
- **Rate effect**: segments themselves converting better or worse.

The two add up to the exact change. A headline reads "paid social explains 61% of the change, mostly through the mix
effect": say which segment, how much, and which effect. A flat metric can hide two segments moving in opposite
directions; look at the table, not only the total.

## Funnels

A funnel shows where to look, not why. Steps must be ordered and count the same unit (users, not events). A step with more
users than the one before it means the order, the filter or the unit is wrong. Split the biggest drop by segment
(`--explain`) and read what those users actually did.

## Writing the decision

State the figures, the comparison and the decision on the first line. `inconclusive` is a valid decision: say what sample
or data would settle it.
