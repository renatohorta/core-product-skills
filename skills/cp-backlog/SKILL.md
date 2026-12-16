---
name: cp-backlog
description: "Use when the user wants backlog cards (epics, stories, tasks), to break an epic into stories or a story into tasks, move a card, plan an iteration, manage releases or the roadmap, derive cards from requirements, or list and show cards."
---

# cp-backlog — kanban cards

Cards live one per file in `.context/kanban/<column>/<ID>.md`. IDs (`EP-001`,
`ST-001`, `TK-001`) are assigned by the skill, never by you. Needs the RUP
standard authorized in `.context/` (exit 5 otherwise: see `cp-context`).

## Steps

1. Write a document with the card's `## ` sections (see `references/cards.md`).
   Do not write `## History`; the skill adds it.
2. Create the card: `python scripts/run.py --new story --title "..." --doc FILE|- --parent EP-001`.
   It prints the new ID. Stories get numbered criteria `ST-NNN/AC-n`; a task's
   `## Covers` must list criteria of its parent story.
3. Derive from requirements: `--derive`, then create only the pending ones (`--source "cp-requirements#<heading>"`).
4. Inspect with `--list` and `--show ID`.
5. Move cards as work progresses: `--move ID COLUMN --reason "..."`. Declaring is
   enough; skipping columns only warns in the card's History. A story/epic moves
   by itself (roll-up): to `3-doing` when its first child starts, to `7-done`
   when all children are done.
6. Plan: `--release-new --title T`, `--iteration-new --release R1 --phase P --goal G`,
   `--plan EP-001 --iteration R1-I1`. `docs/06-roadmap.md` and `docs/06-board.md`
   are generated views (regenerated after every change; never edit them).

## Commands

- `--new {epic,story,task} --title T --doc FILE|- [--parent ID] [--priority P] [--source S]`
- `--move ID COLUMN --reason R` — move a card (reason required; logged).
- `--show ID` — print the card file.
- `--list [--column C] [--type T]` — table `ID | Type | Title | Column | Parent`.
- `--release-new --title T [--milestone M] [--goal G] [--target-date D]` — prints `R<n>`.
- `--iteration-new --release R --phase P --goal G [--start S] [--end E]` — prints `R<n>-I<m>`.
- `--plan EPIC --iteration I` — plan an epic into an iteration.
- `--derive [--phase P]` — read-only: shows `cp-requirements`, existing cards, `Already derived` / `Not yet derived` / `Orphan cards`, and the exact `--new` command per pending use-case package (epic) and use case (story). Exit 1 if requirements are not recorded.
- `--roadmap` — regenerate the two views.
- `--context-dir D` — another `.context/` (default: auto-detect or `RUP_CONTEXT_DIR`).

Exit codes: 0 ok · 1 invalid document/usage · 4 not writable · 5 not authorized.

## Espelho no GitHub (`--github plan|sync`)

`--github plan --repo O/R` mostra, sem escrever, o que seria criado/atualizado/fechado. `--github sync --repo O/R --yes`
aplica: labels `cp:*`, `prio:*`, `col:*`, milestones por iteração, uma Issue por cartão com links de pai e filhos, e
fecha as de 7-done. Use `--expect-user <login>` para recusar a conta errada e `--only ID,ID` para um subconjunto.
O cartão continua sendo a fonte; nada é apagado. O mapa fica em `.context/github/map.json`.

Com `--project N --owner LOGIN` (junto de `sync --yes`), cria o campo `Coluna` no Project v2 (as oito colunas),
adiciona cada Issue como item e define a coluna do cartão. Precisa do escopo `project` no token; sem ele as Issues
sincronizam e o passo do Project é recusado com a instrução `gh auth refresh -s project`. O Project em si é criado
por você (`gh project create`).

## Do board para o cartão (`--github pull`)

`--github pull [--yes]` lê a coluna do Project (`--project N --owner O`, ou o que ficou no mapa) e move o cartão que
mudou só no board. Se o cartão e o board mudaram desde o último sync, é conflito: nada é movido e ele é listado.

## Importar do Jira (`--jira-import CSV`)

Sem `--yes` mostra o que seria criado. Com `--yes` cria épicos, histórias, tarefas (sub-tarefas) e bugs, com pai,
prioridade e coluna conforme o status do Jira; a origem fica em `source: jira:CHAVE`, então reimportar não duplica.
O Jira não tem critérios de aceite nem arquivos-alvo: esses campos entram como "a refinar (importado do Jira)".
Histórias sem épico vão para o épico "Importado do Jira (sem épico)". Com `--open-only` entra só o que não está concluído,
mais os pais de que depende (útil antes de espelhar no GitHub: milhares de itens concluídos viram milhares de Issues).

## Templates para o repositório (`--github-templates DIR`)

Copia para `DIR/.github/` os formulários de Issue (ideia, bug, tarefa), o template de PR no formato da entrega e o
CODEOWNERS (precisa de `--owners @login[,@org/time]`). Nunca sobrescreve o que já existe; sem `--yes` só lista.

## Common traps

- Choosing a card ID yourself (`ST-004`, `TK-010`) in the document or in a title: the skill assigns IDs and prints the new one. Read it from the output.
- Writing `## History` in the card document, or editing `docs/06-roadmap.md` and `docs/06-board.md` by hand. The skill owns the history and regenerates both views after every change.
- Creating a task whose `## Covers` lists criteria that are not `ST-NNN/AC-n` of its parent story: the card is rejected. Create the story first and copy its criterion IDs.
- Creating every card `--derive` suggests without asking the user: the chain waits for the user to confirm the cards. Create only the pending ones you confirmed, with `--source "cp-requirements#<heading>"`.
- Running `--github sync` without `--yes` and expecting changes: without it only the plan is shown, and the card stays the source of truth.
