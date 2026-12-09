#!/usr/bin/env python3
"""A stateful fake `gh` for the cp-backlog GitHub kanban tests (selected with CP_GH).

State lives in the JSON file FAKE_GHW_STATE: user, labels, milestones, issues, project and `calls`
(every invocation, so tests can assert what was and was not written).
"""
import json
import os
import re
import sys

args = sys.argv[1:]
path = os.environ["FAKE_GHW_STATE"]
st = json.load(open(path, encoding="utf-8"))
st.setdefault("calls", []).append(args)


def save():
    json.dump(st, open(path, "w", encoding="utf-8"))


def fail(msg, code=1):
    save()
    sys.stderr.write(msg + "\n")
    sys.exit(code)


def opt(name, many=False):
    vals = [args[i + 1] for i, a in enumerate(args) if a == name and i + 1 < len(args)]
    return vals if many else (vals[0] if vals else None)


def body_in():
    return sys.stdin.read() if opt("--body-file") == "-" else ""


def issue(n):
    return next(i for i in st["issues"] if i["number"] == int(n))


def view(i):
    return {"number": i["number"], "title": i["title"], "state": i["state"].upper(),
            "labels": [{"name": l} for l in i["labels"]], "url": f"https://github.com/{st['repo']}/issues/{i['number']}"}


a = args
if a[:3] == ["api", "user", "--jq"]:
    print(st["user"])
elif a[:2] == ["label", "list"]:
    print(json.dumps([{"name": n} for n in st["labels"]]))
elif a[:2] == ["label", "create"]:
    if a[2] not in st["labels"]:
        st["labels"].append(a[2])
elif a[0] == "api" and a[1].startswith("repos/") and "/milestones" in a[1]:
    if "-f" in a:                                             # POST
        title = [a[i + 1].split("=", 1)[1] for i, x in enumerate(a) if x == "-f" and a[i + 1].startswith("title=")][0]
        st["milestones"].append({"number": len(st["milestones"]) + 1, "title": title})
        print(json.dumps(st["milestones"][-1]))
    else:
        print(json.dumps(st["milestones"]))
elif a[:2] == ["issue", "list"]:
    print(json.dumps([view(i) for i in st["issues"]]))
elif a[:2] == ["issue", "create"]:
    n = len(st["issues"]) + 1
    st["issues"].append({"number": n, "title": opt("--title"), "body": body_in(), "labels": opt("--label", True),
                         "milestone": opt("--milestone"), "state": "open"})
    print(f"https://github.com/{st['repo']}/issues/{n}")
elif a[:2] == ["issue", "edit"]:
    i = issue(a[2])
    if opt("--title"):
        i["title"] = opt("--title")
    if opt("--body-file"):
        i["body"] = body_in()
    for l in opt("--remove-label", True):
        if l in i["labels"]:
            i["labels"].remove(l)
    for l in opt("--add-label", True):
        if l not in i["labels"]:
            i["labels"].append(l)
    if opt("--milestone") is not None:
        i["milestone"] = opt("--milestone")
elif a[:2] == ["issue", "close"]:
    issue(a[2])["state"] = "closed"
elif a[:2] == ["issue", "reopen"]:
    issue(a[2])["state"] = "open"
else:
    fail("fake gh (write): unsupported " + " ".join(a))
save()
