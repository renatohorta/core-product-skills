# Discovery — Product marketing and analytics

> Recorded 2026-12-16 after a `cp-discover` conversation with the owner (one question per message, playback confirmed at each
> step). Not recorded with `cp-discover --record`: that writes the project's single Inception artifact, which belongs to
> another initiative. Decisions: ADR-0031.

## Problem
The skill set covers the path from idea to delivery, and one measurement skill (`cp-analytics`: experiment plan and read, why
a metric moved, funnel). It has nothing for what happens around a release: launching a product or a feature of an existing
product, and running engagement and activation campaigns. Measurement is limited to numbers someone exported by hand, and
what it finds has no defined way back to discovery.

## Users
- Product managers and product owners: plan a launch or a campaign, define how it is measured, turn the in-product part into cards.
- Growth and lifecycle marketers: the campaign brief, segments, triggers and messages, outside and inside the product.
- Developers: build the in-product work (notifications, walkthroughs, banners, changelog) from cards, like any other card.
- Analysts and leaders: measure the whole operation of a product and run studies whose insights feed discovery.

## Goals
- A product marketing skill with two modes, **launch** (a product, or a feature of an existing product) and **campaign**
  (engagement and activation, through marketing channels outside the product and PLG inside it). One validated document per mode,
  recorded in `.context/`.
- The in-product work of a plan becomes backlog cards (an epic, and one story per notification, walkthrough, banner or
  changelog entry), so it goes through `cp-build` and `cp-review` like everything else.
- `cp-analytics` reads external data, read-only, starting with **Google Sheets** (Drive) and **Metabase**; every number carries
  a receipt (source, time, rows, hash).
- An insight from a study has a defined next step: a triaged request, a new discovery, or nothing.

## Non-goals
- No integration with marketing channels for now: nothing is sent, published or configured outside the machine. E-mail and ad copy
  are documents someone else publishes.
- No writing to any external source. The analytics connectors only read.
- No copy of a third-party skill: the SEO and analytics libraries reviewed were used as references only.

## Anti-goals
- A skill that sends or publishes anything without a human step.
- A connector that holds a secret: keys live in environment variables, and only their names are written to the project.
- Claims without numbers: a success metric without a target, or an analysis without figures, is rejected.

## Constraints
- Python standard library only; the skills never call a model (the agent is the LLM).
- Everything is recorded in `.context/`, after the RUP standard is authorized.
- Every external source needs the owner's approval before its first read (recorded in the source entry).
- HTTPS only (plain HTTP only to the local machine), host allowlist, timeouts and a row cap.
- The count of RUP disciplines stays 9: product marketing is an execution skill, not a RUP discipline.

## Open questions
- Whether SEO becomes a third mode of product marketing, or its own skill, once someone needs it (decide with a new discovery).
- How the team will keep Metabase questions and sheets stable (ids and column names), since the calculators depend on them.
- Which metrics a permanent product dashboard should track (a later step: today each study names its own metrics).
