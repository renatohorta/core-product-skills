"""cp-analytics: experiment plan and read, metric movement, funnel, record (ADR-0030)."""
import math
import random
from pathlib import Path

import pytest

from conftest import EXIT_NEEDS_CONSENT, EXIT_OK, EXIT_USAGE
from test_context_persistence import run_skill

from _shared import analytics as an


def cli(args, env, python_cmd, stdin=None):
    return run_skill("cp-analytics", args, env, python_cmd, stdin=stdin)


def csv_file(tmp_path, text, name="data.csv"):
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    return str(path)


# ── sample size ────────────────────────────────────────────────────────────

def test_sample_size_matches_the_textbook_value():
    """10% -> 12%, alpha 0.05, power 0.8: about 3,840 users per variant (the usual published figure)."""
    r = an.sample_size(0.10, 0.02)
    assert 3800 <= r["n_per_variant"] <= 3880
    assert r["n_total"] == 2 * r["n_per_variant"]


def test_a_smaller_effect_needs_far_more_users():
    big, small = an.sample_size(0.10, 0.04)["n_per_variant"], an.sample_size(0.10, 0.02)["n_per_variant"]
    assert small > 3 * big


def test_a_relative_effect_is_baseline_times_the_lift():
    absolute = an.sample_size(0.10, 0.02)
    relative = an.sample_size(0.10, 0.20, relative=True)
    assert relative["n_per_variant"] == absolute["n_per_variant"]
    assert relative["p2"] == pytest.approx(0.12)


def test_more_variants_divide_alpha_and_need_more_users():
    two, four = an.sample_size(0.10, 0.02), an.sample_size(0.10, 0.02, variants=4)
    assert four["alpha_adjusted"] == pytest.approx(0.05 / 3)
    assert four["n_per_variant"] > two["n_per_variant"] and four["n_total"] == 4 * four["n_per_variant"]


@pytest.mark.parametrize("kwargs", [
    {"baseline": 0, "mde": 0.01}, {"baseline": 1.2, "mde": 0.01}, {"baseline": 0.1, "mde": 0},
    {"baseline": 0.99, "mde": 0.05}, {"baseline": 0.1, "mde": 0.01, "variants": 1},
    {"baseline": 0.1, "mde": 0.01, "alpha": 0}, {"baseline": 0.1, "mde": 0.01, "power": 1},
])
def test_invalid_plan_inputs_are_refused(kwargs):
    with pytest.raises(an.AnalyticsError):
        an.sample_size(**kwargs)


def test_duration_rounds_up():
    assert an.duration_days(8876, 800) == 12
    with pytest.raises(an.AnalyticsError):
        an.duration_days(100, 0)


# ── reading an experiment ──────────────────────────────────────────────────

def test_the_p_value_matches_an_independent_calculation():
    r = an.read_experiment(5000, 480, 5100, 530)
    assert r["control_rate"] == pytest.approx(0.096) and r["treatment_rate"] == pytest.approx(530 / 5100)
    assert r["p_value"] == pytest.approx(math.erfc(abs(r["z"]) / math.sqrt(2)), abs=1e-9)
    assert r["z"] == pytest.approx(1.33, abs=0.01) and r["significant"] is False
    assert r["ci_low"] < r["absolute_lift"] < r["ci_high"] and r["ci_low"] < 0 < r["ci_high"]


def test_a_clear_win_is_significant_and_its_interval_excludes_zero():
    r = an.read_experiment(10000, 1000, 10000, 1200)
    assert r["significant"] and r["ci_low"] > 0 and r["relative_lift"] == pytest.approx(0.2)


def test_identical_groups_give_z_zero_and_p_one():
    r = an.read_experiment(1000, 100, 1000, 100)
    assert r["z"] == 0 and r["p_value"] == pytest.approx(1.0) and not r["significant"]


@pytest.mark.parametrize("args", [(0, 0, 10, 1), (10, 11, 10, 1), (10, -1, 10, 1), (10, 1, 0, 0)])
def test_impossible_counts_are_refused(args):
    with pytest.raises(an.AnalyticsError):
        an.read_experiment(*args)


# ── metric movement ────────────────────────────────────────────────────────

def rows_of(*cells):
    return [{"segment": s, "period": p, "numerator": str(n), "denominator": str(d)} for s, p, n, d in cells]


def test_mix_and_rate_add_up_to_the_exact_change_on_random_data():
    rng = random.Random(7)
    for _ in range(50):
        cells = []
        for seg in "abcde":
            for period in ("before", "after"):
                den = rng.randint(50, 5000)
                cells.append((seg, period, rng.randint(0, den), den))
        d = an.decompose(rows_of(*cells), "before", "after")
        assert d["mix"] + d["rate"] == pytest.approx(d["change"], abs=1e-12)
        assert sum(s["total"] for s in d["segments"]) == pytest.approx(d["change"], abs=1e-12)


