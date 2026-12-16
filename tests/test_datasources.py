"""cp-analytics external sources: Google Sheets and Metabase, read-only, with a receipt (ADR-0031)."""
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

from conftest import EXIT_NEEDS_CONSENT, EXIT_OK, EXIT_USAGE
from test_context_persistence import run_skill

from _shared import datasources as ds

KEY = "mb_secret_value_123456"
TOKEN = "ya29.token_value_654321"
SID = "1AbCdEfGhIjKlMnOpQrStUvWxYz0123456789"
ROWS = [{"segment": "paid", "period": "before", "numerator": 40, "denominator": 1000},
        {"segment": "paid", "period": "after", "numerator": 80, "denominator": 2000},
        {"segment": "organic", "period": "before", "numerator": 400, "denominator": 4000},
        {"segment": "organic", "period": "after", "numerator": 400, "denominator": 4000}]
SHEET_CSV = "segment,period,numerator,denominator\npaid,before,40,1000\npaid,after,80,2000\n"


class Handler(BaseHTTPRequestHandler):
    seen = []

    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype="application/json", headers=()):
        data = body if isinstance(body, bytes) else body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        for k, v in headers:
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        Handler.seen.append(("POST", self.path, self.headers.get("X-API-KEY")))
        length = int(self.headers.get("Content-Length") or 0)
        self.rfile.read(length)
        if self.headers.get("X-API-KEY") != KEY:
            return self._send(401, '{"message":"Unauthenticated"}')
        if self.path == "/api/card/42/query/json":
            return self._send(200, json.dumps(ROWS))
        if self.path == "/api/card/43/query/json":
            return self._send(200, '{"error":"You do not have permissions to do that."}')
        if self.path == "/api/card/44/query/json":
            return self._send(200, "[]")
        if self.path == "/api/card/45/query/json":
            return self._send(302, "", headers=[("Location", "https://evil.example.com/steal")])
        self._send(404, "{}")

    def do_GET(self):
        Handler.seen.append(("GET", self.path, self.headers.get("Authorization")))
        if self.path.startswith(f"/d/{SID}/export"):
            return self._send(200, SHEET_CSV, "text/csv")
        if self.path.startswith("/private/export"):
            return self._send(302, "", headers=[("Location", "https://accounts.google.com/signin")])
        if self.path.startswith("/html/export"):
            return self._send(200, "<!DOCTYPE html><html>sign in</html>", "text/html")
        if self.path.startswith(f"/v4/{SID}/values/"):
            if self.headers.get("Authorization") != f"Bearer {TOKEN}":
                return self._send(403, "{}")
            return self._send(200, json.dumps({"values": [["segment", "period", "numerator", "denominator"],
                                                          ["paid", "before", "40", "1000"], ["paid", "after", "80"]]}))
        self._send(404, "{}")


@pytest.fixture
def server(monkeypatch):
    Handler.seen = []
    httpd = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{httpd.server_address[1]}"
    monkeypatch.setattr(ds, "SHEETS_EXPORT", base + "/d/{id}/export?format=csv&gid={gid}")
    monkeypatch.setattr(ds, "SHEETS_API", base + "/v4/{id}/values/{range}")
    monkeypatch.setattr(ds, "SHEETS_HOSTS", ("127.0.0.1",))
    monkeypatch.setenv("METABASE_API_KEY", KEY)
    monkeypatch.setenv("GOOGLE_TOKEN", TOKEN)
    yield base
    httpd.shutdown()


def mb(base, card=42, **extra):
    return {"type": "metabase", "base_url": base, "card_id": card, "api_key_env": "METABASE_API_KEY",
            "approved_by": "Ana", **extra}


def sheet(**extra):
    return {"type": "sheets", "spreadsheet_id": SID, "auth": "link", "approved_by": "Ana", **extra}


@pytest.fixture
def ctx(tmp_path):
    return tmp_path / ".context"


# ── registering a source ───────────────────────────────────────────────────

