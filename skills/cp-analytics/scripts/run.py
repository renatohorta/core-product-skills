#!/usr/bin/env python3
"""
cp-analytics — did the change work, and why did the number move? (ADR-0030)

Deterministic arithmetic for the questions a product team asks after something ships. The agent
supplies the inputs and explains the result; it never does the arithmetic itself.

Usage:
  python run.py --plan --baseline 0.12 --mde 0.02 [--relative] [--alpha 0.05] [--power 0.8]
                [--variants 2] [--daily-traffic 800]
  python run.py --read --control-n N --control-conv C --treatment-n N --treatment-conv C
                [--alpha 0.05] [--planned-n N]
  python run.py --explain --input FILE.csv --before LABEL --after LABEL [--metric NAME]
  python run.py --funnel --input FILE.csv
  python run.py --record FILE|- --name "short title" [--context-dir D]
"""

import argparse
import sys
from pathlib import Path

# _shared/ sits in the skills root: next to this skill (repo, Claude Code) or one
# level up when the agent nests skills in a category (Hermes: skills/<category>/).
_SKILL_DIR = Path(__file__).resolve().parent.parent
for _root in (_SKILL_DIR.parent, _SKILL_DIR.parent.parent):
    if (_root / "_shared" / "discipline.py").is_file():
        if str(_root) not in sys.path:
            sys.path.insert(0, str(_root))
        break

from _shared import analytics as an, context  # noqa: E402
from _shared.discipline import fail, read_document  # noqa: E402
from _shared.rup import EXIT_OK, setup_console  # noqa: E402


FLAT = 0.005   # under 0.5% relative the metric counts as flat


def cmd_plan(a) -> None:
    if a.baseline is None or a.mde is None:
        fail("--plan needs --baseline (current rate, 0-1) and --mde (smallest change worth detecting)")
    r = an.sample_size(a.baseline, a.mde, a.relative, a.alpha, a.power, a.variants)
    print("# Experiment plan\n")
    print(f"Baseline rate: {an.pct(r['p1'])} · detect {an.pct(r['p2'])} "
          f"({an.pp(r['absolute_effect'])}{' relative ' + an.pct(a.mde) if a.relative else ''})")
    print(f"Significance {r['alpha']}" + (f" (adjusted to {r['alpha_adjusted']:.4f} for {a.variants - 1} comparisons)"
                                           if a.variants > 2 else "") + f" · power {r['power']}")
    print(f"\nUsers needed: **{r['n_per_variant']:,} per variant**, {r['n_total']:,} in total ({a.variants} variants).")
    if a.daily_traffic:
        days = an.duration_days(r["n_total"], a.daily_traffic)
        print(f"At {a.daily_traffic:,.0f} eligible users a day: **{days} days**"
              + (f" ({-(-days // 7)} full weeks: run whole weeks so every weekday counts equally)." if days >= 7 else
                 ". Under a week: weekday effects can bias it, consider running a full week."))
    print("\nBefore launch, write down (cp-analytics `references/analytics.md`):")
    print("- the one primary metric, and what result means ship, iterate or stop")
    print("- guardrail metrics that must not get worse")
    print("- the stop date: do not decide before the planned sample is reached")


