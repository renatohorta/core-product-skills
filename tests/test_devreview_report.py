"""cp-operation-devreview reports, privacy and secret redaction (ST-005)."""
import json
from pathlib import Path

import pytest

from conftest import EXIT_OK, EXIT_USAGE
from test_devreview_collect import devreview, gh_env, node  # noqa: F401  (fixture reuse)
from _shared import devreview as dr

AWS = "AKIA" + "IOSFODNN7EXAMPLE"
PASSWORD_LINE = "pass" + "word=hunter2hunter2"


def rich(repo, n, author, title="feat: x", day=1, tests=True, **kw):
    nd = node(repo, n, author, merged=f"2026-11-{day:02d}T10:00:00Z", updated=f"2026-11-{day:02d}T10:00:00Z", title=title)
    nd["createdAt"] = f"2026-10-{(day % 27) + 1:02d}T10:00:00Z"
    files = [{"path": f"app/m{n}.py", "additions": 5, "deletions": 1}]
    if tests:
        files.append({"path": f"tests/test_m{n}.py", "additions": 5, "deletions": 0})
    nd["files"] = {"nodes": files}
    nd["body"] = "Descricao detalhada do PR com contexto suficiente. " * 3 + " TK-001"
    nd["reviewThreads"] = {"nodes": [{"isResolved": True, "comments": {"nodes": [{"author": {"login": "coderabbitai"}, "body": "x"}]}}] * 3}
    nd.update(kw)
    return nd


@pytest.fixture
def collected(gh_env, tmp_path, python_cmd):
    data = json.loads(Path(gh_env["_DATA"]).read_text())
    app = [rich("org/app", i, "ana", day=i) for i in range(1, 7)]
    app[0]["title"] = "feat: " + PASSWORD_LINE + " " + AWS
    app += [rich("org/app", 20, "bia", day=3), rich("org/app", 21, "bia", day=4)]
    app.append(rich("org/app", 30, "dependabot[bot]", typename="Bot"))
    app[-1]["author"] = {"login": "dependabot[bot]", "__typename": "Bot"}
    data["prs"] = {"org/app": {"merged": app, "unmerged": [], "open": []}}
    Path(gh_env["_DATA"]).write_text(json.dumps(data))
    out = tmp_path / "saida"
    r = devreview(["--collect", "--repo", "org/app", "--saida", str(out)], gh_env, python_cmd)
    assert r.returncode == EXIT_OK, r.stdout + r.stderr
    return gh_env, out


def report(collected, python_cmd, *extra):
    env, out = collected
    return devreview(["--report", "--saida", str(out), *extra], env, python_cmd), out


def test_report_writes_the_four_outputs_with_links(collected, python_cmd):
    """ST-005/AC-1: dev reports, organization, dados.json and metodo.md, evidence linked."""
    r, out = report(collected, python_cmd)
    assert r.returncode == EXIT_OK, r.stdout + r.stderr
    for name in ("ana.md", "bia.md", "organizacao.md", "dados.json", "metodo.md"):
        assert (out / name).is_file(), name
    ana = (out / "ana.md").read_text(encoding="utf-8")
    for label in ("Correção", "Testes que valem", "Escopo e clareza", "Revisão e colaboração",
                  "Segurança de operação", "Disciplina e regras"):
        assert label in ana
    assert "https://github.com/org/app/pull/" in ana
    data = json.loads((out / "dados.json").read_text(encoding="utf-8"))
    assert "ana" in data["autores"] and data["autores"]["ana"]["n_merged"] == 6


def test_under_five_prs_is_insufficient_sample(collected, python_cmd):
    """ST-005/AC-1 + ST-004/AC-2: bia has 2 PRs and gets no score."""
    r, out = report(collected, python_cmd)
    bia = (out / "bia.md").read_text(encoding="utf-8")
    assert "amostra insuficiente" in bia.lower()
    assert "Nota geral" not in bia