def test_a_source_is_registered_with_the_owner_and_without_any_key(ctx, server):
    ds.add(ctx, "activation", mb(server))
    text = (ctx / "analytics" / "sources.json").read_text(encoding="utf-8")
    assert "METABASE_API_KEY" in text and KEY not in text and "approved_at" in text


@pytest.mark.parametrize("name,entry,expected", [
    ("Bad Name", sheet(), "lowercase letters"),
    ("a", {"type": "sheets", "spreadsheet_id": SID}, "approved_by"),
    ("a", sheet(spreadsheet_id="short"), "long id"),
    ("a", sheet(auth="token"), "token_env"),
    ("a", sheet(auth="token", token_env="GOOGLE_TOKEN"), "`range` is required"),
    ("a", sheet(auth="oauth"), "`auth` must be"),
    ("a", sheet(gid="abc"), "`gid`"),
    ("a", {"type": "metabase", "base_url": "http://metabase.example.com", "card_id": "1", "api_key_env": "K", "approved_by": "x"}, "must be https"),
    ("a", {"type": "metabase", "base_url": "https://mb.example.com", "card_id": "x", "api_key_env": "K", "approved_by": "x"}, "`card_id`"),
    ("a", {"type": "metabase", "base_url": "https://mb.example.com", "card_id": "1", "api_key_env": "my key", "approved_by": "x"}, "NAME of the environment"),
    ("a", {"type": "postgres", "approved_by": "x"}, "`type` must be"),
])
def test_an_invalid_source_is_refused(ctx, name, entry, expected):
    with pytest.raises(ds.SourceError, match=expected):
        ds.add(ctx, name, entry)
    assert not (ctx / "analytics" / "sources.json").exists()


def test_a_source_cannot_be_replaced_silently(ctx, server):
    ds.add(ctx, "a", mb(server))
    with pytest.raises(ds.SourceError, match="already exists"):
        ds.add(ctx, "a", mb(server))


# ── Metabase ───────────────────────────────────────────────────────────────

def test_a_metabase_question_is_read_into_a_csv_with_a_receipt(ctx, server):
    ds.add(ctx, "act", mb(server))
    rc = ds.fetch(ctx, "act")
    assert rc["rows"] == 4 and rc["type"] == "metabase" and rc["approved_by"] == "Ana" and len(rc["sha256"]) == 64
    csv_text = ds.data_path(ctx, "act").read_text(encoding="utf-8")
    assert csv_text.splitlines()[0] == "segment,period,numerator,denominator" and "paid,before,40,1000" in csv_text
    assert ds.receipt(ctx, "act")["sha256"] == rc["sha256"]
    assert ("POST", "/api/card/42/query/json", KEY) in Handler.seen


def test_the_key_is_never_written_to_the_project(ctx, server):
    ds.add(ctx, "act", mb(server))
    ds.fetch(ctx, "act")
    for path in (ctx / "analytics").rglob("*"):
        if path.is_file():
            assert KEY not in path.read_text(encoding="utf-8"), path


def test_only_saved_questions_are_run_and_nothing_else_is_requested(ctx, server):
    ds.add(ctx, "act", mb(server))
    ds.fetch(ctx, "act")
    assert [(m, p) for m, p, _ in Handler.seen] == [("POST", "/api/card/42/query/json")]


@pytest.mark.parametrize("card,expected", [(43, "refused the question"), (44, "no rows")])
def test_metabase_errors_are_explained(ctx, server, card, expected):
    ds.add(ctx, "act", mb(server, card=card))
    with pytest.raises(ds.SourceError, match=expected):
        ds.fetch(ctx, "act")
    assert not ds.data_path(ctx, "act").exists()


def test_a_wrong_key_says_so_without_printing_it(ctx, server, monkeypatch):
    monkeypatch.setenv("METABASE_API_KEY", "a-different-key")
    ds.add(ctx, "act", mb(server))
    with pytest.raises(ds.SourceError) as e:
        ds.fetch(ctx, "act")
    assert "401" in str(e.value) and "a-different-key" not in str(e.value)


