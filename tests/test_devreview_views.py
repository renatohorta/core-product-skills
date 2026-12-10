"""cp-operation-devreview --views: per dev, team, repository and month (ST-008)."""
import csv
import io
import json
from pathlib import Path

import pytest

from conftest import EXIT_OK, EXIT_USAGE
from test_devreview_collect import devreview, gh_env, node  # noqa: F401  (fixture reuse)
from test_devreview_report import AWS, rich
from _shared import devreview as dr

OCT = {"mergedAt": "2026-10-05T10:00:00Z", "closedAt": "2026-10-05T10:00:00Z", "updatedAt": "2026-10-05T10:00:00Z"}


@pytest.fixture
def views_world(gh_env, tmp_path, python_cmd):
    data = json.loads(Path(gh_env["_DATA"]).read_text())
    app = [rich("org/app", i, "ana", day=i + 3, **(OCT if i <= 3 else {})) for i in range(1, 7)]
    revert = rich("org/app", 50, "caio", day=20, title='Revert "feat: x"')
    lib = [rich("org/lib", 100 + i, "bia", day=i + 8) for i in range(5)] + [rich("org/lib", 200, "eva", day=9)]
    data["prs"] = {"org/app": {"merged": app + [revert], "unmerged": [], "open": []},
                   "org/lib": {"merged": lib, "unmerged": [], "open": []}}
    data["kanban"] = {}
    data["teams"] = [{"slug": "engenharia", "name": "Engenharia"}, {"slug": "backend", "name": "Backend"}]
    data["team_members"] = {"engenharia": ["ana", "bia", "caio"], "backend": ["ana"]}
    Path(gh_env["_DATA"]).write_text(json.dumps(data))
    out = tmp_path / "saida"
    r = devreview(["--collect", "--org", "org", "--saida", str(out)], gh_env, python_cmd)
    assert r.returncode == EXIT_OK, r.stdout + r.stderr
    return gh_env, out


def views(world, python_cmd, *extra):
    env, out = world
    return devreview(["--views", "--saida", str(out), *extra], env, python_cmd), out / "visoes"


def table(path):
    return list(csv.DictReader(io.StringIO(path.read_text(encoding="utf-8"))))


def test_views_write_the_dashboard_and_every_csv(views_world, python_cmd):
    """ST-008/AC-1: one self-contained page plus a CSV per cut."""
    r, v = views(views_world, python_cmd, "--times", "github")
    assert r.returncode == EXIT_OK, r.stdout + r.stderr
    for name in ("index.html", "por_dev.csv", "por_time.csv", "por_repo.csv", "por_mes.csv",
                 "dev_mes.csv", "repo_mes.csv", "time_mes.csv"):
        assert (v / name).is_file(), name
    html = (v / "index.html").read_text(encoding="utf-8")
    for label in ("Visão geral", "Mês a mês", "Por repositório", "Por dev", "Por time"):
        assert label in html
    assert "<script src" not in html and "<link" not in html     # no external dependency
    assert 'src="http' not in html and "url(http" not in html


def report_json(path):
    html = path.read_text(encoding="utf-8")
    start = html.index('id="dados">') + len('id="dados">')
    return json.loads(html[start:html.index("</script>", start)].replace("<\\/", "</"))


def test_report_embeds_the_data_the_page_needs(views_world, python_cmd):
    """ST-008/AC-1: dev, team, repository and month data are embedded, with the neutral palette in the page."""
    r, v = views(views_world, python_cmd, "--times", "github")
    data = report_json(v / "index.html")
    assert set(data) >= {"meta", "meses", "org", "mes", "devs", "times", "repos"}
    assert data["meses"] == ["2026-10", "2026-11"]
    assert {d["login"] for d in data["devs"]} == {"ana", "bia", "caio", "eva"}
    ana = next(d for d in data["devs"] if d["login"] == "ana")
    assert ana["time"] == "backend" and ana["meses"]["2026-10"] == [3, 0]
    assert set(ana["notas"]) == set(dr.DIMENSIONS)
    assert {t["nome"] for t in data["times"]} == {"backend", "engenharia", "sem time"}
    assert data["org"]["prs_merged"] == 13
    html = (v / "index.html").read_text(encoding="utf-8")
    assert "#2563eb" in html and "Segoe UI" in html           # neutral blue and system font