def test_bots_never_appear(collected, python_cmd):
    """ST-004/AC-2: no bot in any output."""
    r, out = report(collected, python_cmd)
    assert not (out / "dependabot[bot].md").exists()
    for f in out.glob("*.md"):
        assert "dependabot" not in f.read_text(encoding="utf-8")


def test_nothing_that_looks_like_a_secret_reaches_the_outputs(collected, python_cmd):
    """ST-005/AC-2: the key and the password in a PR title are redacted everywhere."""
    r, out = report(collected, python_cmd)
    for f in list(out.glob("*.md")) + [out / "dados.json"]:
        text = f.read_text(encoding="utf-8")
        assert AWS not in text and "hunter2hunter2" not in text, f.name


def test_no_ranking_by_default_then_ranking_warns_and_anonymizes(collected, python_cmd):
    """ST-005/AC-2: no ranking unless asked; --anonimizar swaps names for dev-NN."""
    r, out = report(collected, python_cmd)
    org = (out / "organizacao.md").read_text(encoding="utf-8")
    assert "Ranking" not in org and "ana" not in org.lower().split()
    r, out = report(collected, python_cmd, "--ranking")
    org = (out / "organizacao.md").read_text(encoding="utf-8")
    assert "Ranking" in org and "nunca" in org.lower() and "ana" in org
    r, out = report(collected, python_cmd, "--ranking", "--anonimizar")
    org = (out / "organizacao.md").read_text(encoding="utf-8")
    assert "dev-01" in org and "ana" not in org.split("Ranking", 1)[1]


def test_dev_report_has_summary_and_a_verifiable_plan(collected, python_cmd):
    """ST-005/AC-3: 3-line summary and 2 or 3 concrete actions."""
    r, out = report(collected, python_cmd)
    ana = (out / "ana.md").read_text(encoding="utf-8")
    summary = ana.split("## Resumo", 1)[1].split("##", 1)[0]
    assert sum(1 for l in summary.splitlines() if l.startswith("- ")) == 3
    plan = ana.split("## Plano de desenvolvimento", 1)[1].split("##", 1)[0]
    assert 2 <= sum(1 for l in plan.splitlines() if l.startswith("- [ ]")) <= 3


def test_method_states_window_and_blind_spots(collected, python_cmd):
    """ST-005/AC-1: metodo.md says what was and was not looked at."""
    r, out = report(collected, python_cmd)
    metodo = (out / "metodo.md").read_text(encoding="utf-8")
    assert "2026-09-02" in metodo and "2026-12-01" in metodo
    assert "pair programming" in metodo and "não vê" in metodo.lower()


def test_report_without_collect_is_a_clear_error(gh_env, tmp_path, python_cmd):
    """ST-005/AC-1: no cache -> exit 1 with the remedy."""
    r = devreview(["--report", "--saida", str(tmp_path / "vazio")], gh_env, python_cmd)
    assert r.returncode == EXIT_USAGE and "--collect" in r.stdout


def test_redact_and_has_secret():
    """ST-005/AC-2: the detector catches keys, tokens, private keys and password assignments."""
    samples = [AWS, "gh" + "p_" + "a" * 36, "-----BEGIN RSA PRIVATE" + " KEY-----", PASSWORD_LINE,
               "api_key: " + "x" * 12]
    for s in samples:
        assert dr.has_secret(s), s
        assert "[REDACTED]" in dr.redact(f"antes {s} depois")
    assert not dr.has_secret("feat: nova tela de login")
    assert dr.redact("feat: nova tela de login") == "feat: nova tela de login"


def test_dev_report_has_the_month_by_month_score_table(collected, python_cmd):
    """ST-009/AC-3: ana's six PRs are all from November, so that month carries a score and says how many PRs."""
    r, out = report(collected, python_cmd)
    ana = (out / "ana.md").read_text(encoding="utf-8")
    section = ana.split("## Nota mês a mês", 1)[1].split("\n## ", 1)[0]
    row = next(l for l in section.splitlines() if l.startswith("| 2026-11 |"))
    assert "| 6 |" in row and "n/d" not in row.split("|")[3]
    assert "Abaixo de 5 PRs" in section and "leitura do período" in section