def test_a_missing_environment_variable_is_named(ctx, server, monkeypatch):
    monkeypatch.delenv("METABASE_API_KEY")
    ds.add(ctx, "act", mb(server))
    with pytest.raises(ds.SourceError, match="METABASE_API_KEY is not set"):
        ds.fetch(ctx, "act")


def test_a_redirect_to_another_host_is_refused(ctx, server):
    ds.add(ctx, "act", mb(server, card=45))
    with pytest.raises(ds.SourceError, match="evil.example.com.*not an approved host"):
        ds.fetch(ctx, "act")


# ── Google Sheets ──────────────────────────────────────────────────────────

def test_a_shared_sheet_is_read_by_link(ctx, server):
    ds.add(ctx, "revenue", sheet(gid="12"))
    rc = ds.fetch(ctx, "revenue")
    assert rc["rows"] == 2 and rc["type"] == "sheets" and SID[:8] in rc["from"] and SID not in rc["from"]
    assert any(p.startswith(f"/d/{SID}/export") and "gid=12" in p for _, p, _ in Handler.seen)


def test_a_private_sheet_is_read_with_a_token_and_short_rows_are_padded(ctx, server):
    ds.add(ctx, "revenue", sheet(auth="token", token_env="GOOGLE_TOKEN", range="Sheet1!A1:D3"))
    ds.fetch(ctx, "revenue")
    lines = ds.data_path(ctx, "revenue").read_text(encoding="utf-8").splitlines()
    assert lines[-1] == "paid,after,80," and TOKEN not in "".join(p.read_text(encoding="utf-8") for p in (ctx / "analytics").rglob("*") if p.is_file())
    assert ("GET", f"/v4/{SID}/values/Sheet1%21A1%3AD3", f"Bearer {TOKEN}") in Handler.seen


def test_a_wrong_token_is_a_403_with_a_hint(ctx, server, monkeypatch):
    monkeypatch.setenv("GOOGLE_TOKEN", "wrong")
    ds.add(ctx, "revenue", sheet(auth="token", token_env="GOOGLE_TOKEN", range="A1:D3"))
    with pytest.raises(ds.SourceError, match="403.*no access"):
        ds.fetch(ctx, "revenue")


def test_a_sheet_that_is_not_shared_explains_it(ctx, server, monkeypatch):
    monkeypatch.setattr(ds, "SHEETS_EXPORT", server + "/private/export?id={id}&gid={gid}")
    ds.add(ctx, "revenue", sheet())
    with pytest.raises(ds.SourceError, match="not shared with `anyone with the link`"):
        ds.fetch(ctx, "revenue")


def test_a_login_page_instead_of_a_csv_is_recognised(ctx, server, monkeypatch):
    monkeypatch.setattr(ds, "SHEETS_EXPORT", server + "/html/export?id={id}&gid={gid}")
    ds.add(ctx, "revenue", sheet())
    with pytest.raises(ds.SourceError, match="web page, not a CSV"):
        ds.fetch(ctx, "revenue")


# ── guards ─────────────────────────────────────────────────────────────────

def test_the_row_limit_stops_a_large_answer(ctx, server):
    ds.add(ctx, "act", mb(server))
    with pytest.raises(ds.SourceError, match="exceed the limit of 2"):
        ds.fetch(ctx, "act", max_rows=2)


def test_the_size_limit_stops_a_huge_answer(ctx, server, monkeypatch):
    monkeypatch.setattr(ds, "MAX_BYTES", 50)
    ds.add(ctx, "act", mb(server))
    with pytest.raises(ds.SourceError, match="larger than"):
        ds.fetch(ctx, "act")


def test_plain_http_to_a_remote_host_is_never_used():
    from urllib.request import Request
    with pytest.raises(ds.SourceError, match="only https"):
        ds._open(Request("http://metabase.example.com/api/card/1/query/json"), ("metabase.example.com",))


