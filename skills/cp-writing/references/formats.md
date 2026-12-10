# Formats by kind of text

Each format is an **order**, not a script. Write the words yourself. Examples use a fictional product ("Acme Notes").

Base order for any serious text: title `[Topic]` → one line on why the text exists → context, one fact per line, cause
to effect → the decision (with the verb *decide*) → numbered items with `@owner: action by date` → what does not
block → a named ask with a date.

## 1. Card (epic, story, task)

- **Epic**: name = verb + result, 4 to 9 words, understandable by someone from another team. Then **Today** (the
  state) · **Problem** (what the user or team loses, with a number) · **Delivery** · **Gain**, one line each.
- **Story**: who, what, why in one sentence; each acceptance criterion is something a test can fail.
- **Task**: the one thing to change, the files, the criterion it covers.

Before: "Improve the robustness of the sync flow to ensure a seamless experience."
After: "Retry failed note syncs 3 times with backoff. Today 4% of syncs fail and the user sees nothing."

## 2. Bug report

1. First line: the symptom from the user's point of view.
2. Scope: since when, how many cases, where it happens and where it does not.
3. How to reproduce, with an identifier (account id, link), never personal data.
4. What you already tried and what runs in the meantime.
5. A direct question to whoever can fix it.

Before: "Hi team! Hope you're well. We noticed some strange behavior with sync that might be impacting users."
After: "Notes created offline vanish after the next sync (iOS 17, since 1 Dec, 11 reports). Reproduces on account
a-4412 with airplane mode on for 2 minutes. Android is fine. @rui, can you check the merge step today?"

## 3. Delivery or PR description

1. What changed for the user, in one sentence. `Closes TK-000`.
2. Why this way, and the alternative you rejected.
3. How it was verified: the failing test first, then green (the command, the result, the commit).
4. What it does not do, and the risk if it is wrong.

## 4. Decision (ADR)

`Decision:` one sentence with the verb *decided* · `Why:` the reason and the number behind it · `Alternatives:` what
you did not choose · `Consequences:` what gets easier, what gets harder · `Revisit:` the date or the signal.

## 5. Status update

Result first (on track / at risk / blocked and since when), then what moved with numbers, then what is next with an
owner and date, then the one decision you need. No section for "Overview".

## 6. Request to another team

1. A title with the topic and what it unblocks. 2. One person addressed (`@name`), not the group.
3. Numbered asks, each with the exact data that is missing. 4. Which is most urgent and until when.

Before: "In the scope of the initiative, it is fundamental to ensure the service has the resources to operate robustly."
After: "[Billing] Two asks for Platform, both block TK-120. 1. API key for the billing service in stg and prod.
2. Idempotency on the credit endpoint: is (tenantId, orderId) enough? 1 blocks today, I need it by Wednesday."

## 7. Incident notice

What the user sees now · since when · how many are affected · what is being done and by whom · when the next update
comes. Cause only when known; say "cause unknown" otherwise. No apology paragraph.

## 8. Release notes

For the reader's task, not the developer's: what you can do now, what changed in what you already do, what you must
do to upgrade. Numbers for speed and size, a link for detail.

## 9. Question

The question first, then what you already checked, then who can answer and by when. One question per message.

## 10. Document or plan introduction

"The goal is <this> for <this result>", in one to three sentences. No history of the project, no "this document
describes".
