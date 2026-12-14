"""Read-only wrapper around the GitHub CLI (`gh`) for cp-operation-devreview (ADR-0023).

Everything the skill asks GitHub goes through `run()`. It refuses anything that
could write (a non-GET `api` method, a GraphQL mutation, any command outside the
small allowlist), retries on rate limit / 5xx with a backoff, and can be pointed at
another executable with `DEVREVIEW_GH` (the tests use a fake `gh`).
Standard library only; `gh` itself is the one external prerequisite.
"""
import json
import os
import shlex
import subprocess
import time

ALLOWED_TOP = {"repo", "api", "auth"}
RETRY_MARKERS = ("rate limit", "secondary rate", "502", "503", "504", "timeout")
MAX_TRIES = 3

PR_FIELDS = """
number title body url createdAt updatedAt mergedAt closedAt state isDraft
baseRefName headRefName additions deletions changedFiles
author { login __typename }
mergedBy { login }
labels(first: 20) { nodes { name } }
repository { nameWithOwner }
files(first: 100) { nodes { path additions deletions } }
commits(first: 100) { nodes { commit { oid message authoredDate statusCheckRollup { state } } } }
reviews(first: 50) { nodes { state submittedAt body author { login } } }
reviewThreads(first: 50) { nodes { isResolved } }
"""

SEARCH_QUERY = """
query($q: String!, $cursor: String) {
  search(query: $q, type: ISSUE, first: 25, after: $cursor) {
    issueCount
    pageInfo { hasNextPage endCursor }
    nodes { ... on PullRequest { %s } }
  }
}
""" % PR_FIELDS

REPO_QUERY = """
query($owner: String!, $name: String!, $cursor: String) {
  repository(owner: $owner, name: $name) {
    pullRequests(first: 25, after: $cursor, orderBy: {field: UPDATED_AT, direction: DESC}) {
      pageInfo { hasNextPage endCursor }
      nodes { %s }
    }
  }
}
""" % PR_FIELDS

COUNT_QUERY = """
query($q: String!) { search(query: $q, type: ISSUE, first: 1) { issueCount } }
"""


class GhError(Exception):
    """gh missing, unauthenticated, out of quota, or a refused (non read-only) call."""


def _command() -> list:
    raw = os.environ.get("DEVREVIEW_GH", "").strip()
    if raw.startswith("["):                       # a JSON list: exact on every OS (Windows paths have backslashes)
        return [str(x) for x in json.loads(raw)]
    return shlex.split(raw) if raw else ["gh"]


def assert_read_only(args) -> None:
    """Raise GhError unless `args` is a read of the allowlisted kind."""
    args = [str(a) for a in args]
    if not args or args[0] not in ALLOWED_TOP:
        raise GhError(f"command not allowed (read-only skill): gh {' '.join(args[:2])}")
    if args[0] == "auth" and (len(args) < 2 or args[1] != "status"):
        raise GhError("only `gh auth status` is allowed")
    if args[0] == "repo" and (len(args) < 2 or args[1] != "list"):
        raise GhError("only `gh repo list` is allowed")
    if args[0] == "api":
        for i, a in enumerate(args):
            if a in ("-X", "--method") and i + 1 < len(args) and args[i + 1].upper() != "GET":
                raise GhError("write method refused (read-only skill)")
            if a.upper().startswith("--METHOD=") and a.split("=", 1)[1].upper() != "GET":
                raise GhError("write method refused (read-only skill)")
        if any("mutation" in a.lower() for a in args):
            raise GhError("GraphQL mutation refused (read-only skill)")
        if any(a in ("--input",) for a in args):
            raise GhError("--input refused (read-only skill)")


def run(args, timeout=120) -> str:
    """Run `gh <args>` and return stdout. Raises GhError."""
    assert_read_only(args)
    cmd = _command() + [str(a) for a in args]
    pause = float(os.environ.get("DEVREVIEW_SLEEP", "5"))
    last = ""
    for attempt in range(MAX_TRIES):
        try:
            p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                               encoding="utf-8", errors="replace")
        except FileNotFoundError:
            raise GhError("the GitHub CLI (`gh`) is not installed or not on PATH")
        except subprocess.TimeoutExpired:
            last = "timeout"
            time.sleep(pause * (2 ** attempt))
            continue
        if p.returncode == 0:
            return p.stdout
        last = (p.stderr or p.stdout or "").strip()
        low = last.lower()
        if any(m in low for m in RETRY_MARKERS) and attempt < MAX_TRIES - 1:
            time.sleep(pause * (2 ** attempt))
            continue
        break
    low = last.lower()
    if "auth" in low and ("login" in low or "token" in low or "not logged" in low):
        raise GhError("gh is not authenticated: run `gh auth login` (" + last.splitlines()[0] + ")")
    if "rate limit" in low:
        raise GhError("GitHub rate limit exhausted; try again later (" + last.splitlines()[0] + ")")
    raise GhError(last.splitlines()[0] if last else "gh failed")


