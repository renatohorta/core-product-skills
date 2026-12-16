---
name: cp-product-marketing
description: "Use when a product or a feature of an existing product is about to launch, or when users need to be engaged or activated with a campaign (outside the product and inside it): positioning, audience, launch plan, messages, success metrics, and the in-product work (notifications, walkthroughs, banners, changelog) turned into backlog cards."
---

# cp-product-marketing — launch it, then move people toward value

Plans how a product or a feature reaches people, and how people already in the product are moved to the action that makes
it valuable to them. You write one validated document; the part that lives inside the product becomes cards that go
through `cp-build` and `cp-review` like any other work. **Nothing is sent, published or configured outside the
machine**: texts for e-mail, social posts and ads are written here and published by a person. Needs the RUP standard
authorized in `.context/` (exit 5 otherwise: see `cp-context`).

## Two modes

| Mode | Use it for | Roles' artifacts |
|---|---|---|
| `launch` | A new product, or a feature of an existing one | Positioning, Audience and Segments, Launch Plan, Messaging, Success Metrics, Risks and Dependencies, In-Product Work |
| `campaign` | Engagement and activation, through channels outside the product and PLG inside it | Engagement Goal, Segments and Triggers, Campaign Brief, Messaging, Measurement Plan, In-Product Work |

## Steps

1. Print the packet: `python scripts/run.py "<what is launched, or the campaign>" --mode launch|campaign`. It shows the
   role, the artifacts, the format of `## In-Product Work` and the earlier artifacts in `.context/` (discovery, requirements).
2. Talk to the user for what the packet cannot answer: who it is for, the target number and the date. Do not invent them.
   Use `cp-analytics` for what you need measured (`--plan` to size an experiment, a recorded source for the baseline).
3. Write ONE document (`references/product-marketing.md` has the shape of each section) and record it:
   `python scripts/run.py --record FILE|- [--phase Transition] ["briefing"]`. The mode is read from the headings. A missing
   section, a `## Success Metrics` or `## Measurement Plan` without a number, or an `## In-Product Work` block without its
   story and criteria is rejected (exit 1, nothing written). It goes to `.context/docs/04-transition/cp-product-marketing-<mode>.md`.
4. Create the cards: `python scripts/run.py --cards --mode <mode> --epic-title "Launch X"`. One epic and one story per
   in-product item, in `1-backlog`, each with its criteria. Then `cp-backlog --plan`, `cp-build`, `cp-review`.
5. After it ships, measure with `cp-analytics`, and record what you learned there; a study's insight can start a new discovery.

## Commands

- `"briefing" --mode launch|campaign [--phase P] [--input FILE]` — work packet (default phase Transition).
- `--record FILE|- [--phase P] ["briefing"]` — validate and write the plan; the mode comes from the document.
- `--cards --mode M --epic-title T [--phase P]` — an epic and one story per `## In-Product Work` item of the recorded plan.
- `--context-dir D` — another `.context/` (default: auto-detect or `RUP_CONTEXT_DIR`).

Exit codes: 0 ok · 1 usage/invalid document · 4 not writable · 5 not authorized.

## Common traps

- Starting from the feature list instead of the person: say who it is for and what changes for them before any message.
- A success metric without a target and a date ("improve activation"): `## Success Metrics` and `## Measurement Plan` are rejected without a number.
- Writing e-mail or ad copy as if this skill sent it: it does not. The text goes in `## Messaging` or `## Campaign Brief` for a person to publish.
- An in-product item without its story and criteria: `--record` rejects it, and a card without criteria cannot be reviewed.
- Using `none` in `## In-Product Work` without a reason: say why nothing is needed inside the product.
- Running `--cards` twice for the same plan: it creates a second epic. Check `cp-backlog --list` first.
- Promising a result the plan cannot measure: if no source gives the baseline, record the source with `cp-analytics` first.
