"""
datasources.py — read-only access to external data for cp-analytics: Google Sheets and Metabase (ADR-0031).

The point is a number with a receipt. A source is registered once, with the owner's approval; a fetch writes a CSV into
`.context/analytics/data/` and a sidecar with where it came from (source, time, rows, hash). The calculators read that
CSV, so any other source can land in the same place by another route.

Guards: read-only (a GET of a sheet, a POST that runs a saved Metabase question and changes nothing), HTTPS only (plain
HTTP only to this machine), a host allowlist that redirects cannot leave, a timeout, a size cap and a row cap. A key is
read from an environment variable whose NAME is stored in the project; the value is never written, printed or logged.

Pure standard library.
"""

import csv
import hashlib
import io
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path

TYPES = ("sheets", "metabase")
SOURCES_RELATIVE = Path("analytics") / "sources.json"
DATA_RELATIVE = Path("analytics") / "data"
TIMEOUT_SECONDS = 30
MAX_BYTES = 50 * 1024 * 1024
DEFAULT_MAX_ROWS = 100_000
LOOPBACK = ("localhost", "127.0.0.1", "::1")
SHEETS_EXPORT = "https://docs.google.com/spreadsheets/d/{id}/export?format=csv&gid={gid}"
SHEETS_API = "https://sheets.googleapis.com/v4/spreadsheets/{id}/values/{range}"
SHEETS_HOSTS = ("docs.google.com", "sheets.googleapis.com")
SHEETS_HOST_SUFFIXES = (".googleusercontent.com",)   # the export redirects there
NAME = re.compile(r"^[a-z0-9][a-z0-9-]{0,40}$")
ENV_NAME = re.compile(r"^[A-Z_][A-Z0-9_]*$")


class SourceError(ValueError):
    """The source is not usable: the message says what to fix. Never contains a key."""


def sources_path(context_dir) -> Path:
    return Path(context_dir) / SOURCES_RELATIVE


def data_path(context_dir, name: str) -> Path:
    return Path(context_dir) / DATA_RELATIVE / f"{name}.csv"


def load(context_dir) -> dict:
    try:
        data = json.loads(sources_path(context_dir).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    except (OSError, ValueError) as e:
        raise SourceError(f"{SOURCES_RELATIVE.as_posix()} is not readable JSON: {e}")
    return data.get("sources", {}) if isinstance(data, dict) else {}


def validate_entry(name: str, entry: dict) -> list:
    out = []
    if not NAME.match(name or ""):
        out.append("the name must be lowercase letters, digits and hyphens (up to 41 characters)")
    kind = entry.get("type")
    if kind not in TYPES:
        return out + [f"`type` must be one of {', '.join(TYPES)}"]
    if not entry.get("approved_by"):
        out.append("`approved_by` is required: the owner approves a source before its first read")
    if kind == "sheets":
        if not re.match(r"^[\w-]{20,}$", str(entry.get("spreadsheet_id", ""))):
            out.append("`spreadsheet_id` is the long id in the sheet's address (docs.google.com/spreadsheets/d/<id>/...)")
        auth = entry.get("auth", "link")
        if auth not in ("link", "token"):
            out.append("`auth` must be `link` (anyone with the link) or `token` (a Google access token in an environment variable)")
        if auth == "token":
            if not ENV_NAME.match(str(entry.get("token_env", ""))):
                out.append("`token_env` is the NAME of the environment variable that holds the token")
            if not entry.get("range"):
                out.append("`range` is required with a token, for example `Sheet1!A1:F500`")
        elif not re.match(r"^\d+$", str(entry.get("gid", "0"))):
            out.append("`gid` is the number after `gid=` in the sheet's address")
    else:
        url = urllib.parse.urlparse(str(entry.get("base_url", "")))
        if not url.hostname or url.scheme not in ("https", "http"):
            out.append("`base_url` is the address of your Metabase, for example https://metabase.example.com")
        elif url.scheme == "http" and url.hostname not in LOOPBACK:
            out.append("`base_url` must be https (plain http is accepted only for localhost)")
        if not str(entry.get("card_id", "")).isdigit():
            out.append("`card_id` is the number of a saved question")
        if not ENV_NAME.match(str(entry.get("api_key_env", ""))):
            out.append("`api_key_env` is the NAME of the environment variable that holds the Metabase API key")
        if "parameters" in entry and not isinstance(entry["parameters"], list):
            out.append("`parameters` must be a list, as Metabase expects")
    return out


def add(context_dir, name: str, entry: dict) -> Path:
    problems = validate_entry(name, entry)
    if problems:
        raise SourceError("\n".join(f"- {p}" for p in problems))
    existing = load(context_dir)
    if name in existing:
        raise SourceError(f"source {name!r} already exists: remove it from {SOURCES_RELATIVE.as_posix()} to replace it")
    entry = {**entry, "approved_at": datetime.now().isoformat(timespec="seconds")}
    path = sources_path(context_dir)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"sources": {**existing, name: entry}}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def _host_allowed(host: str, allowed_hosts, suffixes=()) -> bool:
    host = (host or "").lower()
    return host in allowed_hosts or any(host.endswith(s) for s in suffixes)


