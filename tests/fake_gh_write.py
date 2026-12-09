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
elif a[0] == "project":
    pj = st.setdefault("project", {"id": "PVT_1", "fields": [], "items": []})
    if st.get("no_project_scope"):
        fail("error: your authentication token is missing required scopes [project]")
    if a[1] == "view":
        print(json.dumps({"id": pj["id"], "number": int(a[2])}))
    elif a[1] == "field-list":
        print(json.dumps({"fields": pj["fields"]}))
    elif a[1] == "field-create":
        names = opt("--single-select-options").split(",")
        pj["fields"].append({"id": "F_" + opt("--name"), "name": opt("--name"), "type": "ProjectV2SingleSelectField",
                             "options": [{"id": "O_" + n, "name": n} for n in names]})
    elif a[1] == "item-add":
        url = opt("--url")
        it = next((x for x in pj["items"] if x["url"] == url), None)
        if it is None:
            it = {"id": f"IT_{len(pj['items']) + 1}", "url": url, "option": None}
            pj["items"].append(it)
        print(json.dumps({"id": it["id"]}))
    elif a[1] == "item-edit":
        next(x for x in pj["items"] if x["id"] == opt("--id"))["option"] = opt("--single-select-option-id")
    elif a[1] == "item-list":
        print(json.dumps({"items": [{"id": x["id"], "content": {"number": int(x["url"].rsplit("/", 1)[1])},
                                     "coluna": (x["option"] or "")[2:] or None} for x in pj["items"]]}))
    else:
        fail("fake gh (write): unsupported " + " ".join(a))
else:
    fail("fake gh (write): unsupported " + " ".join(a))
save()