def test_report_data_cannot_break_out_of_its_script_tag():
    """ST-008/AC-3: `</script>` inside a value is neutralised."""
    out = dr.render_report("<script>/*__DADOS__*/</script>", {"x": "</script><b>"})
    assert out.count("</script>") == 1


def test_template_javascript_is_syntactically_valid(views_world, python_cmd):
    """ST-008/AC-1: the inline script parses (skipped when node is not installed)."""
    import shutil
    import subprocess
    node = shutil.which("node")
    if not node:
        pytest.skip("node not installed")
    r, v = views(views_world, python_cmd)
    html = (v / "index.html").read_text(encoding="utf-8")
    start = html.rindex("<script>") + len("<script>")
    js = html[start:html.rindex("</script>")]
    f = v.parent / "check.js"
    f.write_text(js, encoding="utf-8")
    p = subprocess.run([node, "--check", str(f)], capture_output=True, text=True)
    assert p.returncode == 0, p.stderr


def test_monthly_view_counts_by_merge_month_with_incidents(views_world, python_cmd):
    """ST-008/AC-3: Oct has 3 merged PRs and no incident; Nov has the revert and the reverted PR counted once."""
    r, v = views(views_world, python_cmd)
    rows = {row["mes"]: row for row in table(v / "por_mes.csv")}
    assert set(rows) == {"2026-10", "2026-11"}
    assert rows["2026-10"]["prs_merged"] == "3" and rows["2026-10"]["incidentes"] == "0"
    assert rows["2026-11"]["prs_merged"] == "10" and rows["2026-11"]["incidentes"] == "1"
    assert float(rows["2026-11"]["codigo_com_teste"]) > 0.5


def test_repository_view(views_world, python_cmd):
    """ST-008/AC-1: per repository totals and incidents."""
    r, v = views(views_world, python_cmd)
    rows = {row["repositorio"]: row for row in table(v / "por_repo.csv")}
    assert rows["org/app"]["prs_merged"] == "7" and rows["org/app"]["incidentes"] == "1"
    assert rows["org/lib"]["prs_merged"] == "6" and rows["org/lib"]["autores"] == "2"
    cross = {(row["repositorio"], row["mes"]): row for row in table(v / "repo_mes.csv")}
    assert cross[("org/app", "2026-10")]["prs_merged"] == "3"


def test_team_view_uses_the_smallest_team_as_primary_and_a_bucket_for_the_rest(views_world, python_cmd):
    """ST-008/AC-2: ana counts once, in backend; eva has no team."""
    r, v = views(views_world, python_cmd, "--times", "github")
    teams = {row["time"]: row for row in table(v / "por_time.csv")}
    assert teams["backend"]["prs_merged"] == "6"
    assert teams["engenharia"]["prs_merged"] == "6"          # bia 5 + caio 1
    assert teams["sem time"]["prs_merged"] == "1"
    devs = {row["login"]: row for row in table(v / "por_dev.csv")}
    assert devs["ana"]["time"] == "backend" and "engenharia" in devs["ana"]["todos_os_times"]
    assert devs["eva"]["time"] == "sem time"
    assert (v.parent / "times.json").is_file()


def test_times_from_a_file_and_no_times(views_world, python_cmd, tmp_path):
    """ST-008/AC-2: a JSON file works; without any team source everyone is 'sem time'."""
    f = tmp_path / "times.json"
    f.write_text(json.dumps({"produto": ["ana", "bia"]}), encoding="utf-8")
    r, v = views(views_world, python_cmd, "--times", str(f))
    assert {row["time"] for row in table(v / "por_time.csv")} == {"produto", "sem time"}
    env, out = views_world
    (out / "times.json").unlink()
    r, v = views(views_world, python_cmd)
    assert {row["time"] for row in table(v / "por_time.csv")} == {"sem time"}


