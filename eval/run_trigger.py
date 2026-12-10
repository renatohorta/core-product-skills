#!/usr/bin/env python3
"""
run_trigger.py — does a plain request pick the right cp-* skill (and nothing for a plain question)?

Each prompt in eval/trigger/prompts.json names the skill that should handle it, or "none". A *picker* answers
"which skill?" given only the skill descriptions (what a harness always shows):

  python eval/run_trigger.py                    # offline lexical baseline (word overlap), no model
  python eval/run_trigger.py --live             # ask the `claude` CLI (needs it authed; costs tokens)
  python eval/run_trigger.py --answers FILE     # score a JSON {prompt: skill} produced elsewhere

Reports recall (right skill picked), false fires (a skill picked for a "none" prompt) and the pairs that get
confused. Standard library only; the live path is run by hand, never in the suite.
"""
import argparse
import json
from concurrent.futures import ThreadPoolExecutor
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILLS = HERE.parent / "skills"
STOP = set("a o as os de da do das dos e em para por com um uma que the of to and in for with is we our this that qual como quero preciso faça me nos nosso nossa".split())


def descriptions() -> dict:
    out = {}
    for path in sorted(SKILLS.glob("cp-*/SKILL.md")):
        m = re.search(r'^description:\s*"?(.*?)"?\s*$', path.read_text(encoding="utf-8"), re.M)
        out[path.parent.name] = (m.group(1) if m else "").replace('\\"', '"')
    return out


def words(text: str) -> set:
    return {w for w in re.findall(r"[a-záàâãéêíóôõúç]{3,}", text.lower()) if w not in STOP}


def lexical_pick(prompt: str, desc: dict, floor: int = 1) -> str:
    pw = words(prompt)
    scored = sorted(((len(pw & words(d + " " + n.replace("cp-", ""))), n) for n, d in desc.items()), reverse=True)
    return scored[0][1] if scored and scored[0][0] >= floor else "none"


def live_pick(prompt: str, desc: dict, claude: str, model: str) -> str:
    menu = "\n".join(f"- {n}: {d}" for n, d in desc.items())
    ask = (f"You choose which skill handles a user request, using only these descriptions.\n{menu}\n\n"
           f"User request: {prompt}\n\nAnswer with exactly one skill name from the list, or `none` if no skill fits.")
    r = subprocess.run([claude, "-p", ask, "--model", model], capture_output=True, text=True, timeout=180)
    for token in re.findall(r"cp-[a-z-]+|none", r.stdout.lower()):
        if token in desc or token == "none":
            return token
    return "none"


def score(rows, picks) -> dict:
    should = [r for r in rows if r["skill"] != "none"]
    none = [r for r in rows if r["skill"] == "none"]
    hit = [r for r in should if picks[r["prompt"]] == r["skill"]]
    false = [r for r in none if picks[r["prompt"]] != "none"]
    confused = Counter((r["skill"], picks[r["prompt"]]) for r in should if picks[r["prompt"]] != r["skill"])
    per = {}
    for r in should:
        a = per.setdefault(r["skill"], [0, 0])
        a[1] += 1
        a[0] += picks[r["prompt"]] == r["skill"]
    return {"recall": len(hit) / len(should) if should else 0.0, "hits": len(hit), "should": len(should),
            "false_fires": len(false), "none": len(none), "confused": confused.most_common(), "per_skill": per}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--live", action="store_true")
    ap.add_argument("--answers")
    ap.add_argument("--model", default="haiku")
    ap.add_argument("--claude", default="claude")
    ap.add_argument("--prompts", default=str(HERE / "trigger" / "prompts.json"))
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    rows = json.loads(Path(a.prompts).read_text(encoding="utf-8"))
    desc = descriptions()
    if a.answers:
        picks = json.loads(Path(a.answers).read_text(encoding="utf-8"))
    elif a.live:
        with ThreadPoolExecutor(max_workers=8) as pool:
            picks = dict(zip((r["prompt"] for r in rows),
                             pool.map(lambda r: live_pick(r["prompt"], desc, a.claude, a.model), rows)))
    else:
        picks = {r["prompt"]: lexical_pick(r["prompt"], desc) for r in rows}
    s = score(rows, picks)
    mode = "answers" if a.answers else "live " + a.model if a.live else "lexical (offline)"
    print(f"picker: {mode}\nrecall: {s['hits']}/{s['should']} = {s['recall']:.0%} · false fires: {s['false_fires']}/{s['none']}")
    for skill, (h, n) in sorted(s["per_skill"].items()):
        print(f"  {skill:<26} {h}/{n}")
    for (want, got), n in s["confused"][:10]:
        print(f"  confused: {want} → {got} ×{n}")
    if a.out:
        Path(a.out).write_text(json.dumps({"mode": mode, "picks": picks, "score": {k: v for k, v in s.items() if k != "confused"}}, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
