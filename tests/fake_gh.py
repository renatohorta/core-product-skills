#!/usr/bin/env python3
"""A fake `gh` for the cp-operation-devreview tests (selected with DEVREVIEW_GH).

Reads FAKE_GH_DATA (JSON): repos, prs {"org/repo": {"merged": [...], "unmerged": [...], "open": [...]}},
kanban {"org/repo": {path: text}}, unauth, fail_times. Logs each call to FAKE_GH_LOG.
"""
import json
import os
import re
import sys

args = sys.argv[1:]
data = json.load(open(os.environ["FAKE_GH_DATA"], encoding="utf-8"))
log = os.environ.get("FAKE_GH_LOG")
if log:
    with open(log, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(args) + "\n")


def fail(msg, code=1):
    sys.stderr.write(msg + "\n")
    sys.exit(code)


def flag(name):
    for a in args:
        if a.startswith(name + "="):
            return a.split("=", 1)[1]
    return None


if args[:2] == ["auth", "status"]:
    if data.get("unauth"):
        fail("You are not logged in to any GitHub hosts. Run gh auth login to authenticate.")
    print("Logged in")
elif args[:2] == ["repo", "list"]:
    print(json.dumps(data["repos"]))
elif args[0] == "api" and args[1] == "graphql":
    counter = os.environ.get("FAKE_GH_COUNTER")
    if data.get("fail_times") and counter:
        n = int(open(counter).read() or 0) if os.path.exists(counter) else 0
        if n < data["fail_times"]:
            open(counter, "w").write(str(n + 1))
            fail("API rate limit exceeded for user")
    query = flag("query") or ""
    q = flag("q") or ""
    cursor = flag("cursor")
    if "repository(owner" in query:                      # the authoritative connection: every PR, newest update first
        repo = f"{flag('owner')}/{flag('name')}"
        every = [n for kind in ("merged", "unmerged", "open") for n in data["prs"].get(repo, {}).get(kind, [])]
        every.sort(key=lambda n: n["updatedAt"], reverse=True)
        size = data.get("page_size", 25)
        start = int(cursor) if cursor else 0
        print(json.dumps({"data": {"repository": {"pullRequests": {
            "pageInfo": {"hasNextPage": start + size < len(every), "endCursor": str(start + size)},
            "nodes": every[start:start + size]}}}}))
        sys.exit(0)
    repo = re.search(r"repo:(\S+)", q).group(1)
    kind = "unmerged" if "is:unmerged" in q else "merged" if "is:merged" in q else "open"
    nodes = [n for n in data["prs"].get(repo, {}).get(kind, []) if n["number"] not in data.get("search_hides", [])]
    rng = re.search(r"(?:merged|closed):(\d{4}-\d{2}-\d{2})\.\.(\d{4}-\d{2}-\d{2})", q)
    if rng:                                  # like GitHub: the qualifier filters by merge / close date
        field = "mergedAt" if kind == "merged" else "closedAt"
        nodes = [n for n in nodes if n.get(field) and rng.group(1) <= n[field][:10] <= rng.group(2)]
    since = re.search(r"updated:>=(\S+)", q)
    if since:
        nodes = [n for n in nodes if n["updatedAt"][:10] >= since.group(1)[:10]]
    if "pageInfo" not in query:
        print(json.dumps({"data": {"search": {"issueCount": len(nodes)}}}))
    else:
        total = len(nodes)
        nodes = nodes[:int(os.environ.get("FAKE_GH_CAP", "1000"))]     # the search API returns at most 1000
        size = data.get("page_size", 25)
        start = int(cursor) if cursor else 0
        chunk = nodes[start:start + size]
        more = start + size < len(nodes)
        print(json.dumps({"data": {"search": {"issueCount": total,
                                              "pageInfo": {"hasNextPage": more, "endCursor": str(start + size)},
                                              "nodes": chunk}}}))
elif args[0] == "api" and re.match(r"orgs/[^/]+/teams\?", args[1]):
    page = int(re.search(r"[?&]page=(\d+)", args[1]).group(1))
    print(json.dumps(data.get("teams", []) if page == 1 else []))
elif args[0] == "api" and re.match(r"orgs/[^/]+/teams/[^/]+/members\?", args[1]):
    slug = re.search(r"teams/([^/]+)/members", args[1]).group(1)
    page = int(re.search(r"[?&]page=(\d+)", args[1]).group(1))
    print(json.dumps([{"login": l} for l in data.get("team_members", {}).get(slug, [])] if page == 1 else []))
elif args[0] == "api" and re.match(r"repos/[^/]+/[^/]+/pulls/\d+/files\?", args[1]):
    m = re.match(r"repos/([^/]+/[^/]+)/pulls/(\d+)/files", args[1])
    page = int(re.search(r"[?&]page=(\d+)", args[1]).group(1))
    print(json.dumps(data.get("pr_files", {}).get(f"{m.group(1)}#{m.group(2)}", []) if page == 1 else []))
elif args[0] == "api" and "/git/trees/" in args[1]:
    repo = re.match(r"repos/(.+?)/git/trees", args[1]).group(1)
    files = data.get("kanban", {}).get(repo, {})
    print(json.dumps({"tree": [{"path": p, "type": "blob"} for p in files]}))
elif args[0] == "api" and "/contents/" in args[1]:
    m = re.match(r"repos/(.+?)/contents/(.+)", args[1])
    print(data.get("kanban", {}).get(m.group(1), {}).get(m.group(2), ""))
else:
    fail("fake gh: unsupported " + " ".join(args))