class _SameHosts(urllib.request.HTTPRedirectHandler):
    """Follow a redirect only to an allowed host, over https (or loopback)."""

    def __init__(self, hosts, suffixes):
        self.hosts, self.suffixes = hosts, suffixes

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        url = urllib.parse.urlparse(newurl)
        if not _host_allowed(url.hostname, self.hosts, self.suffixes) or not (url.scheme == "https" or url.hostname in LOOPBACK):
            raise SourceError(f"the server redirected to {url.hostname or 'an unknown host'}, which is not an approved host")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _open(request, hosts, suffixes=()):
    """Perform the request with the guards; returns the body bytes."""
    url = urllib.parse.urlparse(request.full_url)
    if url.scheme != "https" and url.hostname not in LOOPBACK:
        raise SourceError("only https is accepted (plain http only to localhost)")
    if not _host_allowed(url.hostname, hosts, suffixes):
        raise SourceError(f"{url.hostname} is not an approved host")
    opener = urllib.request.build_opener(_SameHosts(hosts, suffixes))
    try:
        with opener.open(request, timeout=TIMEOUT_SECONDS) as resp:
            body = resp.read(MAX_BYTES + 1)
    except urllib.error.HTTPError as e:
        hint = {401: "check the key or token (it may have expired)", 403: "the key has no access to it",
                404: "not found: check the id and that it is shared with you"}.get(e.code, "")
        raise SourceError(f"the server answered {e.code} {e.reason}" + (f": {hint}" if hint else ""))
    except urllib.error.URLError as e:
        raise SourceError(f"cannot reach {url.hostname}: {getattr(e, 'reason', e)}")
    except TimeoutError:
        raise SourceError(f"{url.hostname} did not answer in {TIMEOUT_SECONDS} seconds")
    if len(body) > MAX_BYTES:
        raise SourceError(f"the answer is larger than {MAX_BYTES // (1024 * 1024)} MB: narrow the question or the range")
    return body


def _secret(env_name: str) -> str:
    value = os.environ.get(env_name, "").strip()
    if not value:
        raise SourceError(f"the environment variable {env_name} is not set (it holds the key; its value is never stored)")
    return value


def _check_rows(rows: list, max_rows: int) -> list:
    if len(rows) < 2:
        raise SourceError("the source returned a header and no rows" if rows else "the source returned no rows")
    if len(rows) - 1 > max_rows:
        raise SourceError(f"{len(rows) - 1} rows exceed the limit of {max_rows}: narrow the question or the range (--max-rows)")
    return rows


