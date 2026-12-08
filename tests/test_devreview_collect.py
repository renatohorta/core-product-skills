"""cp-operation-devreview: gh wrapper and --collect (ST-003)."""
import json
import os
import shlex
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import EXIT_OK, EXIT_USAGE, SKILLS_DIR
from _shared import ghcli

FAKE = Path(__file__).parent / "fake_gh.py"


def node(repo, n, author="ana", state="MERGED", merged="2026-11-10T10:00:00Z",
         updated="2026-11-10T10:00:00Z", title="feat: x", typename="User"):
    return {"number": n, "title": title, "body": "b" * 100 + " TK-1", "url": f"https://github.com/{repo}/pull/{n}",
            "createdAt": "2026-11-09T10:00:00Z", "updatedAt": updated, "mergedAt": merged if state == "MERGED" else None,
            "closedAt": merged, "state": state, "baseRefName": "main", "headRefName": f"b{n}",
            "additions": 5, "deletions": 1, "author": {"login": author, "__typename": typename},
            "mergedBy": {"login": "lead"}, "labels": {"nodes": []}, "repository": {"nameWithOwner": repo},
            "files": {"nodes": [{"path": "app/a.py", "additions": 5, "deletions": 1}]},
            "commits": {"nodes": [{"commit": {"oid": f"{n:040x}", "message": "x", "statusCheckRollup": {"state": "SUCCESS"},
                                              "authors": {"nodes": []}}}]},
            "reviews": {"nodes": []}, "reviewThreads": {"nodes": []}}


@pytest.fixture
def gh_env(tmp_path, ctx_env):
    data = {
        "repos": [{"name": "app", "isArchived": False, "pushedAt": "2026-11-20T00:00:00Z"},
                  {"name": "old", "isArchived": True, "pushedAt": "2026-11-20T00:00:00Z"},
                  {"name": "dormant", "isArchived": False, "pushedAt": "2025-01-01T00:00:00Z"},
                  {"name": "lib", "isArchived": False, "pushedAt": "2026-11-18T00:00:00Z"}],
        "prs": {"org/app": {"merged": [node("org/app", 1), node("org/app", 2, "bia"),
                                       node("org/app", 3, "dependabot[bot]", typename="Bot")],
                            "unmerged": [node("org/app", 4, "caio", state="CLOSED")],
                            "open": [node("org/app", 5, "dani", state="OPEN")]},
                "org/lib": {"merged": [node("org/lib", 1, "ana")], "unmerged": [], "open": []},
                "org/old": {"merged": [node("org/old", 1)], "unmerged": [], "open": []}},
        "kanban": {"org/app": {".context/kanban/7-done/BUG-089.md":
                               "# BUG-089\n\n## Root cause\nIntroduzido no PR #1.\n\n## Fix\nx\n"}},
    }
    path = tmp_path / "gh.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    env = dict(ctx_env)
    env.update({"DEVREVIEW_GH": f"{sys.executable} {shlex.quote(str(FAKE))}", "FAKE_GH_DATA": str(path),
                "FAKE_GH_LOG": str(tmp_path / "calls.log"), "DEVREVIEW_SLEEP": "0",
                "DEVREVIEW_TODAY": "2026-12-01"})
    env["_DATA"] = str(path)
    return env


def devreview(args, env, python_cmd):
    script = SKILLS_DIR / "cp-operation-devreview" / "scripts" / "run.py"
    return subprocess.run([python_cmd, str(script)] + args, capture_output=True, text=True, timeout=120,
                          env=env, encoding="utf-8", errors="replace")


def calls(env):
    log = Path(env["FAKE_GH_LOG"])
    return [json.loads(l) for l in log.read_text().splitlines()] if log.exists() else []


def test_collect_lists_only_active_repos_and_writes_the_cache(gh_env, tmp_path, python_cmd):
    """ST-003/AC-1: archived and dormant repos are skipped; PRs, authors and the cache are reported."""
    out = tmp_path / "saida"
    r = devreview(["--collect", "--org", "org", "--saida", str(out)], gh_env, python_cmd)
    assert r.returncode == EXIT_OK, r.stdout + r.stderr
    assert "Repositórios com PR na janela: 2" in r.stdout          # app + lib
    assert "PRs: 6" in r.stdout and "Autores: 4" in r.stdout        # bots do not count as authors
    assert (out / "cache" / "org__app" / "1.json").is_file()
    assert not (out / "cache" / "org__old").exists()
    assert (out / "config.json").is_file()


