# Shape of each section

## Launch

- **Positioning**: for whom, what changes for them, the alternative they use today, and why this is better in one sentence.
  If you cannot say what it replaces, you do not have positioning yet.
- **Audience and Segments**: who gets it first and why; how many people that is; what each segment cares about.
- **Launch Plan**: what happens, in which order, by when and who owns each step. Staged rollouts (a segment first, then
  everyone) belong here with the condition to move on.
- **Messaging**: one line the whole plan can repeat, then the texts for each channel. Texts for outside channels are written
  here for a person to publish; this skill sends nothing.
- **Success Metrics**: each metric with a baseline, a target number and a date, and where the number comes from. Two or three
  are enough. Add one metric that must not get worse (a guardrail).
- **Risks and Dependencies**: what can make the launch fail or hurt (load, support volume, a team that has not agreed) and
  who is told.
- **In-Product Work**: see below.

## Campaign (engagement and activation)

- **Engagement Goal**: the step in the journey where people stall, how many, and the action you want instead (the "activation
  event" is the first action after which people keep coming back).
- **Segments and Triggers**: who is targeted and what makes them eligible (they did X, did not do Y within N days). Say who
  is excluded (people who already did it, people who opted out).
- **Campaign Brief**: the idea, the sequence, the channels outside the product, and the text of each message. A person publishes it.
- **Messaging**: the one line and the tone; what you will not say.
- **Measurement Plan**: the metric, its baseline, the target and the date, and the comparison: a holdout group that does not
  get the campaign, or a previous period. Size an experiment with `cp-analytics --plan`.
- **In-Product Work**: see below.

## In-Product Work (both modes)

What a person sees or does inside the product. Each piece is a story:

```
### [banner] Announce the new export
- Story: As an admin I want to know the export exists so that I try it
- Criteria: shown once per user; can be dismissed; links to the feature
```

Types: `notification` (a message the product sends or shows), `walkthrough` (a guided tour), `banner` (a persistent notice),
`changelog` (an entry in the product's release notes), `other`. Write `none — <reason>` when the plan needs nothing inside
the product.

Good criteria say who sees it, when, how often, how it is dismissed and where it leads. Include how you will know it worked:
the event that is counted.

## After the launch

Measure with `cp-analytics`: `--read` for an experiment, `--explain` for why a metric moved, `--funnel` for where people stop.
Record the study there. An insight that points to something new starts a request (`cp-discover --triage`) or a discovery.
