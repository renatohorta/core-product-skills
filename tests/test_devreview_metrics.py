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


ORG = {"incident": 0.0022, "hotfix": 0.069, "tests": 0.7, "desc": 0.45}      # the real org baseline of the first run


def test_correction_uses_the_rate_not_the_count():
    """ST-010/AC-1: 3 incidents and 57 rushed fixes in 679 PRs is no worse than 16 rushed fixes in 114 PRs."""
    big = dr.score_correcao(679, 3, 57, ORG)       # renato-acme
    small = dr.score_correcao(114, 0, 16, ORG)     # labc-campos
    assert 3.8 <= big <= 4.2
    assert 4.0 <= small <= 4.6
    assert abs(big - small) < 0.6                  # before: 1 against 5


def test_the_score_depends_on_the_rate_so_volume_alone_never_punishes():
    """ST-010/AC-1: 3 incidents in 700 PRs beats 4 in 100; below the org rate more volume only helps."""
    assert dr.score_correcao(700, 3, 56, ORG) > dr.score_correcao(100, 4, 8, ORG)
    good_rate = [dr.score_correcao(n, 0, 0, ORG) for n in (10, 100, 700)]
    assert good_rate == sorted(good_rate)                       # evidence of a good rate only grows
    bad_rate = [dr.score_correcao(n, round(n * 0.03), 0, ORG) for n in (10, 100, 700)]
    assert bad_rate == sorted(bad_rate, reverse=True)          # and so does evidence of a bad one


def test_few_prs_without_incidents_do_not_get_a_perfect_score_for_free():
    """ST-010/AC-1: 5 clean PRs are pulled toward the org average; 700 clean PRs earn the top."""
    assert dr.score_correcao(5, 0, 0, ORG) < dr.score_correcao(700, 0, 0, ORG) + 1e-9
    assert dr.score_correcao(700, 0, 0, ORG) >= 4.9


def test_correction_through_author_metrics_drops_with_an_incident():
    """ST-010/AC-1: the same PRs score lower once one of them is reverted."""
    base = clean_prs("ana", 6)
    reverted = base + [pr(500, "bia", title='Revert "feat: x"', merged_days=3, repo="org/app")]
    assert build(base)["ana"]["scores"]["correcao"]["score"] > build(reverted)["ana"]["scores"]["correcao"]["score"]


def test_tests_score_is_continuous_and_capped_at_four():
    """ST-010/AC-2: presence of a test is not proof it works, so the automatic score stops at 4; 97% and 82% differ."""
    prs = clean_prs("ana", 5)
    assert build(prs)["ana"]["scores"]["testes"]["score"] == 4
    assert dr.score_testes(481, 467, ORG) > dr.score_testes(90, 74, ORG) + 0.2
    assert dr.score_testes(481, 467, ORG) <= 4.0
    no_tests = [pr(200 + i, "bia", merged_days=i, files=("app/a.py",)) for i in range(5)]
    assert build(no_tests)["bia"]["scores"]["testes"]["score"] == 1


def test_scope_does_not_let_small_prs_hide_missing_descriptions():
    """ST-010/AC-2: 10% described with small PRs is clearly below 72% described with medium PRs."""
    labc = dr.score_escopo(114, 186, 11, ORG)
    renato = dr.score_escopo(679, 333, 489, ORG)
    assert renato - labc >= 1.0
    assert labc < 3.0 and renato > 3.5


def test_scope_score_rewards_small_described_prs_and_punishes_huge_bare_ones():
    """ST-004/AC-3: end to end through author_metrics."""
    good = build(clean_prs("ana", 5))["ana"]["scores"]["escopo"]["score"]
    huge = [pr(300 + i, "bia", merged_days=i, additions=4000, deletions=500,
               files=("app/a.py",)) for i in range(5)]
    for p in huge:
        p["files"] = [{"path": "app/a.py", "additions": 4000, "deletions": 500}]
    bad = build(huge)["bia"]["scores"]["escopo"]["score"]
    assert good >= 4 and bad <= 2


def test_review_is_context_only_and_outside_the_overall_score():
    """ST-010/AC-3: review is mostly bots now; it has no score and no weight, but the threads stay visible."""
    threads = [{"resolved": True, "author": "bot"}] * 4
    rec = build(clean_prs("ana", 5, threads=threads))["ana"]
    assert rec["scores"]["revisao"]["score"] is None
    assert "fora da nota" in rec["scores"]["revisao"]["basis"]
    assert rec["metrics"]["threads"] == 20 and rec["metrics"]["threads_resolved"] == 1.0
    assert dr.WEIGHTS["revisao"] == 0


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
    """ST-004/AC-3 + ST-010/AC-3: weights 25/20/15/0/15/10, renormalised over the scored dimensions."""
    rec = build(clean_prs("ana", 5))["ana"]
    sc = rec["scores"]
    scored = {d: sc[d]["score"] for d in sc if sc[d]["score"] is not None}
    assert set(scored) == {"correcao", "testes", "escopo"}
    total_w = sum(dr.WEIGHTS[d] for d in scored)
    expect = sum(dr.WEIGHTS[d] * s for d, s in scored.items()) / total_w
    assert abs(rec["overall"]["score"] - expect) < 0.01
    assert rec["overall"]["coverage"] == round(100 * total_w / sum(dr.WEIGHTS.values()))


def test_context_has_clean_prs_and_volume_confidence():
    """ST-010/AC-3: PRs without incident and a confidence label by volume are shown next to the score."""
    base = clean_prs("ana", 6)
    cards = [{"repo": "org/app", "id": "BUG-1", "root_cause": "PR #100"}]
    ctx = build(base, cards)["ana"]["context"]
    assert ctx["clean_prs"] == 5 and ctx["confianca_volume"] == "baixa"
    assert build(clean_prs("bia", 120, start=1000))["bia"]["context"]["confianca_volume"] == "alta"
