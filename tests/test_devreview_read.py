"""cp-operation-devreview: lean deep read — sample size, relevant files, --diff, exclusions (ST-011)."""
import json
from pathlib import Path

import pytest

from conftest import EXIT_OK, EXIT_USAGE
from test_devreview_collect import devreview, gh_env, node  # noqa: F401  (fixture reuse)
from test_devreview_deep import world, run  # noqa: F401  (fixture reuse)
from test_devreview_signals import pr
from _shared import devreview as dr


def files(*specs):
    return [{"path": p, "additions": a, "deletions": d} for p, a, d in specs]


# ─── sample ────────────────────────────────────────────────────────────────

def test_default_sample_size_follows_volume():
    """ST-011/AC-1: 8 PRs under 100, 12 up to 299, 20 from 300."""
    assert [dr.default_sample_size(n) for n in (5, 99, 100, 299, 300, 900)] == [8, 8, 12, 12, 20, 20]


def test_flagged_prs_are_capped_and_reverts_come_first():
    """ST-011/AC-1: 10 rushed-fix PRs and 1 reverted one, sample of 4: the reverted one is in, the total is 4."""
    prs = [pr(i, "ana", merged_days=i) for i in range(1, 13)]
    sig = {dr.pr_key(p): {"reverted_by": [], "hotfix_by": [], "bugs": []} for p in prs}
    for p in prs[:10]:
        sig[dr.pr_key(p)]["hotfix_by"] = [("org/app", 99)]
    sig[dr.pr_key(prs[11])]["reverted_by"] = [("org/app", 98)]
    picks = dr.sample_prs(prs, sig, per_author=4, max_total=100)
    numbers = [p["number"] for p, _ in picks]
    assert len(numbers) == 4 and 12 in numbers


def test_automation_suspects_by_pace_and_speed():
    """ST-011/AC-4: many PRs per day, or merged in minutes in volume, are listed (not removed)."""
    recs = {"fast": {"n_merged": 900, "context": {"ttm_median_h": 0.5}},
            "instant": {"n_merged": 150, "context": {"ttm_median_h": 0.02}},
            "human": {"n_merged": 60, "context": {"ttm_median_h": 3.0}}}
    assert dr.automation_suspects(recs, days=150) == ["fast", "instant"]


def test_exclude_from_reading_keeps_the_metrics(world, python_cmd):
    """ST-011/AC-4: --excluir-leitura removes a login from the sample only."""
    r = run(world, python_cmd, "--sample", "--excluir-leitura", "ximena")
    lines = [l for l in r.stdout.splitlines() if l.startswith("- org/app#")]
    assert lines and all(not any(f"#{n} " in l for n in range(20, 26)) for l in lines)    # ximena's PRs are 20..25
    rep = run(world, python_cmd, "--report")
    assert rep.returncode == EXIT_OK and (world[1] / "ximena.md").is_file()


def test_sample_packet_lists_automation_suspects_and_the_cut(world, python_cmd):
    """ST-011/AC-1/AC-4: --max-prs says how many PRs it cut; the packet has a suspects section when there are any."""
    r = run(world, python_cmd, "--sample", "--max-prs", "3")
    assert "cortou" in r.stdout


# ─── relevant files ────────────────────────────────────────────────────────

def test_relevant_files_skip_docs_locks_generated_and_json_and_keep_the_tests():
    """ST-011/AC-2: the biggest production files up to 60% of the lines (max 5) plus the tests they come with."""
    p = pr(1, "ana", files=("x",))
    p["files"] = files(("README.md", 400, 0), ("package-lock.json", 900, 10), ("config/app.json", 50, 5),
                       ("db/migrations/0001_x.py", 80, 0), ("src/core.py", 300, 40), ("src/util.py", 60, 10),
                       ("src/tiny.py", 3, 1), ("tests/test_core.py", 120, 0), ("docs/guide.mdx", 70, 0))
    sel = dr.relevant_files(p)
    assert sel["main"] == ["src/core.py"]                    # 340 of 414 production lines >= 60%
    assert sel["tests"] == ["tests/test_core.py"]
    assert {"README.md", "package-lock.json", "config/app.json", "db/migrations/0001_x.py", "docs/guide.mdx"} <= set(sel["skipped"])


def test_relevant_files_take_up_to_five_when_no_file_dominates():
    p = pr(1, "ana")
    p["files"] = files(*[(f"src/m{i}.py", 100 - i, 0) for i in range(9)])
    sel = dr.relevant_files(p)
    assert len(sel["main"]) == 5 and sel["main"][0] == "src/m0.py"


def test_pr_with_only_documents_has_nothing_to_read():
    p = pr(1, "ana")
    p["files"] = files(("README.md", 10, 0), ("yarn.lock", 500, 0))
    assert dr.relevant_files(p)["main"] == []


def test_sample_lists_the_files_to_read_without_the_author(world, python_cmd):
    """ST-011/AC-2: each sampled PR names its main files; the author is still hidden."""
    r = run(world, python_cmd, "--sample")
    assert "arquivos:" in r.stdout and "zelda" not in r.stdout and "ximena" not in r.stdout


# ─── --diff ────────────────────────────────────────────────────────────────

def pr_files(world, n, entries):
    env, out = world
    data = json.loads(Path(env["_DATA"]).read_text())
    data.setdefault("pr_files", {})[f"org/app#{n}"] = entries
    Path(env["_DATA"]).write_text(json.dumps(data))


def entry(name, patch, add=5, dele=1):
    return {"filename": name, "additions": add, "deletions": dele, "patch": patch}


def test_diff_prints_only_the_relevant_patches_and_says_what_it_skipped(world, python_cmd):
    """ST-011/AC-3: production patch and its test in, README and lockfile out, with a note."""
    pr_files(world, 1, [entry("README.md", "@@ DOCS-PATCH", 40), entry("package-lock.json", "@@ LOCK-PATCH", 900),
                        entry("app/m1.py", "@@ PROD-PATCH\n+x = 1", 30), entry("tests/test_m1.py", "@@ TEST-PATCH\n+assert x", 10)])
    r = run(world, python_cmd, "--diff", "org/app#1")
    assert r.returncode == EXIT_OK, r.stdout + r.stderr
    assert "PROD-PATCH" in r.stdout and "TEST-PATCH" in r.stdout
    assert "DOCS-PATCH" not in r.stdout and "LOCK-PATCH" not in r.stdout
    assert "README.md" in r.stdout and "omitid" in r.stdout.lower()
    assert "zelda" not in r.stdout


def test_diff_respects_the_line_budget(world, python_cmd):
    """ST-011/AC-3: --max-linhas truncates and says so."""
    pr_files(world, 1, [entry("app/m1.py", "\n".join(f"+line {i}" for i in range(50)), 50, 0)])
    r = run(world, python_cmd, "--diff", "org/app#1", "--max-linhas", "10")
    assert r.stdout.count("+line") <= 10 and "truncado" in r.stdout.lower()


def test_diff_redacts_secrets_and_rejects_bad_refs(world, python_cmd):
    """ST-011/AC-3: a secret in a patch never reaches the reader; the reference must be ORG/REPO#N."""
    secret = "AKIA" + "IOSFODNN7EXAMPLE"
    pr_files(world, 1, [entry("app/m1.py", f"+key = '{secret}'", 1, 0)])
    r = run(world, python_cmd, "--diff", "org/app#1")
    assert secret not in r.stdout and "[REDACTED]" in r.stdout
    assert run(world, python_cmd, "--diff", "sem-formato").returncode == EXIT_USAGE