def test_dev_view_has_scores_and_is_alphabetical_unless_ranking(views_world, python_cmd):
    """ST-008/AC-3: no ranking by default; --ranking sorts by overall score."""
    r, v = views(views_world, python_cmd)
    logins = [row["login"] for row in table(v / "por_dev.csv")]
    assert logins == sorted(logins)
    ana = next(row for row in table(v / "por_dev.csv") if row["login"] == "ana")
    assert ana["amostra_insuficiente"] == "nao" and ana["nota_geral"] != ""
    eva = next(row for row in table(v / "por_dev.csv") if row["login"] == "eva")
    assert eva["amostra_insuficiente"] == "sim" and eva["nota_geral"] == ""
    r, v = views(views_world, python_cmd, "--ranking")
    scored = [row for row in table(v / "por_dev.csv") if row["nota_geral"]]
    notes = [float(row["nota_geral"]) for row in scored]
    assert notes == sorted(notes, reverse=True)


def test_dev_month_cross(views_world, python_cmd):
    """ST-008/AC-1: dev x month shows the PRs of each month."""
    r, v = views(views_world, python_cmd)
    cross = {(row["login"], row["mes"]): row for row in table(v / "dev_mes.csv")}
    assert cross[("ana", "2026-10")]["prs_merged"] == "3" and cross[("ana", "2026-11")]["prs_merged"] == "3"
    assert cross[("caio", "2026-11")]["incidentes"] == "0"


def test_anonymize_hides_logins_in_html_and_csv(views_world, python_cmd):
    """ST-008/AC-3: --anonimizar swaps every login for dev-NN."""
    r, v = views(views_world, python_cmd, "--anonimizar", "--times", "github")
    text = "".join(f.read_text(encoding="utf-8") for f in v.iterdir())
    for login in ("ana", "bia", "caio", "eva"):
        assert f",{login}," not in text and f">{login}<" not in text and f"\n{login}," not in text
    assert "dev-01" in text


def test_views_without_cache_is_a_clear_error(gh_env, tmp_path, python_cmd):
    """ST-008/AC-1: no cache -> exit 1 with the remedy."""
    r = devreview(["--views", "--saida", str(tmp_path / "vazio")], gh_env, python_cmd)
    assert r.returncode == EXIT_USAGE and "--collect" in r.stdout


def test_nothing_secret_in_views(views_world, python_cmd):
    """ST-008/AC-3: no secret value in any view file."""
    r, v = views(views_world, python_cmd)
    assert all(AWS not in f.read_text(encoding="utf-8") for f in v.iterdir())


def test_aggregate_buckets_unit():
    """ST-008/AC-2: bucket_metrics on an empty list is all zeros, not a crash."""
    m = dr.bucket_metrics([], {})
    assert m["prs_merged"] == 0 and m["incidentes"] == 0 and m["ttm_mediana_h"] is None


def test_old_open_prs_do_not_create_months_outside_the_window():
    """ST-008/AC-3: an open PR from 2024 stays in the repository/dev cuts but not in the monthly ones."""
    from test_devreview_signals import pr
    old = dict(pr(1, "ana", state="open"), created="2024-04-01T00:00:00Z")
    fresh = pr(2, "ana", merged_days=0)               # merged 2026-10-01
    tables = dr.view_tables({}, [old, fresh], {}, {}, window=("2026-07-01", "2026-12-31"))
    assert [r[0] for r in tables["por_mes"][1]] == ["2026-10"]
    assert {r[0] for r in tables["por_repo"][1]} == {"org/app"}
    assert tables["por_repo"][1][0][3] == 1            # prs_abertos still counts the old open PR


# ─── monthly scores (ST-009) ───────────────────────────────────────────────

def test_monthly_scores_use_only_the_months_prs_and_the_five_pr_minimum():
    """ST-009/AC-1: 5 PRs in Oct score; 3 in Nov do not alone, but the cumulative score covers all 8."""
    from datetime import datetime
    from test_devreview_signals import pr
    prs = [pr(i, "ana", merged_days=i % 28, files=("app/a.py", "tests/test_a.py")) for i in range(1, 6)]     # Oct
    prs += [pr(10 + i, "ana", merged_days=40 + i, files=("app/a.py", "tests/test_a.py")) for i in range(3)]   # Nov
    out = dr.monthly_scores(prs, {}, ["2026-10", "2026-11"], datetime(2026, 12, 1))["ana"]
    assert out["2026-10"]["mes"]["n"] == 5 and out["2026-10"]["mes"]["nota"] is not None
    assert out["2026-11"]["mes"]["n"] == 3 and out["2026-11"]["mes"]["nota"] is None
    assert out["2026-11"]["acum"]["n"] == 8 and out["2026-11"]["acum"]["nota"] is not None
    n = out["2026-10"]["mes"]["notas"]
    assert set(n) == {"correcao", "testes", "escopo", "operacao", "disciplina"}
    assert n["operacao"] is None and n["disciplina"] is None        # no deep read yet: automatic dimensions only