def test_traffic_shifting_to_a_low_converting_segment_is_a_mix_effect():
    """No segment got worse: the low-rate segment grew."""
    d = an.decompose(rows_of(("paid", "before", 40, 1000), ("paid", "after", 80, 2000),
                             ("organic", "before", 400, 4000), ("organic", "after", 400, 4000)), "before", "after")
    assert d["change"] < 0 and d["rate"] == pytest.approx(0, abs=1e-12) and d["mix"] == pytest.approx(d["change"])
    assert d["segments"][0]["segment"] == "paid"


def test_a_segment_that_got_worse_at_constant_mix_is_a_rate_effect():
    d = an.decompose(rows_of(("a", "before", 100, 1000), ("a", "after", 50, 1000),
                             ("b", "before", 100, 1000), ("b", "after", 100, 1000)), "before", "after")
    assert d["mix"] == pytest.approx(0, abs=1e-12) and d["rate"] == pytest.approx(d["change"])
    assert d["segments"][0]["segment"] == "a"


def test_a_segment_present_in_one_period_is_flagged_and_adds_no_rate_effect():
    d = an.decompose(rows_of(("a", "before", 100, 1000), ("a", "after", 100, 1000), ("new", "after", 50, 1000)),
                     "before", "after")
    assert d["one_sided"] == ["new"] and d["mix"] + d["rate"] == pytest.approx(d["change"], abs=1e-12)


def test_other_periods_in_the_file_are_ignored():
    rows = rows_of(("a", "before", 10, 100), ("a", "after", 20, 100), ("a", "long ago", 99, 100))
    assert an.decompose(rows, "before", "after")["r0"] == pytest.approx(0.1)


@pytest.mark.parametrize("cells,expected", [
    ([("a", "before", 5, 10)], "no data for the period 'after'"),
    ([("a", "before", 11, 10), ("a", "after", 1, 10)], "need 0 <= numerator <= denominator"),
    ([("a", "before", "x", 10), ("a", "after", 1, 10)], "not a number"),
])
def test_bad_movement_data_is_refused(cells, expected):
    with pytest.raises(an.AnalyticsError, match=expected):
        an.decompose(rows_of(*cells), "before", "after")


# ── funnel ─────────────────────────────────────────────────────────────────

def test_funnel_rates_and_the_worst_step():
    f = an.funnel([{"step": "visit", "count": "10000"}, {"step": "signup", "count": "2400"},
                   {"step": "pay", "count": "300"}])
    assert [round(s["overall"], 3) for s in f["steps"]] == [1.0, 0.24, 0.03]
    assert f["worst"]["step"] == "pay" and f["worst"]["step_rate"] == pytest.approx(0.125) and f["warnings"] == []


def test_a_step_with_more_users_than_the_one_before_is_a_warning():
    f = an.funnel([{"step": "a", "count": "100"}, {"step": "b", "count": "150"}])
    assert len(f["warnings"]) == 1 and "more users" in f["warnings"][0]


@pytest.mark.parametrize("rows", [[{"step": "a", "count": "5"}], [{"step": "a", "count": "0"}, {"step": "b", "count": "0"}]])
def test_a_funnel_needs_two_steps_and_a_first_step_with_users(rows):
    with pytest.raises(an.AnalyticsError):
        an.funnel(rows)


# ── the command line ───────────────────────────────────────────────────────

def test_plan_prints_users_and_days(ctx_env, python_cmd):
    r = cli(["--plan", "--baseline", "0.12", "--mde", "0.02", "--daily-traffic", "800"], ctx_env, python_cmd)
    assert r.returncode == EXIT_OK, r.stdout + r.stderr
    assert "4,4" in r.stdout and "per variant" in r.stdout and "12 days" in r.stdout and "guardrail" in r.stdout


def test_read_warns_about_an_early_stop_and_uneven_groups(ctx_env, python_cmd):
    r = cli(["--read", "--control-n", "5000", "--control-conv", "480", "--treatment-n", "4000",
             "--treatment-conv", "430", "--planned-n", "6000"], ctx_env, python_cmd)
    assert r.returncode == EXIT_OK, r.stdout + r.stderr
    assert "Fewer users than planned" in r.stdout and "differ by" in r.stdout and "Not significant" in r.stdout


def test_explain_prints_the_split_and_a_headline(ctx_env, python_cmd, tmp_path):
    path = csv_file(tmp_path, "Segment,Period,Numerator,Denominator\npaid,before,40,1000\npaid,after,80,2000\n"
                              "organic,before,400,4000\norganic,after,400,4000\n")
    r = cli(["--explain", "--input", path, "--before", "before", "--after", "after", "--metric", "conversion"],
            ctx_env, python_cmd)
    assert r.returncode == EXIT_OK, r.stdout + r.stderr
    assert "Why did conversion move?" in r.stdout and "mix effect" in r.stdout
    # by hand: paid (4% vs 8.8% overall) grew from 20% to 33% of traffic: -0.64 of the -0.80 pp; organic's smaller share the rest
    assert "`paid` explains 80% of the change, mostly through the mix effect" in r.stdout