def test_collect_single_repo(gh_env, tmp_path, python_cmd):
    """ST-003/AC-1: --repo collects only that repository."""
    out = tmp_path / "saida"
    r = devreview(["--collect", "--repo", "org/lib", "--saida", str(out)], gh_env, python_cmd)
    assert r.returncode == EXIT_OK, r.stdout + r.stderr
    assert "Repositórios com PR na janela: 1" in r.stdout
    assert not (out / "cache" / "org__app").exists()


def test_repos_glob_filters(gh_env, tmp_path, python_cmd):
    """ST-003/AC-1: --repos takes names or globs."""
    out = tmp_path / "saida"
    r = devreview(["--collect", "--org", "org", "--repos", "li*", "--saida", str(out)], gh_env, python_cmd)
    assert "Repositórios com PR na janela: 1" in r.stdout


def test_second_collect_stops_paging_at_what_did_not_change(gh_env, tmp_path, python_cmd):
    """ST-003/AC-2: PRs come newest-update first; the second run reads one page per repo and stops."""
    data = json.loads(Path(gh_env["_DATA"]).read_text())
    data["page_size"] = 1
    Path(gh_env["_DATA"]).write_text(json.dumps(data))
    out = tmp_path / "saida"
    devreview(["--collect", "--org", "org", "--saida", str(out)], gh_env, python_cmd)
    first = len([c for c in calls(gh_env) if "graphql" in c])
    r = devreview(["--collect", "--org", "org", "--saida", str(out)], gh_env, python_cmd)
    assert r.returncode == EXIT_OK, r.stdout + r.stderr
    second = len([c for c in calls(gh_env) if "graphql" in c]) - first
    assert second == 2 < first                      # app and lib: one page each
    assert "PRs: 6" in r.stdout                     # the cache keeps what was already there


def test_dry_run_writes_no_pr_cache_and_estimates(gh_env, tmp_path, python_cmd):
    """ST-003/AC-2: --dry-run counts and estimates, writes nothing."""
    out = tmp_path / "saida"
    r = devreview(["--collect", "--org", "org", "--dry-run", "--saida", str(out)], gh_env, python_cmd)
    assert r.returncode == EXIT_OK, r.stdout + r.stderr
    assert "dry-run" in r.stdout.lower() and "PRs" in r.stdout
    assert not (out / "cache").exists()


def test_unauthenticated_gh_is_a_clear_error(gh_env, tmp_path, python_cmd):
    """ST-003/AC-3: not logged in -> exit 1 with the remedy."""
    data = json.loads(Path(gh_env["_DATA"]).read_text())
    data["unauth"] = True
    Path(gh_env["_DATA"]).write_text(json.dumps(data))
    r = devreview(["--collect", "--org", "org", "--saida", str(tmp_path / "s")], gh_env, python_cmd)
    assert r.returncode == EXIT_USAGE
    assert "gh auth login" in r.stdout


def test_missing_gh_is_a_clear_error(gh_env, tmp_path, python_cmd):
    """ST-003/AC-3: no gh binary -> exit 1, says so."""
    env = dict(gh_env)
    env["DEVREVIEW_GH"] = "definitely-not-a-binary-xyz"
    r = devreview(["--collect", "--org", "org", "--saida", str(tmp_path / "s")], env, python_cmd)
    assert r.returncode == EXIT_USAGE
    assert "not installed" in r.stdout


def test_rate_limit_is_retried(gh_env, tmp_path, python_cmd):
    """ST-003/AC-3: a transient rate-limit failure is retried, not fatal."""
    data = json.loads(Path(gh_env["_DATA"]).read_text())
    data["fail_times"] = 1
    Path(gh_env["_DATA"]).write_text(json.dumps(data))
    env = dict(gh_env)
    env["FAKE_GH_COUNTER"] = str(tmp_path / "counter")
    r = devreview(["--collect", "--repo", "org/lib", "--saida", str(tmp_path / "s")], env, python_cmd)
    assert r.returncode == EXIT_OK, r.stdout + r.stderr