def run_json(args, timeout=120):
    out = run(args, timeout=timeout)
    try:
        return json.loads(out)
    except ValueError as e:
        raise GhError(f"gh returned invalid JSON: {e}")


def check_auth() -> None:
    run(["auth", "status"])


def list_repos(org: str) -> list:
    """[{name, isArchived, pushedAt}] of an organization (or user)."""
    data = run_json(["repo", "list", org, "--limit", "500", "--json",
                     "name,isArchived,pushedAt"])
    return data if isinstance(data, list) else []


def search_count(search: str) -> int:
    data = run_json(["api", "graphql", "-f", f"query={COUNT_QUERY}", "-f", f"q={search}"])
    return int((((data or {}).get("data") or {}).get("search") or {}).get("issueCount") or 0)


def search_prs(search: str):
    """Yield the raw PullRequest nodes of a GraphQL search, page by page."""
    cursor = None
    while True:
        args = ["api", "graphql", "-f", f"query={SEARCH_QUERY}", "-f", f"q={search}"]
        if cursor:
            args += ["-f", f"cursor={cursor}"]
        data = run_json(args)
        if data.get("errors"):
            raise GhError("GraphQL error: " + str(data["errors"][0].get("message", ""))[:200])
        s = (data.get("data") or {}).get("search") or {}
        for node in s.get("nodes") or []:
            if node:
                yield node
        page = s.get("pageInfo") or {}
        if not page.get("hasNextPage"):
            return
        cursor = page.get("endCursor")


def repo_prs(repo: str, since_iso: str):
    """Yield the raw PullRequest nodes of a repository that were updated at or after `since_iso`.

    This reads the repository's own list (newest update first), not the search index: the search index was found to
    hide about 5% of the PRs of a real organization, and it cuts every query at 1000 results."""
    owner, name = repo.split("/", 1)
    cursor = None
    while True:
        args = ["api", "graphql", "-f", f"query={REPO_QUERY}", "-f", f"owner={owner}", "-f", f"name={name}"]
        if cursor:
            args += ["-f", f"cursor={cursor}"]
        data = run_json(args)
        if data.get("errors"):
            raise GhError("GraphQL error: " + str(data["errors"][0].get("message", ""))[:200])
        conn = (((data.get("data") or {}).get("repository") or {}).get("pullRequests")) or {}
        nodes = [n for n in conn.get("nodes") or [] if n]
        for node in nodes:
            if (node.get("updatedAt") or "") >= since_iso:
                yield node
        page = conn.get("pageInfo") or {}
        if not page.get("hasNextPage") or not nodes or (nodes[-1].get("updatedAt") or "") < since_iso:
            return
        cursor = page.get("endCursor")


def kanban_bug_cards(repo: str) -> list:
    """Best effort: BUG cards of a repo that uses `.context/kanban` -> [{repo, id, root_cause}]."""
    import re
    try:
        tree = run_json(["api", f"repos/{repo}/git/trees/HEAD?recursive=1"])
    except GhError:
        return []
    out = []
    for item in (tree or {}).get("tree") or []:
        path = item.get("path", "")
        if item.get("type") == "blob" and re.search(r"^\.context/kanban/[^/]+/BUG-\d+[^/]*\.md$", path):
            try:
                text = run(["api", f"repos/{repo}/contents/{path}",
                            "-H", "Accept: application/vnd.github.raw"])
            except GhError:
                continue
            m = re.search(r"^## Root cause\s*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
            if m:
                bug_id = re.search(r"(BUG-\d+)", path).group(1)
                out.append({"repo": repo, "id": bug_id, "root_cause": m.group(1).strip()})
    return out


def org_teams(org: str) -> dict:
    """{team slug: [member logins]} of an organization (read-only; needs read:org)."""
    teams = {}
    page = 1
    while True:
        rows = run_json(["api", f"orgs/{org}/teams?per_page=100&page={page}"])
        if not rows:
            break
        for t in rows:
            teams[t["slug"]] = []
        if len(rows) < 100:
            break
        page += 1
    for slug in list(teams):
        page = 1
        while True:
            rows = run_json(["api", f"orgs/{org}/teams/{slug}/members?per_page=100&page={page}"])
            teams[slug] += [m["login"] for m in rows or []]
            if not rows or len(rows) < 100:
                break
            page += 1
    return teams


def pr_files(repo: str, number: int) -> list:
    """Changed files of a PR with their patches: [{filename, additions, deletions, patch?}] (read-only)."""
    out, page = [], 1
    while True:
        rows = run_json(["api", f"repos/{repo}/pulls/{number}/files?per_page=100&page={page}"])
        out += rows or []
        if not rows or len(rows) < 100 or page >= 30:
            return out
        page += 1
