"""cp-operation-devreview packet, window rules and argument checks (ST-003, ST-007/AC-4)."""
import json
from pathlib import Path

from conftest import EXIT_OK, EXIT_USAGE
from test_devreview_collect import devreview, gh_env, node  # noqa: F401  (fixture reuse)
from _shared import devreview as dr
from test_devreview_signals import pr


def test_packet_lists_the_steps_without_needing_gh(gh_env, python_cmd):
    """ST-007/AC-4: the packet teaches collect, report, sample, record and the privacy rules."""
    env = dict(gh_env)
    env["DEVREVIEW_GH"] = "definitely-not-a-binary-xyz"
    r = devreview(["avaliar o time"], env, python_cmd)
    assert r.returncode == EXIT_OK, r.stdout + r.stderr
    for token in ("--collect", "--report", "--sample", "--record", "--contest", "critério único"):
        assert token in r.stdout


def test_invalid_dates_and_missing_origin_are_usage_errors(gh_env, tmp_path, python_cmd):
    """ST-003/AC-3: bad --desde or no --org/--repo fail before touching GitHub."""
    out = str(tmp_path / "s")
    assert devreview(["--collect", "--org", "o", "--desde", "ontem", "--saida", out], gh_env, python_cmd).returncode == EXIT_USAGE
    assert devreview(["--collect", "--saida", out], gh_env, python_cmd).returncode == EXIT_USAGE


def test_window_rules():
    """ST-003/AC-1: merged by merge date, closed by close date, open always."""
    merged = pr(1, merged_days=0)                      # merged 2026-10-01
    assert dr.in_window(merged, "2026-09-01", "2026-10-01")
    assert not dr.in_window(merged, "2026-10-02", "2026-12-01")
    closed = dict(pr(2, state="closed"), closed="2026-10-05T00:00:00Z")
    assert dr.in_window(closed, "2026-10-05", "2026-10-05")
    assert dr.in_window(dict(pr(3, state="open")), "2020-01-01", "2020-01-02")