def test_pagination_collects_every_page(gh_env, tmp_path, python_cmd):
    """ST-003/AC-1: more PRs than one page are all collected."""
    data = json.loads(Path(gh_env["_DATA"]).read_text())
    data["page_size"] = 1
    Path(gh_env["_DATA"]).write_text(json.dumps(data))
    r = devreview(["--collect", "--repo", "org/app", "--saida", str(tmp_path / "s")], gh_env, python_cmd)
    assert "PRs: 5" in r.stdout


def test_the_skill_never_writes_to_github(gh_env, tmp_path, python_cmd):
    """ST-003/AC-3: every gh call is a read (repo list, auth status, api GET, graphql query)."""
    devreview(["--collect", "--org", "org", "--saida", str(tmp_path / "s")], gh_env, python_cmd)
    for c in calls(gh_env):
        assert c[0] in {"repo", "api", "auth"}
        assert not any(a in ("-X", "--method") for a in c)
        assert not any("mutation" in a.lower() for a in c)


@pytest.mark.parametrize("bad", [["pr", "comment", "1"], ["api", "x", "-X", "POST"],
                                 ["api", "graphql", "-f", "query=mutation { x }"], ["repo", "delete", "a/b"],
                                 ["issue", "create"], ["auth", "logout"]])
def test_the_wrapper_refuses_anything_that_could_write(bad):
    """ST-003/AC-3: ghcli.run refuses writes before spawning anything."""
    with pytest.raises(ghcli.GhError):
        ghcli.run(bad)


def test_bug_cards_are_read_from_repos_that_use_kanban(gh_env, tmp_path, python_cmd):
    """ST-004/AC-1: BUG cards of the target repos are collected for the 'bug apontado' signal."""
    out = tmp_path / "saida"
    devreview(["--collect", "--repo", "org/app", "--saida", str(out)], gh_env, python_cmd)
    cards = json.loads((out / "cache" / "org__app" / "_bugcards.json").read_text())
    assert cards[0]["id"] == "BUG-089" and "PR #1" in cards[0]["root_cause"]


def test_prs_missing_from_the_search_index_are_still_collected(gh_env, tmp_path, python_cmd):
    """GitHub's search index has gaps (it hid ~5% of the PRs of a real org): collection reads the repository's own list."""
    data = json.loads(Path(gh_env["_DATA"]).read_text())
    data["search_hides"] = [2, 4]
    Path(gh_env["_DATA"]).write_text(json.dumps(data))
    out = tmp_path / "saida"
    r = devreview(["--collect", "--repo", "org/app", "--saida", str(out)], gh_env, python_cmd)
    assert r.returncode == EXIT_OK, r.stdout + r.stderr
    assert "PRs: 5" in r.stdout
    assert (out / "cache" / "org__app" / "2.json").is_file() and (out / "cache" / "org__app" / "4.json").is_file()


def test_prs_updated_before_the_window_are_not_fetched(gh_env, tmp_path, python_cmd):
    """Paging stops at the first PR last touched before the window starts."""
    data = json.loads(Path(gh_env["_DATA"]).read_text())
    data["page_size"] = 1
    data["prs"]["org/lib"]["merged"] = [node("org/lib", 1, "ana", merged="2026-03-01T10:00:00Z", updated="2026-03-01T10:00:00Z"),
                                        node("org/lib", 2, "ana", merged="2026-11-10T10:00:00Z", updated="2026-11-10T10:00:00Z")]
    Path(gh_env["_DATA"]).write_text(json.dumps(data))
    out = tmp_path / "saida"
    devreview(["--collect", "--repo", "org/lib", "--desde", "2026-10-01", "--saida", str(out)], gh_env, python_cmd)
    assert (out / "cache" / "org__lib" / "2.json").is_file()
    assert not (out / "cache" / "org__lib" / "1.json").exists()


def test_archived_repositories_are_skipped_unless_asked(gh_env, tmp_path, python_cmd):
    """Work done in repos archived later is still work: --incluir-arquivados brings them in; the default skips them."""
    default = devreview(["--collect", "--org", "org", "--saida", str(tmp_path / "a")], gh_env, python_cmd)
    assert "Repositórios com PR na janela: 2" in default.stdout
    r = devreview(["--collect", "--org", "org", "--incluir-arquivados", "--saida", str(tmp_path / "b")], gh_env, python_cmd)
    assert r.returncode == EXIT_OK, r.stdout + r.stderr
    assert "Repositórios com PR na janela: 3" in r.stdout
    assert (tmp_path / "b" / "cache" / "org__old" / "1.json").is_file()
