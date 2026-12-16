## Software project work (cp-* skills)

- For any project work (idea, requirements, backlog, build, bug, review, tests, security, status),
  start with `cp-orchestrator`: it routes the request and runs the right skill. Name a skill only when sure.
  Skills: `cp-analysis-design`, `cp-analytics`, `cp-backlog`, `cp-build`, `cp-business-modeling`, `cp-ccm`, `cp-context`, `cp-debug`, `cp-deployment`, `cp-discover`, `cp-environment`, `cp-implementation`, `cp-operation-devreview`, `cp-operation-pentest`, `cp-orchestrator`, `cp-product-marketing`, `cp-requirements`, `cp-review`, `cp-test`, `cp-ui`, `cp-writing`
- Everything lives in `.context/`; nothing is written until `cp-context` records the user's consent (exit 5).
- Work is a card (`cp-backlog`): no card, no delivery. A card moves by its file, and the board mirrors it.
- Reuse before writing: list what a change must reach, use what the codebase already has, end a delivery with what was skipped.
- Test first; show the failing run before the fix. Never write a command or result you did not run.
- A verdict is never hedged: what could not be verified is "Cannot verify", not a pass.
- Stop for the user's approval before anything is published, pushed, sent, deployed or written to GitHub (`--yes`).
