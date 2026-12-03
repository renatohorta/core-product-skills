"""cp-operation-devreview metrics, normalization and automatic scores (ST-004/AC-2, AC-3)."""
from datetime import datetime

from _shared import devreview as dr
from test_devreview_signals import pr, T0

NOW = datetime(2026, 12, 1)


def clean_prs(author, n, start=100, repo="org/app", **kw):
    return [pr(start + i, author, repo=repo, merged_days=i * 2,
               files=("app/a.py", "tests/test_a.py"), body="Descricao longa do PR " * 6 + " TK-001", **kw)
            for i in range(n)]


def build(prs, cards=()):
    sig = dr.post_merge_signals(prs, list(cards))
    return dr.author_metrics(prs, sig, NOW)


def test_bots_are_not_evaluated():
    """ST-004/AC-2: bot authors never appear."""
    prs = clean_prs("ana", 5)
    bot = pr(900, "dependabot[bot]")
    bot["author_is_bot"] = True
    rec = build(prs + [bot])
    assert set(rec) == {"ana"}


def test_fewer_than_five_merged_prs_is_insufficient_and_has_no_scores():
    """ST-004/AC-2: under 5 merged PRs there is evidence but no score."""
    rec = build(clean_prs("ana", 4))["ana"]
    assert rec["insufficient"] is True
    assert rec["scores"] == {}
    assert rec["n_merged"] == 4


def test_correction_score_follows_the_anchors():
    """ST-004/AC-3: 0 incidents -> 5; one revert -> 3; two incidents -> 2."""
    base = clean_prs("ana", 6)
    assert build(base)["ana"]["scores"]["correcao"]["score"] == 5

    with_revert = base + [pr(500, "bia", title=f'Revert "{base[0]["title"]}"', merged_days=3, repo="org/app")]
    with_revert[-1]["title"] = 'Revert "feat: x"'
    assert build(with_revert)["ana"]["scores"]["correcao"]["score"] == 3

    cards = [{"repo": "org/app", "id": "BUG-1", "root_cause": "PR #100"},
             {"repo": "org/app", "id": "BUG-2", "root_cause": "PR #101"}]
    assert build(base, cards)["ana"]["scores"]["correcao"]["score"] == 2


def test_tests_score_uses_the_share_of_code_prs_with_a_test_and_is_capped_at_four():
    """ST-004/AC-3: presence of a test is not proof it works, so the automatic score stops at 4."""
    prs = clean_prs("ana", 5)
    assert build(prs)["ana"]["scores"]["testes"]["score"] == 4
    no_tests = [pr(200 + i, "bia", merged_days=i, files=("app/a.py",)) for i in range(5)]
    assert build(no_tests)["bia"]["scores"]["testes"]["score"] == 1


def test_scope_score_combines_size_and_description():
    """ST-004/AC-3: small focused PRs with a described card link score high; huge bare ones low."""
    good = build(clean_prs("ana", 5))["ana"]["scores"]["escopo"]["score"]
    huge = [pr(300 + i, "bia", merged_days=i, additions=4000, deletions=500,
               files=("app/a.py",)) for i in range(5)]
    for p in huge:
        p["files"] = [{"path": "app/a.py", "additions": 4000, "deletions": 500}]
    bad = build(huge)["bia"]["scores"]["escopo"]["score"]
    assert good >= 4 and bad <= 2


def test_review_score_needs_threads_otherwise_no_evidence():
    """ST-004/AC-3: no review threads means 'sem evidência suficiente', never an invented score."""
    rec = build(clean_prs("ana", 5))["ana"]
    assert rec["scores"]["revisao"]["score"] is None
    threads = [{"resolved": True, "author": "bot"}] * 4
    resolved = build(clean_prs("ana", 5, threads=threads))["ana"]
    assert resolved["scores"]["revisao"]["score"] == 5


def test_dimensions_that_need_a_reader_have_no_automatic_score():
    """ST-004/AC-3: operation safety and discipline stay empty until the deep read."""
    s = build(clean_prs("ana", 5))["ana"]["scores"]
    assert s["operacao"]["score"] is None and s["disciplina"]["score"] is None
    assert "leitura" in s["operacao"]["basis"]


def test_metrics_are_compared_with_the_repository_median():
    """ST-004/AC-3: size and time to merge are shown against the repo median."""
    prs = clean_prs("ana", 5) + clean_prs("bia", 5, start=400)
    for p in prs:
        if p["author"] == "bia":
            p["files"] = [{"path": "app/b.py", "additions": 500, "deletions": 100}]
    rec = build(prs)
    assert rec["bia"]["context"]["size_vs_repo"] > 1
    assert rec["ana"]["context"]["size_vs_repo"] < 1


def test_context_counts_open_prs_ai_coauthorship_and_review_work():
    """ST-004/AC-3: context has no score: open PRs older than 14 days, AI share, reviews given."""
    prs = clean_prs("ana", 5)
    prs[0]["ai_coauthored"] = True
    old_open = pr(700, "ana", state="open", merged_days=0)
    old_open["created"] = "2026-10-01T00:00:00Z"
    other = pr(701, "bia", merged_days=1)
    other["reviews"] = [{"state": "COMMENTED", "author": "ana", "at": "2026-10-02T00:00:00Z", "body_len": 120},
                        {"state": "APPROVED", "author": "ana", "at": "2026-10-02T00:00:00Z", "body_len": 0}]
    ctx = build(prs + [old_open, other])["ana"]["context"]
    assert ctx["open_gt14"] == 1
    assert ctx["ai_share"] == 0.2
    assert ctx["reviews_given"] == 2 and ctx["reviews_substantive"] == 1


def test_overall_is_the_weighted_average_of_scored_dimensions_with_its_coverage():
    """ST-004/AC-3: weights 25/20/15/15/15/10, renormalised over the scored dimensions."""
    rec = build(clean_prs("ana", 5))["ana"]
    sc = rec["scores"]
    scored = {d: sc[d]["score"] for d in sc if sc[d]["score"] is not None}
    total_w = sum(dr.WEIGHTS[d] for d in scored)
    expect = sum(dr.WEIGHTS[d] * s for d, s in scored.items()) / total_w
    assert abs(rec["overall"]["score"] - expect) < 0.01
    assert rec["overall"]["coverage"] == total_w