def _fetch_sheets(entry, max_rows) -> list:
    sid = entry["spreadsheet_id"]
    if entry.get("auth", "link") == "token":
        url = SHEETS_API.format(id=urllib.parse.quote(sid), range=urllib.parse.quote(entry["range"], safe=""))
        req = urllib.request.Request(url, headers={"Authorization": f"Bearer {_secret(entry['token_env'])}", "Accept": "application/json"})
        body = _open(req, SHEETS_HOSTS, SHEETS_HOST_SUFFIXES)
        try:
            values = json.loads(body.decode("utf-8")).get("values", [])
        except ValueError:
            raise SourceError("the Sheets API answered something that is not JSON")
        width = max((len(r) for r in values), default=0)
        return _check_rows([[str(c) for c in r] + [""] * (width - len(r)) for r in values], max_rows)
    url = SHEETS_EXPORT.format(id=urllib.parse.quote(sid), gid=entry.get("gid", "0"))
    try:
        body = _open(urllib.request.Request(url, headers={"Accept": "text/csv"}), SHEETS_HOSTS, SHEETS_HOST_SUFFIXES)
    except SourceError as e:
        if "accounts.google.com" in str(e):
            raise SourceError("Google asked for a sign-in: the sheet is not shared with `anyone with the link`; use `auth: token` instead")
        raise
    text = body.decode("utf-8-sig", errors="replace")
    if text.lstrip().lower().startswith(("<!doctype", "<html")):
        raise SourceError("Google answered a web page, not a CSV: the sheet is not shared with `anyone with the link`; "
                          "use `--auth token` instead")
    return _check_rows(list(csv.reader(io.StringIO(text))), max_rows)


def _fetch_metabase(entry, max_rows) -> list:
    base = entry["base_url"].rstrip("/")
    host = urllib.parse.urlparse(base).hostname
    url = f"{base}/api/card/{int(entry['card_id'])}/query/json"
    payload = json.dumps({"parameters": entry.get("parameters", [])}).encode("utf-8")
    req = urllib.request.Request(url, data=payload, method="POST", headers={
        "X-API-KEY": _secret(entry["api_key_env"]), "Content-Type": "application/json", "Accept": "application/json"})
    body = _open(req, (host,))
    try:
        data = json.loads(body.decode("utf-8"))
    except ValueError:
        raise SourceError("Metabase answered something that is not JSON")
    if isinstance(data, dict):
        raise SourceError("Metabase refused the question: " + str(data.get("error") or data.get("message") or "no detail")[:200])
    if not isinstance(data, list):
        raise SourceError("Metabase answered an unexpected shape")
    if not data:
        raise SourceError("the saved question returned no rows")
    columns = list(data[0].keys())
    return _check_rows([columns] + [[("" if r.get(c) is None else r.get(c)) for c in columns] for r in data], max_rows)


def fetch(context_dir, name: str, max_rows: int = DEFAULT_MAX_ROWS) -> dict:
    """Read the source and write `data/<name>.csv` plus `data/<name>.meta.json`. Returns the receipt."""
    sources = load(context_dir)
    if name not in sources:
        raise SourceError(f"unknown source {name!r}" + (f" (known: {', '.join(sorted(sources))})" if sources else
                                                          ": register one with --source-add"))
    entry = sources[name]
    problems = validate_entry(name, entry)
    if problems:
        raise SourceError(f"the entry of {name!r} is invalid:\n" + "\n".join(f"- {p}" for p in problems))
    rows = _fetch_sheets(entry, max_rows) if entry["type"] == "sheets" else _fetch_metabase(entry, max_rows)
    out = io.StringIO()
    csv.writer(out, lineterminator="\n").writerows(rows)
    text = out.getvalue()
    path = data_path(context_dir, name)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    where = (f"sheets:{entry['spreadsheet_id'][:8]}…" if entry["type"] == "sheets"
             else f"metabase:{urllib.parse.urlparse(entry['base_url']).hostname}/card/{entry['card_id']}")
    receipt = {"source": name, "type": entry["type"], "from": where, "fetched_at": datetime.now().isoformat(timespec="seconds"),
               "rows": len(rows) - 1, "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
               "approved_by": entry.get("approved_by")}
    path.with_suffix(".meta.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    return receipt


def receipt(context_dir, name: str):
    try:
        return json.loads(data_path(context_dir, name).with_suffix(".meta.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def receipt_line(rc: dict) -> str:
    return (f"Data: `{rc['source']}` from {rc['from']}, fetched {rc['fetched_at']}, {rc['rows']} rows, "
            f"sha256 {rc['sha256'][:12]}, approved by {rc.get('approved_by')}")