def test_explain_says_when_the_metric_did_not_move(ctx_env, python_cmd, tmp_path):
    path = csv_file(tmp_path, "segment,period,numerator,denominator\na,before,100,1000\na,after,100,1000\n")
    r = cli(["--explain", "--input", path, "--before", "before", "--after", "after"], ctx_env, python_cmd)
    assert r.returncode == EXIT_OK and "practically flat" in r.stdout and "no net movement" in r.stdout


def test_funnel_command(ctx_env, python_cmd, tmp_path):
    path = csv_file(tmp_path, "step,count\nvisit,1000\nsignup,300\npay,30\n")
    r = cli(["--funnel", "--input", path], ctx_env, python_cmd)
    assert r.returncode == EXIT_OK and "Biggest drop: `pay`" in r.stdout


@pytest.mark.parametrize("args,expected", [
    (["--plan"], "needs --baseline"),
    (["--read", "--control-n", "10"], "needs --control-n"),
    (["--explain"], "needs --input"),
    (["--funnel"], "needs --input"),
    (["--plan", "--baseline", "2", "--mde", "0.1"], "strictly between 0 and 1"),
])
def test_missing_or_invalid_inputs_exit_1_with_a_message(ctx_env, python_cmd, args, expected):
    r = cli(args, ctx_env, python_cmd)
    assert r.returncode == EXIT_USAGE and expected in r.stdout


def test_a_csv_without_the_columns_says_which_are_missing(ctx_env, python_cmd, tmp_path):
    path = csv_file(tmp_path, "segment,when\na,b\n")
    r = cli(["--explain", "--input", path, "--before", "x", "--after", "y"], ctx_env, python_cmd)
    assert r.returncode == EXIT_USAGE and "missing column(s) period, numerator, denominator" in r.stdout


# ── recording ──────────────────────────────────────────────────────────────

DOC = ("## Question\n\nDid the new checkout raise paid conversion?\n\n## Method\n\n"
       "A/B test, 5,000 vs 5,100 users, cp-analytics --read.\n\n## Result\n\n"
       "9.60% vs 10.39% (+0.79 pp), p = 0.18, interval -0.38 to +1.96 pp.\n\n## Decision\n\ninconclusive\n\n"
       "The sample was smaller than planned (6,000 per variant).\n\n## Caveats\n\nNo guardrail data yet.\n")


def test_record_writes_a_dated_file_and_keeps_earlier_ones(ctx_env, python_cmd):
    ctx = Path(ctx_env["RUP_CONTEXT_DIR"])
    for _ in range(2):
        r = cli(["--record", "-", "--name", "Checkout A/B"], ctx_env, python_cmd, stdin=DOC)
        assert r.returncode == EXIT_OK, r.stdout + r.stderr
    files = sorted((ctx / "analytics").glob("*-checkout-a-b*.md"))
    assert len(files) == 2 and "Did the new checkout raise" in files[0].read_text(encoding="utf-8")
    assert "analysis recorded" in (ctx / "tracking" / "rup-log.md").read_text(encoding="utf-8")


@pytest.mark.parametrize("bad,expected", [
    (DOC.replace("## Caveats", "## Notes"), "missing `## Caveats`"),
    (DOC.replace("inconclusive", "maybe"), "must be one of ship, iterate, stop, inconclusive"),
    (DOC.replace("9.60% vs 10.39% (+0.79 pp), p = 0.18, interval -0.38 to +1.96 pp.", "A strong lift."), "has no number"),
])
def test_an_invalid_analysis_writes_nothing(ctx_env, python_cmd, bad, expected):
    ctx = Path(ctx_env["RUP_CONTEXT_DIR"])
    r = cli(["--record", "-", "--name", "x"], ctx_env, python_cmd, stdin=bad)
    assert r.returncode == EXIT_USAGE and expected in r.stdout
    assert not (ctx / "analytics").exists()


def test_record_needs_a_name_and_the_standard_authorized(ctx_env, clean_env, tmp_path, python_cmd):
    assert cli(["--record", "-"], ctx_env, python_cmd, stdin=DOC).returncode == EXIT_USAGE
    env = dict(clean_env)
    env["RUP_CONTEXT_DIR"] = str(tmp_path / "p" / ".context")
    r = cli(["--record", "-", "--name", "x"], env, python_cmd, stdin=DOC)
    assert r.returncode == EXIT_NEEDS_CONSENT and not (tmp_path / "p" / ".context" / "analytics").exists()
