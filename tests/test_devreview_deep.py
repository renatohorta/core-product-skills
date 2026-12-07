"""cp-operation-devreview deep read: --sample, --record, scoring and --contest (ST-006, ST-007)."""
import json
from pathlib import Path

import pytest

from conftest import EXIT_OK, EXIT_USAGE
from test_devreview_collect import devreview, gh_env, node  # noqa: F401  (fixture reuse)
from test_devreview_report import rich
from _shared import devreview as dr

SECRET = "AKIA" + "IOSFODNN7EXAMPLE"


@pytest.fixture
def world(gh_env, tmp_path, python_cmd):
    data = json.loads(Path(gh_env["_DATA"]).read_text())
    app = [rich("org/app", i, "zelda", day=i, title="fix: ajuste" if i % 2 else "feat: nova") for i in range(1, 8)]
    app += [rich("org/app", 20 + i, "ximena", day=i + 1) for i in range(6)]
    app.append(rich("org/app", 40, "zelda", day=8, title='Revert "feat: nova"'))
    data["prs"] = {"org/app": {"merged": app, "unmerged": [], "open": []}}
    data["kanban"] = {}
    Path(gh_env["_DATA"]).write_text(json.dumps(data))
    out = tmp_path / "saida"
    r = devreview(["--collect", "--repo", "org/app", "--saida", str(out)], gh_env, python_cmd)
    assert r.returncode == EXIT_OK, r.stdout + r.stderr
    return gh_env, out


def run(world, python_cmd, *args):
    env, out = world
    return devreview([*args, "--saida", str(out)], env, python_cmd)


def review(pr, **kw):
    base = {"repo": "org/app", "pr": pr, "veredito_spec": "entregou", "veredito_qualidade": "aprovado",
            "achados": [], "testes": {"tem_teste": True, "falharia_sem_a_mudanca": "sim", "regressao_do_bug": "n/a"},
            "operacao": {"migracao_segura": "n/a", "controle": "n/a", "modo_de_teste": "n/a", "plano_de_volta": "n/a"},
            "confianca": "alta"}
    base.update(kw)
    return base


def finding(sev="alto", dim="correcao", verif="confirmado", **kw):
    f = {"severidade": sev, "dimensao": dim, "arquivo": "app/a.py", "linha": 3,
         "descricao": "condição invertida no caso vazio", "evidencia": "if not x: return y"}
    if verif:
        f["verificacao"] = verif
    f.update(kw)
    return f


def record(world, python_cmd, reviews):
    env, out = world
    f = out.parent / "leituras-in.json"
    f.write_text(json.dumps(reviews), encoding="utf-8")
    return run(world, python_cmd, "--record", str(f))


# ─── --sample ──────────────────────────────────────────────────────────────

def test_sample_hides_the_author_and_gives_the_schema(world, python_cmd):
    """ST-007/AC-1: the reviewer packet never shows who wrote the PR, and states the JSON schema."""
    r = run(world, python_cmd, "--sample")
    assert r.returncode == EXIT_OK, r.stdout + r.stderr
    assert "org/app#" in r.stdout
    assert "zelda" not in r.stdout and "ximena" not in r.stdout
    for key in ("veredito_spec", "veredito_qualidade", "achados", "falharia_sem_a_mudanca", "verificacao", "confianca"):
        assert key in r.stdout
    assert "--diff" in r.stdout and "gh pr diff" not in r.stdout


def test_sample_respects_per_author_cap_and_always_includes_flagged_prs(world, python_cmd):
    """ST-007/AC-1: --amostra caps each author, but a reverted PR is always read."""
    r = run(world, python_cmd, "--sample", "--amostra", "2")
    lines = [l for l in r.stdout.splitlines() if l.startswith("- org/app#")]
    assert 4 <= len(lines) <= 5      # 2 + 2, plus the PR that was reverted
    flagged = [l for l in lines if "revertido" in l.lower()]
    assert len(flagged) == 1


