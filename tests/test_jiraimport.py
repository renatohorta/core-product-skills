"""cp-backlog --jira-import: a Jira CSV export into cards (ST-017)."""
from pathlib import Path

import pytest

from _shared import cards, jiraimport as ji
from test_ghkanban_plan import ctx  # noqa: F401

CSV = '''Summary,Issue key,Issue id,Issue Type,Status,Priority,Description,Parent,Sprint,Sprint
Portal do cliente,ACME-1,1,Epic,In Progress,High,"Acesso do cliente ao processo.",,,
Login com Google,ACME-2,2,Story,Done,Highest,"Entrar com a conta Google.",ACME-1,S1,S2
Tela de login,ACME-3,3,Sub-task,In Review,Medium,"Layout",ACME-2,,
Crash ao sair,ACME-4,4,Bug,To Do,Low,"Fecha sozinho.",ACME-2,,
Relatório solto,ACME-5,5,Task,Backlog,Lowest,"Sem épico.",,,
Subtarefa órfã,ACME-6,6,Sub-task,To Do,Low,"x",ACME-99,,
'''


@pytest.fixture
def csv_file(tmp_path):
    p = tmp_path / "jira.csv"
    p.write_text(CSV, encoding="utf-8")
    return p


def by_source(ctx):
    return {c.meta["source"]: c for c in cards.load_all(ctx).values() if c.meta.get("source")}


def test_dry_run_shows_the_plan_and_writes_nothing(ctx, csv_file):
    """ST-017/AC-1."""
    before = set(cards.load_all(ctx))
    lines = []
    ji.run(ctx, csv_file, out=lines.append)
    text = "\n".join(lines)
    assert "1 epic" in text and "2 story" in text and "1 bug" in text and "1 task" in text
    assert "sem épico" in text and "ACME-6" in text and "Nada foi escrito" in text
    assert set(cards.load_all(ctx)) == before


def test_apply_creates_cards_with_parent_column_priority_and_source(ctx, csv_file):
    ji.run(ctx, csv_file, yes=True, out=lambda *_: None)
    s = by_source(ctx)
    epic, story, task, bug, loose = (s[f"jira:ACME-{i}"] for i in (1, 2, 3, 4, 5))
    assert epic.type == "epic" and epic.status == "3-doing" and epic.meta["priority"] == "Must"
    assert story.meta["parent"] == epic.id and story.status == "7-done"
    assert task.meta["parent"] == story.id and task.status == "4-review"
    assert bug.type == "bug" and bug.meta["parent"] == story.id and bug.status == "2-todo"
    assert loose.type == "story" and cards.load_all(ctx)[loose.meta["parent"]].title.startswith("Importado do Jira")
    assert "a refinar" in task.body and f"{story.id}/AC-1" in task.body
    assert "jira:ACME-6" not in s


def test_reimport_does_not_duplicate(ctx, csv_file):
    """ST-017/AC-2."""
    ji.run(ctx, csv_file, yes=True, out=lambda *_: None)
    n = len(cards.load_all(ctx))
    lines = []
    ji.run(ctx, csv_file, yes=True, out=lines.append)
    assert len(cards.load_all(ctx)) == n and "nada novo" in "\n".join(lines)


def test_a_csv_without_the_expected_columns_is_a_clear_error(ctx, tmp_path):
    p = tmp_path / "x.csv"
    p.write_text("a,b\n1,2\n", encoding="utf-8")
    with pytest.raises(ji.JiraImportError, match="Issue key"):
        ji.run(ctx, p, out=lambda *_: None)


def test_a_portuguese_export_with_its_own_headers_and_statuses(ctx, tmp_path):
    """The real export is in pt-BR: Resumo, Chave da item, Tipo de item, Chave pai; statuses like Finalizado."""
    p = tmp_path / "pt.csv"
    p.write_text("Resumo,Chave da item,Tipo de item,Status,Prioridade,Descrição,Chave pai\n"
                 "Épico A,FT-1,Epic,Finalizado,Medium,d,\n"
                 "Tarefa A,FT-2,Tarefa,TO-DO,Highest,d,FT-1\n"
                 "Sub A,FT-3,Subtarefa,Revisar,Medium,d,FT-2\n"
                 "Sub B,FT-4,Subtarefa,BLOCK,Medium,d,FT-2\n", encoding="utf-8")
    ji.run(ctx, p, yes=True, out=lambda *_: None)
    s = by_source(ctx)
    assert s["jira:FT-1"].status == "7-done" and s["jira:FT-2"].status == "2-todo" and s["jira:FT-2"].meta["priority"] == "Must"
    assert s["jira:FT-3"].status == "4-review" and s["jira:FT-4"].status == "blocked"
    assert s["jira:FT-3"].meta["parent"] == s["jira:FT-2"].id


def test_open_only_keeps_what_is_not_done_and_the_parents_it_needs(ctx, tmp_path):
    """ST-017: a done story stays when an open sub-task hangs from it; a done leaf is left out."""
    p = tmp_path / "o.csv"
    p.write_text("Summary,Issue key,Issue Type,Status,Priority,Description,Parent\n"
                 "Epic A,ACME-1,Epic,Done,Medium,d,\n"
                 "Story A,ACME-2,Story,Done,Medium,d,ACME-1\n"
                 "Open sub,ACME-3,Sub-task,In Progress,Medium,d,ACME-2\n"
                 "Done story,ACME-4,Story,Done,Medium,d,ACME-1\n"
                 "Done epic,ACME-5,Epic,Done,Medium,d,\n", encoding="utf-8")
    ji.run(ctx, p, yes=True, open_only=True, out=lambda *_: None)
    assert set(by_source(ctx)) == {"jira:ACME-1", "jira:ACME-2", "jira:ACME-3"}
