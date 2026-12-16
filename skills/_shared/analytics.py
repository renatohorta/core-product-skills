"""
analytics.py — did the change work, and why did the number move? (ADR-0030)

Four small, deterministic calculations a product team needs after something ships, with no
third-party package: the sample size of an experiment, the reading of its result, the split of
a metric movement into mix and rate by segment, and a funnel. The agent supplies the inputs and
explains the output; the arithmetic is never done by the model.

Pure standard library (`statistics.NormalDist` for the normal quantiles).
"""

import csv
import math
import re
from datetime import date
from pathlib import Path
from statistics import NormalDist

_N = NormalDist()
DECISIONS = ("ship", "iterate", "stop", "inconclusive")
SECTIONS = ("Question", "Method", "Result", "Decision", "Caveats")


class AnalyticsError(ValueError):
    """Invalid input: the message says what to fix."""


def _prob(name, value):
    if not 0 < value < 1:
        raise AnalyticsError(f"{name} must be strictly between 0 and 1, got {value}")


def sample_size(baseline, mde, relative=False, alpha=0.05, power=0.8, variants=2) -> dict:
    """Users needed per variant to detect `mde` over `baseline` (a conversion rate) with a two-sided test.

    `mde` is absolute (0.02 = two points) unless `relative` (0.10 = a 10% lift). With more than two
    variants the alpha is divided by the number of comparisons against control (Bonferroni)."""
    _prob("baseline", baseline)
    _prob("alpha", alpha)
    _prob("power", power)
    if mde <= 0:
        raise AnalyticsError("mde must be positive")
    if variants < 2:
        raise AnalyticsError("variants counts the control: it must be at least 2")
    p1 = baseline
    p2 = baseline * (1 + mde) if relative else baseline + mde
    if not 0 < p2 < 1:
        raise AnalyticsError(f"baseline + effect gives a rate of {p2:.4f}: it must stay between 0 and 1")
    alpha_adj = alpha / (variants - 1)
    z_a, z_b = _N.inv_cdf(1 - alpha_adj / 2), _N.inv_cdf(power)
    p_bar = (p1 + p2) / 2
    num = (z_a * math.sqrt(2 * p_bar * (1 - p_bar)) + z_b * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2
    n = math.ceil(num / (p2 - p1) ** 2)
    return {"p1": p1, "p2": p2, "absolute_effect": p2 - p1, "alpha": alpha, "alpha_adjusted": alpha_adj,
            "power": power, "variants": variants, "n_per_variant": n, "n_total": n * variants}


def duration_days(n_total, daily_traffic) -> int:
    """Days to reach `n_total` users at `daily_traffic` eligible users a day (rounded up)."""
    if daily_traffic <= 0:
        raise AnalyticsError("daily traffic must be positive")
    return math.ceil(n_total / daily_traffic)


def read_experiment(control_n, control_conv, treatment_n, treatment_conv, alpha=0.05) -> dict:
    """Two-proportion z-test of a finished experiment (pooled test, unpooled interval)."""
    _prob("alpha", alpha)
    for name, n, c in (("control", control_n, control_conv), ("treatment", treatment_n, treatment_conv)):
        if n <= 0 or c < 0 or c > n:
            raise AnalyticsError(f"{name}: need 0 <= conversions <= users and users > 0, got {c} of {n}")
    p1, p2 = control_conv / control_n, treatment_conv / treatment_n
    diff = p2 - p1
    pooled = (control_conv + treatment_conv) / (control_n + treatment_n)
    se_pooled = math.sqrt(pooled * (1 - pooled) * (1 / control_n + 1 / treatment_n))
    z = diff / se_pooled if se_pooled else 0.0
    p_value = 2 * (1 - _N.cdf(abs(z)))
    se = math.sqrt(p1 * (1 - p1) / control_n + p2 * (1 - p2) / treatment_n)
    half = _N.inv_cdf(1 - alpha / 2) * se
    return {"control_rate": p1, "treatment_rate": p2, "absolute_lift": diff,
            "relative_lift": (diff / p1) if p1 else None, "ci_low": diff - half, "ci_high": diff + half,
            "z": z, "p_value": p_value, "alpha": alpha, "significant": p_value < alpha,
            "control_n": control_n, "treatment_n": treatment_n}


def read_rows(path, columns) -> list:
    """Rows of a CSV as dicts, checking the columns exist (header names are case-insensitive)."""
    try:
        with open(path, encoding="utf-8-sig", newline="") as fh:
            reader = csv.DictReader(fh)
            reader.fieldnames = [(f or "").strip().lower() for f in (reader.fieldnames or [])]
            missing = [c for c in columns if c not in reader.fieldnames]
            if missing:
                raise AnalyticsError(f"{path}: missing column(s) {', '.join(missing)} (found: {', '.join(reader.fieldnames) or 'none'})")
            return [{k: (v or "").strip() for k, v in row.items()} for row in reader]
    except OSError as e:
        raise AnalyticsError(f"cannot read {path}: {e}")


def _number(value, where):
    try:
        return float(value)
    except ValueError:
        raise AnalyticsError(f"{where}: {value!r} is not a number")


def decompose(rows, before, after) -> dict:
    """Split the change of a rate metric (numerator / denominator) between two periods into
    `mix` (traffic moved between segments) and `rate` (segments converting better or worse).

    rows: dicts with segment, period, numerator, denominator. Change = sum_i (w1-w0)(r0-R0) + sum_i w1 (r1-r0),
    where w is the segment's share of the denominator, r its rate and R0 the overall rate before. The two parts
    add up to the exact change."""
    totals = {before: [0.0, 0.0], after: [0.0, 0.0]}
    seg = {}
    for i, row in enumerate(rows, 2):
        period = row["period"]
        if period not in totals:
            continue
        num, den = _number(row["numerator"], f"row {i} numerator"), _number(row["denominator"], f"row {i} denominator")
        if num < 0 or den < 0 or num > den:
            raise AnalyticsError(f"row {i}: need 0 <= numerator <= denominator, got {num:g} of {den:g}")
        totals[period][0] += num
        totals[period][1] += den
        cell = seg.setdefault(row["segment"], {before: [0.0, 0.0], after: [0.0, 0.0]})
        cell[period][0] += num
        cell[period][1] += den
    for period, (_, den) in totals.items():
        if den <= 0:
            raise AnalyticsError(f"no data for the period {period!r}: the periods in the file are "
                                 f"{', '.join(sorted({r['period'] for r in rows})) or 'none'}")
    r0, r1 = totals[before][0] / totals[before][1], totals[after][0] / totals[after][1]
    out, one_sided = [], []
    for name, cell in seg.items():
        d0, d1 = cell[before][1], cell[after][1]
        if (d0 == 0) != (d1 == 0):
            one_sided.append(name)
        w0, w1 = d0 / totals[before][1], d1 / totals[after][1]
        s0 = cell[before][0] / d0 if d0 else r0   # a segment missing in a period takes the overall rate: no rate effect
        s1 = cell[after][0] / d1 if d1 else s0
        mix = (w1 - w0) * (s0 - r0)
        rate = w1 * (s1 - s0)
        out.append({"segment": name, "w0": w0, "w1": w1, "r0": s0, "r1": s1, "mix": mix, "rate": rate, "total": mix + rate})
    out.sort(key=lambda s: -abs(s["total"]))
    mix_total, rate_total = sum(s["mix"] for s in out), sum(s["rate"] for s in out)
    change = r1 - r0
    return {"before": before, "after": after, "r0": r0, "r1": r1, "change": change,
            "relative": (change / r0) if r0 else None, "mix": mix_total, "rate": rate_total,
            "segments": out, "one_sided": sorted(one_sided)}


def funnel(rows) -> dict:
    """Step-to-step and overall conversion of an ordered funnel (rows keep the order of the file)."""
    steps = []
    for i, row in enumerate(rows, 2):
        count = _number(row["count"], f"row {i} count")
        if count < 0:
            raise AnalyticsError(f"row {i}: count cannot be negative")
        steps.append((row["step"], count))
    if len(steps) < 2:
        raise AnalyticsError("a funnel needs at least two steps")
    if steps[0][1] <= 0:
        raise AnalyticsError("the first step has no users")
    out, warnings = [], []
    for i, (name, count) in enumerate(steps):
        prev = steps[i - 1][1] if i else None
        step_rate = (count / prev) if prev else None
        if prev is not None and count > prev:
            warnings.append(f"`{name}` has more users than the step before it ({count:g} > {prev:g}): "
                            "check the step order, the filters and double counting")
        out.append({"step": name, "count": count, "step_rate": step_rate, "overall": count / steps[0][1],
                    "lost": (prev - count) if prev is not None else 0.0})
    worst = min((s for s in out[1:] if s["step_rate"] is not None), key=lambda s: s["step_rate"])
    return {"steps": out, "worst": worst, "warnings": warnings}


def pct(value, digits=1):
    return "n/a" if value is None else f"{value * 100:.{digits}f}%"


def pp(value, digits=2):
    return f"{value * 100:+.{digits}f} pp"


def validate_record(text: str) -> list:
    """Problems with an analysis document; [] means valid."""
    secs, current = {}, None
    for line in text.splitlines():
        m = re.match(r"^##\s+(.+?)\s*$", line)
        if m:
            current = m.group(1)
            secs[current] = []
        elif current is not None:
            secs[current].append(line)
    body = {k: "\n".join(v).strip() for k, v in secs.items()}
    problems = [f"missing `## {s}`" for s in SECTIONS if not body.get(s)]
    if body.get("Decision"):
        first = next((l.strip().strip("`*").lower() for l in body["Decision"].splitlines() if l.strip()), "")
        if first not in DECISIONS:
            problems.append(f"the first line of `## Decision` must be one of {', '.join(DECISIONS)}, got {first!r}")
    if body.get("Next"):
        nxt = next((l.strip().strip("`*").lower() for l in body["Next"].splitlines() if l.strip()), "")
        if nxt not in NEXT:
            problems.append(f"the first line of `## Next` must be one of {', '.join(NEXT)}, got {nxt!r}")
    if body.get("Result") and not re.search(r"\d", body["Result"]):
        problems.append("`## Result` has no number: state the figures, not adjectives")
    return problems


NEXT = ("triage", "discover", "none")


def next_step(text: str, name: str) -> str:
    """The command an optional `## Next` section points to ('' when absent): an insight has a way back to discovery."""
    body = ""
    current = None
    for line in text.splitlines():
        m = re.match(r"^##\s+(.+?)\s*$", line)
        if m:
            current = m.group(1)
        elif current == "Next" and line.strip() and not body:
            body = line.strip().strip("`*").lower()
    if body == "triage":
        return f"Next: triage it as a request: `python cp-discover/scripts/run.py --triage \"{name}\"`"
    if body == "discover":
        return f"Next: start a discovery with this insight: `python cp-discover/scripts/run.py \"{name}\"`"
    return ""


def record(context_dir, text: str, name: str) -> Path:
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    if not slug:
        raise AnalyticsError("--name needs letters or digits")
    folder = Path(context_dir) / "analytics"
    folder.mkdir(parents=True, exist_ok=True)
    stamp = date.today().isoformat()
    path, n = folder / f"{stamp}-{slug}.md", 1
    while path.exists():
        n += 1
        path = folder / f"{stamp}-{slug}-{n}.md"
    path.write_text(f"# {name.strip()}\n\n> Generated by `cp-analytics --record` on {stamp}.\n\n{text.strip()}\n",
                    encoding="utf-8")
    return path
