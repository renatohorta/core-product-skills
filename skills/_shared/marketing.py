"""
marketing.py — product marketing: launches and campaigns, planned in documents and turned into cards (ADR-0031).

Two modes share one skill. A launch puts a product, or a feature of an existing product, in front of people. A campaign
engages and activates the people already there, through channels outside the product and through the product itself (PLG).
The agent writes one validated document per mode; the in-product part of the plan becomes backlog cards. Nothing is sent,
published or configured outside the machine.

Pure standard library.
"""

import re
from pathlib import Path

from _shared import cards, context as ctx

SKILL = "cp-product-marketing"
MODES = ("launch", "campaign")
SUFFIX = {"launch": "-launch", "campaign": "-campaign"}
ITEM_TYPES = ("notification", "walkthrough", "banner", "changelog", "other")

AGENTS = {
    "launch": {
        "slug": "product-marketing-manager",
        "role": "Product Marketing Manager",
        "goal": "Put a product, or a feature of an existing product, in front of the right people with a message they "
                "understand and a way to tell whether it worked.",
        "backstory": "Product marketer who starts from the buyer or user and not from the feature list: you say who it is "
                     "for, what changes for them, why this and not the alternative, and how you will know in numbers.",
        "mission": "Write the launch plan: positioning, audience, plan, messages, success metrics with targets and dates, "
                   "risks, and the work that must exist inside the product.",
        "artifacts": ["Positioning", "Audience and Segments", "Launch Plan", "Messaging", "Success Metrics",
                      "Risks and Dependencies", "In-Product Work"],
    },
    "campaign": {
        "slug": "lifecycle-growth-marketer",
        "role": "Lifecycle and Growth Marketer",
        "goal": "Move people already in the product toward the action that makes it valuable to them, and prove it moved.",
        "backstory": "Lifecycle marketer who works from the journey: where people stall, what would help at that moment, "
                     "and the smallest message or in-product nudge that does it, outside the product and inside it.",
        "mission": "Write the campaign: the goal in the journey, who gets it and what triggers it, the brief with the text "
                   "for the channels outside the product, the in-product experience, and how it is measured.",
        "artifacts": ["Engagement Goal", "Segments and Triggers", "Campaign Brief", "Messaging", "Measurement Plan",
                      "In-Product Work"],
    },
}

INSTRUCTIONS = {
    "launch": [
        "Start from who it is for and what changes for them, not from the feature list. Say what it replaces or competes "
        "with, and why someone would choose it.",
        "`## Success Metrics` states each metric with a target number and a date, and where the number comes from "
        "(for example a `cp-analytics` source). An adjective is not a target.",
        "`## In-Product Work` lists what must exist inside the product (a changelog entry, an announcement banner, a "
        "walkthrough, a notification), in the format the packet shows; write `none — <reason>` when nothing is needed. "
        "Nothing is sent or published by this skill: texts for e-mail, social and ads stay in `## Messaging` for a person to publish.",
    ],
    "campaign": [
        "Start from the journey: the step where people stall, how many, and what action you want instead.",
        "`## Measurement Plan` names the metric, its baseline, the target and the date, and the comparison (a holdout or a "
        "previous period); for an experiment use `cp-analytics --plan` to size it.",
        "`## In-Product Work` lists the notification, walkthrough, banner or changelog entry the campaign needs inside the "
        "product, in the format the packet shows; write `none — <reason>` when it is outside-only. Nothing is sent or "
        "published by this skill: the outside-the-product texts stay in `## Campaign Brief` and `## Messaging` for a person to publish.",
    ],
}

ITEM_FORMAT = """\
In `## In-Product Work`, one block per piece of work:

    ### [banner] Announce the new export
    - Story: As an admin I want to know the export exists so that I try it
    - Criteria: shown once per user; can be dismissed; links to the feature

The type is one of notification, walkthrough, banner, changelog, other. Criteria are separated by `;`."""


def spec(mode: str) -> dict:
    agent = AGENTS[mode]
    return {"key": None, "title": f"Product Marketing — {mode}", "default_phase": "Transition",
            "instructions": INSTRUCTIONS[mode] + [ITEM_FORMAT], "agents": [agent]}


