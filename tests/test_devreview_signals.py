"""cp-operation-devreview post-merge signals (ST-004/AC-1)."""
from datetime import datetime, timedelta

from _shared import devreview as dr

T0 = datetime(2026, 10, 1, 12, 0, 0)


def iso(dt):
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def pr(n, author="ana", repo="org/app", merged_days=0, title="feat: x", files=("app/a.py",),
       commits=(), state="merged", ci="SUCCESS", created_days=-1, **kw):
    merged = iso(T0 + timedelta(days=merged_days)) if state == "merged" else None
    return {
        "repo": repo, "number": n, "url": f"https://github.com/{repo}/pull/{n}", "title": title,
        "body": kw.get("body", ""), "author": author, "author_is_bot": False, "state": state,
        "created": iso(T0 + timedelta(days=merged_days + created_days)), "merged": merged,
        "closed": merged, "updated": merged, "base": "main", "head": f"b{n}",
        "additions": kw.get("additions", 10), "deletions": kw.get("deletions", 2),
        "files": [{"path": p, "additions": 5, "deletions": 1} for p in files],
        "commits": list(commits) or [{"oid": f"{n:040x}", "message": "x", "authors": [author], "ci": ci}],
        "reviews": kw.get("reviews", []), "threads": kw.get("threads", []), "labels": [],
        "merged_by": "lead", "ai_coauthored": False,
    }


def test_normalize_pr_reads_the_graphql_node():
    """ST-004/AC-1: a raw GraphQL node becomes the flat PR record."""
    node = {
        "number": 7, "title": "fix: y", "body": "b", "url": "u", "createdAt": "2026-10-01T10:00:00Z",
        "updatedAt": "2026-10-02T10:00:00Z", "mergedAt": "2026-10-02T09:00:00Z", "closedAt": "2026-10-02T09:00:00Z",
        "state": "MERGED", "baseRefName": "main", "headRefName": "h", "additions": 3, "deletions": 1,
        "author": {"login": "ana", "__typename": "User"}, "mergedBy": {"login": "lead"},
        "labels": {"nodes": [{"name": "bug"}]}, "repository": {"nameWithOwner": "org/app"},
        "files": {"nodes": [{"path": "a.py", "additions": 3, "deletions": 1}]},
        "commits": {"nodes": [{"commit": {"oid": "abc1234", "message": "x\n\nCo-Authored-By: Claude <n@a.com>",
                                         "statusCheckRollup": {"state": "FAILURE"},
                                         "authors": {"nodes": [{"user": {"login": "ana"}}]}}}]},
        "reviews": {"nodes": [{"state": "CHANGES_REQUESTED", "submittedAt": "2026-10-01T12:00:00Z",
                               "body": "ajuste", "author": {"login": "bia"}}]},
        "reviewThreads": {"nodes": [{"isResolved": True, "comments": {"nodes": [{"author": {"login": "coderabbitai"}, "body": "x"}]}}]},
    }
    p = dr.normalize_pr(node)
    assert (p["repo"], p["number"], p["author"], p["state"]) == ("org/app", 7, "ana", "merged")
    assert p["commits"][0]["ci"] == "FAILURE" and p["ai_coauthored"] is True
    assert p["reviews"][0]["author"] == "bia" and p["threads"][0]["resolved"] is True


def test_bots_are_recognised():
    """ST-004/AC-2: bots are excluded, by name, [bot] suffix or GraphQL type."""
    assert dr.is_bot("dependabot[bot]") and dr.is_bot("renovate") and dr.is_bot("x", "Bot")
    assert dr.is_bot("ci-robot", excludes=("ci-*",))
    assert not dr.is_bot("ana")


def test_revert_by_title_marks_the_original_author():
    """ST-004/AC-1: `Revert "<title>"` flags the reverted PR, not the reverter."""
    prs = [pr(1, "ana", title="feat: pagamento", merged_days=0),
           pr(2, "bia", title='Revert "feat: pagamento"', merged_days=2)]
    sig = dr.post_merge_signals(prs, [])
    assert sig[("org/app", 1)]["reverted_by"] == [("org/app", 2)]
    assert sig[("org/app", 2)]["reverted_by"] == []


def test_revert_by_commit_trailer():
    """ST-004/AC-1: `This reverts commit <sha>` of a commit of the PR."""
    orig = pr(1, "ana", commits=[{"oid": "a" * 40, "message": "feat", "authors": ["ana"], "ci": "SUCCESS"}])
    rev = pr(2, "bia", title="undo", merged_days=1,
             commits=[{"oid": "b" * 40, "message": "undo\n\nThis reverts commit " + "a" * 40, "authors": ["bia"], "ci": None}])
    sig = dr.post_merge_signals([orig, rev], [])
    assert sig[("org/app", 1)]["reverted_by"] == [("org/app", 2)]


def test_rush_fix_needs_overlap_title_and_the_seven_days():
    """ST-004/AC-1: a fix within 7 days on more than half of the same files is a rushed fix."""
    orig = pr(1, "ana", files=("a.py", "b.py"), merged_days=0)
    fix = pr(2, "bia", title="fix: corrige a.py", files=("a.py", "b.py"), merged_days=3, created_days=-1)
    late = pr(3, "caio", title="fix: tarde", files=("a.py", "b.py"), merged_days=20, created_days=-1)
    other = pr(4, "dani", title="fix: outro lugar", files=("z.py",), merged_days=3)
    plain = pr(5, "eva", title="feat: mesma area", files=("a.py", "b.py"), merged_days=3)
    sig = dr.post_merge_signals([orig, fix, late, other, plain], [])
    assert sig[("org/app", 1)]["hotfix_by"] == [("org/app", 2)]


def test_a_bug_card_pointing_at_the_pr_is_attributed_to_it():
    """ST-004/AC-1: a BUG whose Root cause cites #N or a commit sha points at that PR."""
    prs = [pr(10, "ana", commits=[{"oid": "c0ffee1" + "0" * 33, "message": "x", "authors": ["ana"], "ci": "SUCCESS"}]),
           pr(11, "bia")]
    cards = [{"repo": "org/app", "id": "BUG-089", "root_cause": "Introduzido no PR #10: o 410 virou falha."},
             {"repo": "org/app", "id": "BUG-090", "root_cause": "Veio do commit c0ffee1 do mesmo autor."},
             {"repo": "org/other", "id": "BUG-001", "root_cause": "PR #11 em outro repo."}]
    sig = dr.post_merge_signals(prs, cards)
    assert sorted(sig[("org/app", 10)]["bugs"]) == ["BUG-089", "BUG-090"]
    assert sig[("org/app", 11)]["bugs"] == []


def test_ci_first_run_state():
    """ST-004/AC-1: CI of the first commit: True, False or None (unknown)."""
    prs = [pr(1, ci="SUCCESS"), pr(2, ci="FAILURE"), pr(3, ci=None)]
    sig = dr.post_merge_signals(prs, [])
    assert [sig[("org/app", n)]["ci_first"] for n in (1, 2, 3)] == [True, False, None]
