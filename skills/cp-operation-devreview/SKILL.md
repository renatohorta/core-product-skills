---
name: cp-operation-devreview
description: "Use when you want developers evaluated from the PRs they open in a GitHub org or repo: quality, tests, review and operation safety per person, as feedback and a development plan. Read-only on GitHub, local reports."
---

# cp-operation-devreview — evaluate developers from their PRs

Member of the **cp-operation-*** family. For an org or a repository it collects the PRs
(merged, closed without merge, open) read-only through `gh`, computes automatic metrics and
post-merge signals (revert, rushed fix, BUG that cites the PR), and writes one report per
developer plus an organization summary. **You** (the agent) do the deep read of a sample and
verify the serious findings; the skill never calls a model (ADR-0012). Output is for feedback and
process, never the only input to promotion, dismissal or pay. Needs `gh` installed and logged in.

## Steps

1. **Collect**: `python scripts/run.py --collect --org ORG [--desde D --ate D] [--repos GLOB] --saida DIR`
   (it reads each repository's own PR list, newest update first, not the search index: the index hides ~5% of the PRs)
   (or `--repo OWNER/NAME`). Default window: the last 90 days. Run `--dry-run` first on a big org:
   it only counts and writes nothing.
2. **Report** (automatic metrics): `python scripts/run.py --report --saida DIR` writes
   `<login>.md`, `organizacao.md`, `dados.json`, `metodo.md`. Authors with fewer than 5 merged PRs
   get "amostra insuficiente"; bots are never listed; no ranking unless `--ranking`.
3. **Sample**: `python scripts/run.py --sample --saida DIR` lists the PRs to read, author hidden, with the files
   worth reading (8, 12 or 20 PRs per dev by volume; `--amostra`, `--max-prs`, `--excluir-leitura a,b`; accounts that
   look like automation are listed). `--diff ORG/REPO#N` prints only those files' patch. Read each one with
   `references/prompt-revisor.md`; check every `critico`/`alto` finding with
   `references/prompt-verificador.md` and set `verificacao`.
4. **Record** the verdicts (JSON list): `python scripts/run.py --record FILE|- --saida DIR`, then `--report` again.
5. **Views**: `python scripts/run.py --views [--times github|FILE.json] --saida DIR` writes `visoes/index.html`
   (one self-contained page with filters, sorting, pagination and cards in a neutral look: overview, per dev,
   per team, per repository, month by month, including each dev's score of the month and cumulative) and CSVs for each cut and
   the dev x month, repo x month and team x month crosses. `--times github` reads the org's teams (needs
   `read:org`); each dev counts in the smallest team that has them; the rest is "sem time".
6. **Contest**: `python scripts/run.py --contest ORG/REPO#PR:N --reason "..." --saida DIR` (accepted by
   default, `--rejeitada` keeps the finding). Run `--report` to apply.
7. Show the user the organization summary and the list of files. Never paste individual reports in
   the chat and never send them anywhere without the user's explicit OK.

## Commands

- `--collect (--org O | --repo O/R) [--desde D] [--ate D] [--repos G] [--incluir-arquivados] [--autores a,b] [--excluir-autores g] [--saida DIR] [--dry-run]`
- `--report [--anonimizar] [--ranking]` · `--views [--times github|FILE]` · `--sample [--amostra N] [--max-prs N] [--excluir-leitura a,b]` · `--diff ORG/REPO#N [--max-linhas N]`
- `--record FILE|-` · `--contest ID --reason R [--rejeitada]`
- `--saida DIR` — default `~/Downloads/avaliacao-devs-<date>/`; the config of the collect is reused by the later steps.

Exit codes: 0 ok · 1 usage / `gh` missing, not logged in or out of quota / invalid review document /
no cache yet. The skill never writes to GitHub: it refuses anything but reads.

## References

`references/rubrica.md` — the six dimensions, weights and 1–5 anchors. `references/prompt-revisor.md`
and `references/prompt-verificador.md` — the two reading passes. `references/sinais-pos-merge.md` — how
revert, rushed fix and "bug apontado" are detected, and their limits.

## Common traps

- Using the reports as a ranking or as the only input to promotion, dismissal or pay. They are for feedback and process, and `--ranking` is opt-in.
- Judging an author with fewer than 5 merged PRs, which is reported as "amostra insuficiente", or counting a bot as a developer.
- Recording a `critico` or `alto` finding without checking it with `references/prompt-verificador.md` and setting `verificacao`. Unverified serious findings are the ones that damage trust.
- Running `--collect` on a large org without `--dry-run` first. It only counts and writes nothing, so run it before pulling thousands of PRs.
- Pasting an individual report into chat or sending it anywhere without the user's explicit OK. Show the organization summary and the list of files.
