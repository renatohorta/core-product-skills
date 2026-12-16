---
name: cp-writing
description: "Use when you write or rewrite text people will act on: a card description, a bug report, a PR or delivery summary, a decision, a status update, a request to another team, release notes, a message. Puts the point first, names owner and date, and checks for AI-sounding filler (English and PT-BR)."
---

# cp-writing — text that says who does what

Text produced with an agent often reads well and hides the three things a reader needs: **who does it**, **what was
decided** and **what is being asked**. This skill puts the point first and checks the draft for the usual signs of
filler. It is read-only: it never touches `.context/` and never rewrites your text (the agent running it is the LLM).

## Rules

1. **The first sentence is the point**: the answer, the decision, the ask or the goal. Never a greeting, context or
   "just letting you know".
2. **One subject per message.** Another subject is another message, card or thread.
3. **An ask has one person, one action, one date.** "@maria, can you confirm the API contract by Wednesday?" A group
   gets notices, not asks. One question per ask. "Help with X" is not an ask.
4. **A decision uses the verb decide** and says who decided and why, in one sentence: "We decided to keep the legacy
   export until March, because 3 customers still depend on it."
5. **A number, a date or a name replaces an adjective.** "6 tickets since Monday", not "significant volume".
6. **Say what does not change** and what does not block, and what to do with work already in flight.
7. **State the limit of the data and your own mistake**, plainly: "This is a first signal, n=12." "I was wrong on
   the 16th: the right value is X."
8. **The essential cannot be a gap.** If you do not know the owner, the problem or the effect on the user, ask before
   sending. A gap in a detail is fine (`<?>`); a gap in the point is not.
9. **Check coherence**: the cause explains the effect, the workaround works, the date matches the weekday.
10. **Short and spoken.** Short sentences, active voice, common words, paragraphs of at most three lines, one screen.
    Lists only for parallel things. It should sound like you talking to the team, not like a press release.

## Steps

1. Pick the kind of text in `references/formats.md` (card, bug, delivery/PR, decision, status, request, incident,
   release notes, question, document intro) and follow its order. The format is an order, not a script: write the
   words yourself.
2. Draft with the point first. Fill every owner and date; mark a real unknown with `<?>` only outside the point.
3. Check it: `python scripts/run.py --check FILE` (or `-` for stdin; `--strict` also looks inside quotes and code).
   Each signal is a hint with a suggestion; read the passage and decide. Catalogue: `references/anti-slop.md`.
4. Re-read against the checklist below, then send. Sending, posting or publishing is the user's decision.

## Checklist (the only one)

1. Does the first sentence give the point?
2. Does every ask and next step have a person, an action and a date?
3. Did each adjective become a number, a name or a date? Does an ambiguous word say which meaning?
4. Does the cause explain the effect, does the workaround work, does the date match the weekday?
5. Does it fit one screen, sound like you, and nothing is copied from an example?
6. Did you run the checker and read each signal?

## Commands

- `--check FILE|-` — print the signals (`file:line: [kind] 'excerpt' → hint`); exit 1 when there are any, 0 when none.
- `--strict` — also look inside quotes and `code`. `--json` — signals as JSON.

Exit codes: 0 no signals · 1 signals found or usage error. Other cp-* skills may print a one-line `✍` hint after they accept a text that has signals; it never blocks.

## Common traps

- Opening with a greeting or context. The first sentence is the point: the answer, the decision, the ask or the goal.
- Asking a group for something, or asking with no date. An ask names one person, one action and one date.
- Keeping an adjective such as "significant volume" where a number, a name or a date fits.
- Treating `--check` as a rewrite or as a gate. It prints hints, never changes the text, and exits 1 on any signal, so read each passage and decide.
- Sending, posting or publishing the text yourself. That is the user's decision.