def cmd_read(a) -> None:
    need = [a.control_n, a.control_conv, a.treatment_n, a.treatment_conv]
    if any(v is None for v in need):
        fail("--read needs --control-n, --control-conv, --treatment-n and --treatment-conv")
    r = an.read_experiment(a.control_n, a.control_conv, a.treatment_n, a.treatment_conv, a.alpha)
    rel = "n/a" if r["relative_lift"] is None else f"{r['relative_lift'] * 100:+.1f}%"
    print("# Experiment result\n")
    print(f"Control:   {a.control_conv:,.0f} / {a.control_n:,.0f} = {an.pct(r['control_rate'], 2)}")
    print(f"Treatment: {a.treatment_conv:,.0f} / {a.treatment_n:,.0f} = {an.pct(r['treatment_rate'], 2)}")
    print(f"Lift: {an.pp(r['absolute_lift'])} absolute, {rel} relative")
    print(f"{(1 - r['alpha']) * 100:.0f}% interval of the difference: {an.pp(r['ci_low'])} to {an.pp(r['ci_high'])}")
    print(f"z = {r['z']:.2f} · p = {r['p_value']:.4f}")
    if r["significant"]:
        print(f"\nThe difference is statistically significant at {r['alpha']}: it is unlikely to be noise. "
              "It says nothing about whether the size of the lift is worth the cost.")
    else:
        print(f"\nNot significant at {r['alpha']}: the data does not separate the variants. "
              "This is not proof of no effect: check whether the sample was large enough to see the effect you cared about.")
    if r["ci_low"] < 0 < r["ci_high"] and r["significant"]:
        print("⚠ The interval includes zero while the test says significant: recheck the inputs.")
    if a.planned_n and min(a.control_n, a.treatment_n) < a.planned_n:
        print(f"⚠ Fewer users than planned ({min(a.control_n, a.treatment_n):,.0f} < {a.planned_n:,.0f}): stopping early "
              "inflates false positives. Do not decide on this result.")
    imbalance = abs(a.control_n - a.treatment_n) / max(a.control_n, a.treatment_n)
    if imbalance > 0.05:
        print(f"⚠ The groups differ by {imbalance * 100:.0f}% in size: if the split was meant to be even, check the "
              "assignment (a sample ratio mismatch invalidates the test).")
    print("\nStill to check: the guardrail metrics, and whether the result holds for the segments you care about "
          "(segments chosen after seeing the data are hypotheses, not findings).")


def cmd_explain(a) -> None:
    if not a.input or not a.before or not a.after:
        fail("--explain needs --input FILE.csv, --before LABEL and --after LABEL (the values of the `period` column)")
    rows = an.read_rows(a.input, ("segment", "period", "numerator", "denominator"))
    d = an.decompose(rows, a.before, a.after)
    name = a.metric or "metric"
    print(f"# Why did {name} move?\n")
    print(f"{name}: {an.pct(d['r0'], 2)} ({d['before']}) → {an.pct(d['r1'], 2)} ({d['after']})  "
          f"change {an.pp(d['change'])}" + ("" if d["relative"] is None else f", {d['relative'] * 100:+.1f}%"))
    flat = d["relative"] is None or abs(d["relative"]) < FLAT
    if flat:
        print(f"  The metric is practically flat (under {FLAT * 100:.1f}% relative): shares of the change are not meaningful. "
              "Segments may still be moving in opposite directions.")
        print(f"  mix effect   {an.pp(d['mix'], 3):>12}   traffic moved between segments")
        print(f"  rate effect  {an.pp(d['rate'], 3):>12}   segments converting better or worse")
    else:
        print(f"  mix effect   {an.pp(d['mix'], 3):>12}  ({d['mix'] / d['change'] * 100:.0f}% of the change)  "
              "traffic moved between segments")
        print(f"  rate effect  {an.pp(d['rate'], 3):>12}  ({d['rate'] / d['change'] * 100:.0f}% of the change)  "
              "segments converting better or worse")
    print(f"\n{'segment':<22}{'share before':>13}{'share after':>13}{'rate before':>13}{'rate after':>12}{'mix':>10}{'rate':>10}{'total':>10}")
    for s in d["segments"]:
        print(f"{s['segment'][:21]:<22}{an.pct(s['w0']):>13}{an.pct(s['w1']):>13}{an.pct(s['r0'], 2):>13}"
              f"{an.pct(s['r1'], 2):>12}{s['mix'] * 100:>+9.3f}p{s['rate'] * 100:>+9.3f}p{s['total'] * 100:>+9.3f}p")
    top = d["segments"][0] if d["segments"] else None
    if top and not flat:
        share = top["total"] / d["change"] * 100
        kind = "mix" if abs(top["mix"]) >= abs(top["rate"]) else "rate"
        if share >= 0:
            print(f"\nHeadline: `{top['segment']}` explains {share:.0f}% of the change, mostly through the {kind} effect.")
        else:
            print(f"\nHeadline: `{top['segment']}` moved the metric the other way ({an.pp(top['total'], 3)}), "
                  f"mostly through the {kind} effect; other segments outweigh it.")
    elif top:
        print(f"\nHeadline: no net movement. The largest offsetting segment is `{top['segment']}` ({an.pp(top['total'], 3)}).")
    if d["one_sided"]:
        print(f"⚠ Present in only one period: {', '.join(d['one_sided'])}. Their rate effect is set to zero; "
              "check whether a segment was created, renamed or dropped.")
    print("\nBefore you explain it, rule out a data problem (a late load, a changed definition, a tracking change).")