def infer_mode(text: str):
    """The mode a document belongs to, from its headings; None when it cannot be told."""
    heads = set(re.findall(r"^##\s+(.+?)\s*$", text, re.M))
    launch, campaign = "Positioning" in heads, "Engagement Goal" in heads
    return "launch" if launch and not campaign else "campaign" if campaign and not launch else None


def sections(text: str) -> dict:
    out, current = {}, None
    for line in text.splitlines():
        m = re.match(r"^##\s+(.+?)\s*$", line)
        if m:
            current = m.group(1)
            out[current] = []
        elif current is not None:
            out[current].append(line)
    return {k: "\n".join(v).strip() for k, v in out.items()}


_ITEM = re.compile(r"^###\s+\[(\w+)\]\s+(.+?)\s*$")


def parse_items(body: str):
    """(items, problems) of `## In-Product Work`. `none — <reason>` is a valid body with no items."""
    body = body.strip()
    if re.match(r"^none\b", body, re.I):
        reason = re.sub(r"^none\s*[—:-]?\s*", "", body.splitlines()[0], flags=re.I).strip()
        return [], ([] if len(reason.split()) >= 2 else ["`none` needs a reason: `none — <why nothing is needed in the product>`"])
    items, problems, cur = [], [], None
    for line in body.splitlines():
        m = _ITEM.match(line.strip())
        if m:
            cur = {"type": m[1].lower(), "title": m[2], "story": "", "criteria": []}
            items.append(cur)
            if cur["type"] not in ITEM_TYPES:
                problems.append(f"`### [{m[1]}] {m[2]}`: the type must be one of {', '.join(ITEM_TYPES)}")
        elif cur is not None:
            s = re.match(r"^\s*[-*]\s+Story:\s*(.+)$", line, re.I)
            c = re.match(r"^\s*[-*]\s+Criteria:\s*(.+)$", line, re.I)
            if s:
                cur["story"] = s[1].strip()
            elif c:
                cur["criteria"] = [x.strip() for x in c[1].split(";") if x.strip()]
    if not items:
        problems.append("`## In-Product Work` has no `### [type] title` block (write `none — <reason>` when nothing is needed)")
    for it in items:
        if not it["story"]:
            problems.append(f"`{it['title']}` needs `- Story: As a ... I want ... so that ...`")
        if not it["criteria"]:
            problems.append(f"`{it['title']}` needs `- Criteria: a; b`")
    return items, problems


def validate(text: str, mode: str) -> list:
    """Problems with a recorded document beyond the required headings."""
    secs = sections(text)
    problems = []
    metric = "Success Metrics" if mode == "launch" else "Measurement Plan"
    if secs.get(metric) and not re.search(r"\d", secs[metric]):
        problems.append(f"`## {metric}` has no number: state each metric with a target and a date")
    _, bad = parse_items(secs.get("In-Product Work", ""))
    return problems + bad


def artifact_file(context_dir, phase: str, mode: str) -> Path:
    return ctx.artifact_path(context_dir, phase, SKILL, SUFFIX[mode])


def create_cards(context_dir, text: str, epic_title: str, source: str) -> list:
    """An epic and one story per in-product item. Returns the created cards."""
    items, problems = parse_items(sections(text).get("In-Product Work", ""))
    if problems:
        raise ValueError("\n".join(problems))
    if not items:
        raise ValueError("`## In-Product Work` is `none`: there are no cards to create")
    goal = next((v for k, v in sections(text).items() if k in ("Positioning", "Engagement Goal") and v), "")
    goal_line = next((l.strip() for l in goal.splitlines() if l.strip()), epic_title)
    epic = cards.create(context_dir, "epic", epic_title,
                        f"## Goal\n\n{goal_line}\n\n## Scope\n\nThe in-product work of the plan in `{source}`: "
                        "what a person sees or does inside the product. Texts for channels outside the product are "
                        "not in scope: someone publishes them.\n",
                        source=source)
    created = [epic]
    for it in items:
        body = (f"## User story\n\n{it['story']}\n\n## Acceptance criteria\n\n"
                + "\n".join(f"- {c}" for c in it["criteria"])
                + "\n\n## Definition of Done\n\n- Tests pass\n- The text was approved by the plan's owner\n"
                  "- The metric in the plan can be measured for this piece\n")
        created.append(cards.create(context_dir, "story", f"[{it['type']}] {it['title']}", body,
                                    parent=epic.id, source=source))
    return created