def test_sample_is_deterministic_and_honors_max_prs(world, python_cmd):
    """ST-007/AC-1: same input, same sample; --max-prs is the cost brake."""
    a = run(world, python_cmd, "--sample", "--max-prs", "3").stdout
    b = run(world, python_cmd, "--sample", "--max-prs", "3").stdout
    assert a == b
    assert len([l for l in a.splitlines() if l.startswith("- org/app#")]) == 3


# ─── --record ──────────────────────────────────────────────────────────────

def test_record_validates_and_nothing_is_written_when_invalid(world, python_cmd):
    """ST-007/AC-2: a malformed review is rejected with the reasons, exit 1, nothing stored."""
    _, out = world
    bad = review(1)
    bad["veredito_spec"] = "talvez"
    del bad["testes"]
    r = record(world, python_cmd, [bad])
    assert r.returncode == EXIT_USAGE
    assert "veredito_spec" in r.stdout and "testes" in r.stdout
    assert not (out / "leituras.json").exists()


def test_record_requires_verification_of_critical_and_high_findings(world, python_cmd):
    """ST-007/AC-2: critico/alto without `verificacao` is refused; medio/baixo does not need it."""
    _, out = world
    r = record(world, python_cmd, [review(1, achados=[finding("critico", verif=None)])])
    assert r.returncode == EXIT_USAGE and "verificacao" in r.stdout
    r = record(world, python_cmd, [review(1, achados=[finding("medio", verif=None)])])
    assert r.returncode == EXIT_OK, r.stdout


def test_record_rejects_a_pr_that_was_not_collected(world, python_cmd):
    """ST-007/AC-2: a verdict for an unknown PR is an error, not a silent skip."""
    r = record(world, python_cmd, [review(999)])
    assert r.returncode == EXIT_USAGE and "org/app#999" in r.stdout


def test_record_redacts_secrets_in_the_evidence(world, python_cmd):
    """ST-007/AC-2: evidence is stored without the secret value."""
    _, out = world
    r = record(world, python_cmd, [review(1, achados=[finding("medio", verif=None, evidencia="key = " + SECRET)])])
    assert r.returncode == EXIT_OK
    assert SECRET not in (out / "leituras.json").read_text(encoding="utf-8")


def test_recording_again_replaces_the_review_of_the_same_pr(world, python_cmd):
    """ST-007/AC-2: idempotent per PR."""
    _, out = world
    record(world, python_cmd, [review(1, confianca="baixa")])
    record(world, python_cmd, [review(1, confianca="alta")])
    stored = json.loads((out / "leituras.json").read_text(encoding="utf-8"))
    assert len(stored) == 1 and stored[0]["confianca"] == "alta"


# ─── effect on the report ──────────────────────────────────────────────────

def report_text(world, python_cmd, who="zelda", *extra):
    r = run(world, python_cmd, "--report", *extra)
    assert r.returncode == EXIT_OK, r.stdout + r.stderr
    return (world[1] / f"{who}.md").read_text(encoding="utf-8")


def score_value(text, label):
    cell = score_row(text, label).split('|')[2].strip()
    return float(cell)


def score_row(text, label):
    return next(l for l in text.splitlines() if l.startswith(f"| {label} |"))


def test_deep_read_fills_the_dimensions_that_need_a_reader(world, python_cmd):
    """ST-007/AC-3: operation safety and discipline get a score only after the deep read."""
    before = report_text(world, python_cmd)
    assert "sem evidência suficiente" in score_row(before, "Segurança de operação")
    reviews = [review(i, operacao={"migracao_segura": "sim", "controle": "sim", "modo_de_teste": "sim",
                                   "plano_de_volta": "sim"}) for i in (1, 2, 3)]
    record(world, python_cmd, reviews)
    after = report_text(world, python_cmd)
    assert "| 5.0 |" in score_row(after, "Segurança de operação")
    assert "| 5.0 |" in score_row(after, "Disciplina e regras")
    assert "| 5.0 |" in score_row(after, "Testes que valem")