def cmd_funnel(a) -> None:
    if not a.input:
        fail("--funnel needs --input FILE.csv with the columns step,count in funnel order")
    f = an.funnel(an.read_rows(a.input, ("step", "count")))
    print("# Funnel\n")
    print(f"{'step':<28}{'users':>12}{'from previous':>15}{'overall':>10}{'lost':>12}")
    for s in f["steps"]:
        print(f"{s['step'][:27]:<28}{s['count']:>12,.0f}{an.pct(s['step_rate']):>15}{an.pct(s['overall']):>10}{s['lost']:>12,.0f}")
    w = f["worst"]
    print(f"\nBiggest drop: `{w['step']}` keeps {an.pct(w['step_rate'])} of the step before ({w['lost']:,.0f} users lost).")
    for warning in f["warnings"]:
        print(f"⚠ {warning}")
    print("\nA drop is where to look, not why it happens: split it by segment (--explain) and read the sessions.")


def cmd_record(a) -> None:
    context_dir = context.resolve_context_dir(a.context_dir)
    context.ensure_writable(context_dir)
    if not a.name:
        fail("--record needs --name \"short title\"")
    text = read_document(a.record)
    problems = an.validate_record(text)
    if problems:
        fail("the analysis is invalid, nothing was written:\n" + "\n".join(f"- {p}" for p in problems))
    path = an.record(context_dir, text, a.name)
    context.append_event(context_dir, skill="cp-analytics", what=f"analysis recorded: {path.name}")
    print(f"analysis written: {path}")


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="cp-analytics — experiment plan and read, metric movement, funnel, record")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--plan", action="store_true", help="sample size and duration of an experiment")
    mode.add_argument("--read", action="store_true", help="read a finished experiment (two-proportion test)")
    mode.add_argument("--explain", action="store_true", help="split a metric movement into mix and rate by segment (CSV)")
    mode.add_argument("--funnel", action="store_true", help="step-to-step conversion of an ordered funnel (CSV)")
    mode.add_argument("--record", metavar="FILE|-", help="validate an analysis document and write .context/analytics/")
    p.add_argument("--baseline", type=float, help="current conversion rate, 0-1 (with --plan)")
    p.add_argument("--mde", type=float, help="smallest change worth detecting (with --plan)")
    p.add_argument("--relative", action="store_true", help="--mde is a relative lift (0.1 = +10%%), not points")
    p.add_argument("--alpha", type=float, default=0.05, help="significance level (default 0.05)")
    p.add_argument("--power", type=float, default=0.8, help="power (default 0.8)")
    p.add_argument("--variants", type=int, default=2, help="variants including control (default 2)")
    p.add_argument("--daily-traffic", type=float, help="eligible users per day, for the duration (with --plan)")
    p.add_argument("--control-n", type=float, help="users in control (with --read)")
    p.add_argument("--control-conv", type=float, help="conversions in control (with --read)")
    p.add_argument("--treatment-n", type=float, help="users in treatment (with --read)")
    p.add_argument("--treatment-conv", type=float, help="conversions in treatment (with --read)")
    p.add_argument("--planned-n", type=float, help="planned users per variant (with --read): warns on an early stop")
    p.add_argument("--input", metavar="FILE", help="CSV input (with --explain or --funnel)")
    p.add_argument("--before", help="value of the `period` column for the earlier period (with --explain)")
    p.add_argument("--after", help="value of the `period` column for the later period (with --explain)")
    p.add_argument("--metric", help="name of the metric, for the title (with --explain)")
    p.add_argument("--name", help="short title of the analysis (with --record)")
    p.add_argument("--context-dir", help="target .context/ (default: auto-detect)")
    a = p.parse_args(argv)
    try:
        if a.plan:
            cmd_plan(a)
        elif a.read:
            cmd_read(a)
        elif a.explain:
            cmd_explain(a)
        elif a.funnel:
            cmd_funnel(a)
        elif a.record:
            cmd_record(a)
        else:
            p.print_help()
    except an.AnalyticsError as e:
        fail(str(e))
    return EXIT_OK


if __name__ == "__main__":
    setup_console()  # UTF-8 on stdout/stderr (Windows console is cp1252)
    sys.exit(main())
