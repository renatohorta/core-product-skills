"""cp-backlog --github-templates (ST-018)."""
import pytest

from conftest import EXIT_OK, EXIT_USAGE
from test_context_persistence import run_skill


def test_dry_run_lists_and_writes_nothing(ctx_env, tmp_path, python_cmd):
    """ST-018/AC-1."""
    r = run_skill("cp-backlog", ["--github-templates", str(tmp_path)], ctx_env, python_cmd)
    assert r.returncode == EXIT_OK, r.stdout + r.stderr
    assert "ISSUE_TEMPLATE/bug.yml" in r.stdout and "pull_request_template.md" in r.stdout and "--owners" in r.stdout
    assert not (tmp_path / ".github").exists()


def test_apply_copies_files_fills_owners_and_never_overwrites(ctx_env, tmp_path, python_cmd):
    (tmp_path / ".github").mkdir()
    (tmp_path / ".github" / "pull_request_template.md").write_text("meu template")
    r = run_skill("cp-backlog", ["--github-templates", str(tmp_path), "--owners", "@renatohorta,@org/tech", "--yes"], ctx_env, python_cmd)
    assert r.returncode == EXIT_OK, r.stdout + r.stderr
    gh = tmp_path / ".github"
    assert (gh / "pull_request_template.md").read_text() == "meu template"
    assert (gh / "ISSUE_TEMPLATE" / "ideia.yml").is_file()
    owners = (gh / "CODEOWNERS").read_text()
    assert "@renatohorta @org/tech" in owners and "@OWNER" not in owners


def test_codeowners_is_skipped_without_owners_and_a_bad_owner_is_refused(ctx_env, tmp_path, python_cmd):
    r = run_skill("cp-backlog", ["--github-templates", str(tmp_path), "--yes"], ctx_env, python_cmd)
    assert r.returncode == EXIT_OK and not (tmp_path / ".github" / "CODEOWNERS").exists()
    r = run_skill("cp-backlog", ["--github-templates", str(tmp_path), "--owners", "joao", "--yes"], ctx_env, python_cmd)
    assert r.returncode != EXIT_OK and "invalid owner" in r.stdout + r.stderr