def test_only_confirmed_serious_findings_count_and_lower_the_score_by_rate(world, python_cmd):
    """ST-007/AC-2/AC-3 + rubric v2: no cap; a confirmed critical lowers Correção in proportion to the PRs read;
    a refuted one is dropped; a plausible one is 'a confirmar' and costs nothing."""
    base = [review(i) for i in (1, 2, 3)]
    record(world, python_cmd, base)
    clean = score_value(report_text(world, python_cmd), "Correção")
    record(world, python_cmd, [
        review(1, achados=[finding("critico", verif="confirmado", descricao="apaga linhas sem filtro")]),
        review(2, achados=[finding("alto", verif="refutado", descricao="falso alarme refutado")]),
        review(3, achados=[finding("alto", verif="plausivel", descricao="possível corrida")])])
    text = report_text(world, python_cmd)
    assert score_value(text, "Correção") < clean - 0.5
    assert "apaga linhas sem filtro" in text
    assert "falso alarme refutado" not in text
    assert "A confirmar" in text and "possível corrida" in text
    assert "org/app#1:1" in text


def test_one_finding_in_many_reads_costs_less_than_in_few(world, python_cmd):
    """Rubric v2: the penalty is a rate per PR read, so the same finding weighs less with a bigger sample."""
    f = finding("alto", verif="confirmado")
    record(world, python_cmd, [review(1, achados=[f]), review(2), review(3)])
    few = score_value(report_text(world, python_cmd), "Correção")
    record(world, python_cmd, [review(i) for i in (4, 5, 6, 7)])
    many = score_value(report_text(world, python_cmd), "Correção")
    assert many > few


def test_a_medium_finding_does_not_cap_the_score_at_four():
    """Rubric v2: the old rule capped a dev at 4 for any medium finding; now a clean sample can stay near the top."""
    from datetime import datetime
    from test_devreview_metrics import build, clean_prs
    prs = clean_prs("ana", 5)
    records = build(prs)
    reviews = [review(p["number"]) for p in prs]
    reviews[0]["achados"] = [finding("medio", verif=None)]
    dr.apply_deep(records, prs, reviews, [])
    assert records["ana"]["scores"]["correcao"]["score"] > 4.5


def test_tests_that_do_not_apply_are_left_out_of_the_tests_score(world, python_cmd):
    """Rubric v2: CI, Dockerfile and docs PRs answer n/a and do not count as 'no test'."""
    na = {"tem_teste": False, "falharia_sem_a_mudanca": "n/a", "regressao_do_bug": "n/a"}
    record(world, python_cmd, [review(1), review(2), review(3), review(4, testes=na), review(5, testes=na)])
    assert score_value(report_text(world, python_cmd), "Testes que valem") == 5.0


def test_tests_that_would_not_fail_without_the_change_lower_the_tests_score(world, python_cmd):
    """ST-007/AC-3: the deep read replaces the presence-only estimate."""
    weak = {"tem_teste": True, "falharia_sem_a_mudanca": "nao", "regressao_do_bug": "nao"}
    record(world, python_cmd, [review(i, testes=weak) for i in (1, 2, 3)])
    assert "| 1.0 |" in score_row(report_text(world, python_cmd), "Testes que valem")


def test_confidence_is_reported(world, python_cmd):
    """ST-007/AC-3: the average confidence of the reads is shown."""
    record(world, python_cmd, [review(i, confianca="baixa") for i in (1, 2, 3)])
    assert "baixa" in score_row(report_text(world, python_cmd), "Disciplina e regras")


# ─── --contest ─────────────────────────────────────────────────────────────