def test_an_unknown_source_lists_the_known_ones(ctx, server):
    ds.add(ctx, "act", mb(server))
    with pytest.raises(ds.SourceError, match="unknown source 'nope' .known: act"):
        ds.fetch(ctx, "nope")


# ── the command line ───────────────────────────────────────────────────────

def cli(args, env, python_cmd):
    return run_skill("cp-analytics", args, env, python_cmd)


def test_the_whole_flow_from_the_command_line(ctx_env, python_cmd, server):
    env = {**ctx_env, "METABASE_API_KEY": KEY}
    r = cli(["--source-add", "act", "--source-type", "metabase", "--base-url", server, "--card-id", "42",
             "--api-key-env", "METABASE_API_KEY", "--approved-by", "Ana"], env, python_cmd)
    assert r.returncode == EXIT_OK and "No key was stored" in r.stdout, r.stdout + r.stderr
    assert "act" in cli(["--sources"], env, python_cmd).stdout and "not read yet" in cli(["--sources"], env, python_cmd).stdout
    r = cli(["--fetch", "act"], env, python_cmd)
    assert r.returncode == EXIT_OK and "4 rows" in r.stdout and "sha256" in r.stdout and KEY not in r.stdout + r.stderr
    r = cli(["--explain", "--source", "act", "--before", "before", "--after", "after", "--metric", "conversion"], env, python_cmd)
    assert r.returncode == EXIT_OK and "Data: `act` from metabase:127.0.0.1/card/42" in r.stdout
    assert "`paid` explains 80% of the change" in r.stdout
    assert "last read" in cli(["--sources"], env, python_cmd).stdout


def test_source_add_needs_the_approval_and_a_valid_entry(ctx_env, python_cmd):
    r = cli(["--source-add", "x", "--source-type", "metabase"], ctx_env, python_cmd)
    assert r.returncode == EXIT_USAGE and "--approved-by" in r.stdout
    r = cli(["--source-add", "x", "--source-type", "sheets", "--approved-by", "Ana"], ctx_env, python_cmd)
    assert r.returncode == EXIT_USAGE and "long id" in r.stdout


def test_a_source_needs_the_standard_authorized(clean_env, tmp_path, python_cmd):
    env = dict(clean_env)
    env["RUP_CONTEXT_DIR"] = str(tmp_path / "p" / ".context")
    for args in (["--source-add", "x", "--source-type", "metabase", "--approved-by", "Ana"], ["--fetch", "x"]):
        assert cli(args, env, python_cmd).returncode == EXIT_NEEDS_CONSENT
    assert not (tmp_path / "p" / ".context" / "analytics").exists()


def test_using_a_source_that_was_never_fetched_says_what_to_do(ctx_env, python_cmd):
    r = cli(["--funnel", "--source", "act"], ctx_env, python_cmd)
    assert r.returncode == EXIT_USAGE and "--fetch act" in r.stdout


def test_an_insight_names_its_way_back_to_discovery(ctx_env, python_cmd):
    doc = ("## Question\n\nWhy do admins not activate?\n\n## Method\n\nFunnel.\n\n## Result\n\n24% sign up, 9% activate.\n\n"
           "## Decision\n\niterate\n\nPick the onboarding step.\n\n## Caveats\n\nOne month of data.\n\n## Next\n\ntriage\n")
    r = run_skill("cp-analytics", ["--record", "-", "--name", "Activation drop"], ctx_env, python_cmd, stdin=doc)
    assert r.returncode == EXIT_OK and "--triage \"Activation drop\"" in r.stdout
    bad = run_skill("cp-analytics", ["--record", "-", "--name", "x"], ctx_env, python_cmd, stdin=doc.replace("triage", "later"))
    assert bad.returncode == EXIT_USAGE and "`## Next` must be one of" in bad.stdout