def test_report_and_csv_carry_the_monthly_scores(views_world, python_cmd):
    """ST-009/AC-1/AC-3: ana has 3+3 PRs (no monthly score, cumulative from Nov); bia has 5 in Nov."""
    r, v = views(views_world, python_cmd)
    rows = {(row["login"], row["mes"]): row for row in table(v / "nota_dev_mes.csv")}
    assert rows[("ana", "2026-10")]["nota_mes"] == "" and rows[("ana", "2026-10")]["prs_mes"] == "3"
    assert rows[("ana", "2026-11")]["nota_mes"] == "" and rows[("ana", "2026-11")]["nota_acumulada"] != ""
    assert rows[("ana", "2026-11")]["prs_acumulados"] == "6"
    assert rows[("bia", "2026-11")]["nota_mes"] != "" and rows[("bia", "2026-11")]["prs_mes"] == "5"
    data = report_json(v / "index.html")
    ana = next(d for d in data["devs"] if d["login"] == "ana")
    assert ana["nota_mes"]["2026-11"]["nota"] is None and ana["nota_acum"]["2026-11"]["nota"] is not None
    assert [m["mes"] for m in data["nota_media_mes"]] == data["meses"]
    assert data["nota_media_mes"][-1]["devs"] >= 1


# ─── people who opened PRs vs PRs opened, month by month ───────────────────

def test_opened_by_month_counts_prs_created_and_distinct_people_without_bots():
    """A PR counts in the month it was OPENED (whatever happened to it later); bots do not count as people."""
    from test_devreview_signals import pr
    a = dict(pr(1, "ana"), created="2026-03-02T10:00:00Z")
    b = dict(pr(2, "ana", state="closed"), created="2026-03-20T10:00:00Z")
    c = dict(pr(3, "bia", state="open"), created="2026-03-25T10:00:00Z")
    d = dict(pr(4, "ana"), created="2026-05-01T10:00:00Z")
    bot = dict(pr(5, "dependabot[bot]"), created="2026-03-05T10:00:00Z", author_is_bot=True)
    before = dict(pr(6, "caio"), created="2025-12-30T10:00:00Z")
    rows = dr.opened_by_month([a, b, c, d, bot, before], "2026-01-01", "2026-06-30")
    assert [r["mes"] for r in rows] == ["2026-01", "2026-02", "2026-03", "2026-04", "2026-05", "2026-06"]
    by = {r["mes"]: r for r in rows}
    assert (by["2026-03"]["prs_abertos"], by["2026-03"]["pessoas"]) == (3, 2)       # ana x2 and bia; the bot is out
    assert (by["2026-05"]["prs_abertos"], by["2026-05"]["pessoas"]) == (1, 1)
    assert (by["2026-01"]["prs_abertos"], by["2026-01"]["pessoas"]) == (0, 0)       # empty months are kept
    assert sum(r["prs_abertos"] for r in rows) == 4                                  # the Dec/2025 PR is outside


def test_report_and_csv_carry_people_and_opened_prs_by_month(views_world, python_cmd):
    """The overview chart and a CSV: PRs opened vs people who opened them, per month of the window."""
    r, v = views(views_world, python_cmd)
    data = report_json(v / "index.html")
    by = {m["mes"]: m for m in data["abertos_mes"]}
    assert [m["mes"] for m in data["abertos_mes"]] == ["2026-09", "2026-10", "2026-11", "2026-12"]
    assert by["2026-10"]["prs_abertos"] == 13 and by["2026-10"]["pessoas"] == 4
    assert by["2026-09"] == {"mes": "2026-09", "prs_abertos": 0, "pessoas": 0}
    rows = {row["mes"]: row for row in table(v / "abertos_pessoas_mes.csv")}
    assert rows["2026-10"]["prs_abertos"] == "13" and rows["2026-10"]["pessoas"] == "4"
    assert rows["2026-10"]["prs_por_pessoa"] == "3.25"