def test_accepted_contestation_removes_the_finding_and_is_logged(world, python_cmd):
    """ST-006/AC-1: an accepted contestation drops the finding next report and shows in metodo.md."""
    record(world, python_cmd, [review(1, achados=[finding("critico", verif="confirmado", descricao="achado contestado")]),
                               review(2), review(3)])
    with_finding = report_text(world, python_cmd)
    assert "achado contestado" in with_finding
    r = run(world, python_cmd, "--contest", "org/app#1:1", "--reason", "o filtro existe na camada de cima")
    assert r.returncode == EXIT_OK, r.stdout
    text = report_text(world, python_cmd)
    assert "achado contestado" not in text
    assert score_value(text, "Correção") > score_value(with_finding, "Correção")
    metodo = (world[1] / "metodo.md").read_text(encoding="utf-8")
    assert "org/app#1:1" in metodo and "o filtro existe na camada de cima" in metodo


def test_rejected_contestation_keeps_the_finding(world, python_cmd):
    """ST-006/AC-1: --rejeitada records the contestation but the finding stays."""
    record(world, python_cmd, [review(1, achados=[finding("critico", verif="confirmado", descricao="achado mantido")])])
    run(world, python_cmd, "--contest", "org/app#1:1", "--reason", "discordo", "--rejeitada")
    assert "achado mantido" in report_text(world, python_cmd)


def test_contesting_an_unknown_finding_or_without_reason_fails(world, python_cmd):
    """ST-006/AC-1: the id must exist and a reason is required."""
    record(world, python_cmd, [review(1, achados=[finding("medio", verif=None)])])
    assert run(world, python_cmd, "--contest", "org/app#9:9", "--reason", "x" * 20).returncode == EXIT_USAGE
    assert run(world, python_cmd, "--contest", "org/app#1:1").returncode == EXIT_USAGE


def test_validate_review_unit():
    """ST-007/AC-2: the validator lists every problem."""
    errs = dr.validate_review({"repo": "o/r"})
    assert any("pr" in e for e in errs) and any("achados" in e for e in errs)
    assert dr.validate_review(review(1)) == []


# ─── monthly scores must be comparable with the overall one ────────────────

def test_monthly_score_matches_the_overall_when_one_month_holds_everything():
    """A dev whose PRs are all in one month has the same score in that month as overall (deep read included)."""
    from datetime import datetime
    from test_devreview_metrics import build, clean_prs
    prs = clean_prs("ana", 6)
    reviews = []
    for p in prs:
        r = review(p["number"], operacao={"migracao_segura": "sim", "controle": "sim", "modo_de_teste": "sim", "plano_de_volta": "sim"})
        reviews.append(r)
    reviews[0]["achados"] = [finding("alto", verif="confirmado")]
    records = build(prs)
    out = dr.apply_deep(records, prs, reviews, [])
    months = sorted({dr.month_of(p) for p in prs})
    assert len(months) == 1
    scores = dr.monthly_scores(prs, {}, months, datetime(2026, 12, 1), adjust={l: v["ajuste"] for l, v in out.items()})
    cell = scores["ana"][months[0]]["mes"]
    assert cell["nota"] is not None and abs(cell["nota"] - records["ana"]["overall"]["score"]) < 0.05
    assert cell["cobertura"] == records["ana"]["overall"]["coverage"]
    assert set(cell["notas"]) == {"correcao", "testes", "escopo", "operacao", "disciplina"}


def test_monthly_score_can_pass_four_when_the_deep_read_is_strong():
    """The old monthly series was automatic only (Testes capped at 4); with the deep read in it can reach the top."""
    from datetime import datetime
    from test_devreview_metrics import build, clean_prs
    prs = clean_prs("ana", 6)
    reviews = [review(p["number"], operacao={"migracao_segura": "sim", "controle": "sim", "modo_de_teste": "sim", "plano_de_volta": "sim"}) for p in prs]
    records = build(prs)
    out = dr.apply_deep(records, prs, reviews, [])
    months = sorted({dr.month_of(p) for p in prs})
    cell = dr.monthly_scores(prs, {}, months, datetime(2026, 12, 1), adjust={l: v["ajuste"] for l, v in out.items()})["ana"][months[0]]["mes"]
    assert cell["nota"] > 4.0
