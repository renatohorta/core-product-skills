# Guia do time: documentos, arquivos e templates

> Atualizado 2026-12-16. Público: pessoas e agentes do time.
> Objetivo: sair do Jira e padronizar como pessoas e agentes geram os documentos
> de desenvolvimento, usando o próprio repositório no GitHub.

## 1. Por que isto existe

Hoje o trabalho se espalha entre Jira, documentos soltos e a conversa com o
agente. Aqui o trabalho vive em arquivos markdown dentro do repositório do
produto, na pasta `.context/`, versionados com o código.

- **Uma fonte de verdade.** Cartões, requisitos, decisões e o log de tudo que foi
  gerado ficam em `.context/`. O que não está lá não existe para o agente.
- **Mesmo formato para pessoa e agente.** Cada documento tem seções fixas. Um
  script valida as seções antes de gravar. Documento incompleto é recusado e
  nada é escrito (exit 1).
- **Revisão pelo GitHub.** Como tudo é arquivo, mudanças entram por pull request,
  com histórico, autor e diff.
- **Sem modelo embutido.** Quem escreve o conteúdo é o agente (ou a pessoa). Os
  scripts só entregam o roteiro, validam e gravam.

Os nomes das seções ficam em inglês (`## Acceptance criteria`, `## Delivery`),
porque os validadores procuram esses títulos exatamente. O texto dentro pode ser
em português.

## 2. Mapa de arquivos

```
<repositório do produto>/
├── CLAUDE.md / AGENT.md              # nota que ensina o agente qual skill usar
├── design-system/                    # MASTER.md escolhido pelo operador (cp-ui)
└── .context/
    ├── .rup-standard                 # autorização: sem ele nenhuma skill escreve (exit 5)
    ├── README.md                     # mapa e regras do .context
    ├── docs/
    │   ├── 01-inception/             # discovery e requisitos
    │   ├── 02-elaboration/           # arquitetura e design
    │   ├── 03-construction/          # contratos e dados
    │   ├── 04-transition/            # testes, entrega, operação
    │   ├── 06-board.md               # GERADO (não editar)
    │   ├── 06-roadmap.md             # GERADO (não editar)
    │   └── <NN-fase>/cp-<skill>.md   # documento gerado por cada skill, por fase
    ├── kanban/
    │   ├── 1-backlog/ 2-todo/ 3-doing/ 4-review/ 5-testing/ 6-staging/ 7-done/ blocked/
    │   └── <ID>.md                   # um cartão por arquivo; a pasta é a coluna
    ├── roadmap/                      # R<n>.md (release) e R<n>-I<m>.md (iteração)
    ├── inbox/                        # entrada bruta: initiatives, tasks, bugs, tech-debt, processed
    ├── tests/                        # profile.json, baseline, relatórios de mutação e fechamento
    ├── operation/pentest/            # closure.md e ledger de cobertura de segurança
    ├── ui/                           # profile.json, audits/, dismissals.json, verify/
    ├── reviews/                      # <ID>.md: pacote de revisão
    ├── verify/                       # profile.json (como subir e exercitar o app) e evidence/ (provas)
    ├── audit/                        # relatórios da auditoria de contexto (CLAUDE.md, AGENTS.md, skills)
    ├── analytics/                    # sources.json (só o NOME das variáveis de chave), data/ e estudos
    ├── inbox/requests/               # REQ-NNN.md: pedidos triados (classe, prioridade, caminho)
    └── tracking/
        ├── decisions.md              # ADRs: o porquê de cada decisão
        ├── progress.md               # estado e próximos passos
        └── rup-log.md                # log append-only de tudo que as skills gravaram
```

Regras de ouro:

1. Arquivos em `docs/06-*.md` são gerados pelo `cp-backlog`. Nunca edite à mão.
2. Documentos `cp-<skill>.md` são regenerados a cada execução. O histórico está no git.
3. Documentos curados (`requirements.md`, `architecture.md` etc.) as skills nunca tocam.
4. As skills nunca rodam git e nunca rodam os testes do projeto. Exceções: `cp-test --mutate`
   e `cp-ui --audit --visual`, em modo opt-in. Branch, commit e merge são de quem trabalha.

## 3. Quem gera o quê (fluxo)

```
cp-discover ──► cp-discover.md
       │
cp-orchestrator + disciplinas ──► docs/<fase>/cp-*.md  (requisitos, arquitetura, plano de testes...)
       │
cp-backlog --derive ──► EP → ST → TK  (você confirma os cartões)
       │
cp-build --start ──► TDD ──► --finish ──► ## Delivery   (cartão vai para 4-review)
       │
cp-review ──► ## Review (Spec + Quality)  ──► 5-testing ──► 6-staging ──► 7-done
       ▲
Bugs entram por cp-debug, cp-operation-pentest e cp-ui, e seguem build → review.
```

## 4. Equivalência com o Jira

| No Jira | Aqui | Arquivo |
|---|---|---|
| Epic | `EP-NNN` | `kanban/<coluna>/EP-NNN.md` |
| Story + critérios de aceite | `ST-NNN` com `ST-NNN/AC-n` | `kanban/<coluna>/ST-NNN.md` |
| Task / Sub-task | `TK-NNN` | `kanban/<coluna>/TK-NNN.md` |
| Bug | `BUG-NNN` | `kanban/<coluna>/BUG-NNN.md` |
| Status do workflow | pasta do cartão (coluna) | `kanban/1-backlog` … `7-done`, `blocked` |
| Histórico / comentários de status | `## History` do cartão | no próprio cartão |
| Sprint / Release / Fix version | iteração e release | `roadmap/R<n>-I<m>.md`, `roadmap/R<n>.md` |
| Board | visão gerada | `docs/06-board.md` |
| Roadmap | visão gerada | `docs/06-roadmap.md` |
| Definition of Done | seção do cartão + gates das skills | `## Definition of Done` |
| Anexos e evidências | seções do cartão | `## Delivery`, `## Review` |
| Confluence / specs | documentos RUP | `docs/<fase>/cp-*.md` |

## 5. Catálogo de documentos e templates

### 5.1 Discovery (`docs/01-inception/cp-discover.md`)

- **Gera:** `cp-discover` (agente conduz a conversa, uma pergunta por vez).
- **Para que serve:** ancora todos os documentos seguintes. É embutido primeiro em cada pacote de trabalho.
- **Gate:** o agente só grava depois que o usuário confirma o resumo.
- **Gravar:** `run.py --record FILE|- "<ideia>"`.

```markdown
## Problem
Quem sofre o quê hoje e quanto custa. Sem solução aqui.

## Users
Tipos de usuário, o que cada um quer fazer, quem decide.

## Goals
Resultados observáveis (como notaremos que funcionou?).

## Non-goals
O que é razoável mas fica de fora por enquanto, e por quê.

## Anti-goals
O que isto nunca deve fazer ou virar.

## Constraints
Prazo, orçamento, time, tecnologia, regulação, sistemas existentes.

## Open questions
O que ainda não se sabe, quem responde, o que depende disso.
```

### 5.2 Documentos RUP por disciplina (`docs/<NN-fase>/cp-<skill>.md`)

- **Gera:** `cp-orchestrator --discipline <chave>` (ou `--auto` para a iteração inteira).
- **Formato único:** um `# <Papel>` por papel e um `## <Artefato>` por artefato, com o nome exato.
- **Gravar:** `run.py --record doc.md --phase <Fase>`. Faltou um artefato: exit 1 e nada é escrito.

```markdown
# <Papel>

## <Artefato 1>
...

## <Artefato 2>
...
```

Artefatos exigidos (nomes exatos):

| Skill | Papel | Artefatos |
|---|---|---|
| `cp-orchestrator` | RUP Orchestrator | Phase Classification; Software Development Plan (SDP); Business Case; Risk List; Software Sizing & Effort Estimation; Iteration Plan; Work Orders; Acceptance Criteria & Measurement Plan |
| `cp-environment` | Process Engineer | Development Case; Project-Specific Guidelines; Templates |
| `cp-business-modeling` | Business Process Analyst | Business Vision Document; Business Goals; Target-Organization Assessment; Business Use-Case Model; Business Actors; Business Glossary |
| | Business Designer | Business Analysis Model; Business Use-Case Realizations; Business Workers; Business Entities; Business Systems; Business Events; Business Rules; Supplementary Business Specifications; Business Architecture Document |
| `cp-requirements` | System Analyst | Stakeholder Requests; Vision Document; Use-Case Model Survey; System Actors; Glossary; Requirements Management Plan |
| | Requirements Specifier | Use Cases; Use-Case Packages; Supplementary Specifications (FURPS); Software Requirements Specification (SRS); Requirements Attributes |
| `cp-analysis-design` | Software Architect | Software Architecture Document (SAD) — 4+1 Views; Architectural Prototype / Proof-of-Concept; Design Guidelines |
| | Designer | Design Model; Use-Case Realizations; Design Classes; Design Subsystems & Design Packages; Interfaces; Analysis Model |
| | User-Interface Designer | Storyboards; Navigation Map; User-Interface Prototype |
| | Database Designer | Data Model; Object-Relational Mapping |
| | Capsule Designer | Capsules; Protocols; Events & Signals |
| `cp-implementation` | System Integrator | Integration Build Plan; Build |
| | Implementer | Implementation Elements; Implementation Subsystems; Developer Tests; Test Stubs & Testability Elements |
| `cp-test` | Test Manager | Test Plan; Test Evaluation Summary; Test Value Assessment |
| | Test Analyst | Test Ideas List; Test Cases; Test Data; Workload Analysis Model |
| | Test Designer | Test Strategy; Test Automation Architecture; Test Environment Configuration; Test Interface Specification |
| | Tester | Test Scripts; Test Suites; Test Log; Test Results |
| `cp-ccm` | Configuration Manager | Configuration Management Plan; Baselines |
| | Change Control Manager | Change Request (CR) |
| `cp-deployment` | Deployment Manager | Deployment Plan; Installation Material; Release Description / Release Notes |
| | Technical Writer | User Manual / User Documentation; Training Material |

Estimativa de tamanho: o `--estimate` calcula Use Case Points por código e grava
`cp-orchestrator-sizing.md`. O agente nunca faz a conta à mão.

### 5.3 Cartões (`kanban/<coluna>/<ID>.md`)

- **Gera:** `cp-backlog --new` ou `--derive` (a partir dos requisitos). Bugs: `cp-debug --open`.
- **Frontmatter** (o campo `status` sempre igual à pasta; a pasta vence):

```yaml
---
id: TK-012
type: task            # epic | story | task | bug
title: Título numa linha só     # não pode ser da forma [..]
status: 1-backlog
parent: ST-004        # task→story, story→epic; bug→story é opcional
priority: Should      # Must | Should | Could | Won't
source: cp-requirements#UC-01   # de onde veio, numa linha
created_at: 2026-11-19T10:00:00
updated_at: 2026-11-19T10:00:00
---
```

Épicos também levam `release` e `iteration`. Tarefa e bug em execução levam `branch`.

**Épico** (`EP-NNN`)

```markdown
# EP-001 — <título>

## Goal
## Scope
```

**História** (`ST-NNN`, precisa de um épico pai e de pelo menos um critério)

```markdown
# ST-001 — <título>

## User story
Como <quem>, quero <o quê>, para <por quê>.

## Acceptance criteria
- Cada bullet vira ST-001/AC-1, ST-001/AC-2 ...

## Definition of Done
Critérios atendidos, suíte verde, docs atualizados.
```

**Tarefa** (`TK-NNN`, precisa de uma história pai)

```markdown
# TK-001 — <título>

## Description
## Target files
caminho/do/arquivo.py
tests/test_arquivo.py
## Covers
ST-001/AC-1
ST-001/AC-2
```

Seções opcionais de "brief" (a pessoa ou o agente preenche; a skill nunca inventa):

```markdown
## Interfaces
Consumes: booking.book(slot: str) -> Booking
Produces: Booking.to_dict() -> dict
## Constraints
Requisitos do projeto copiados literalmente (versões, limites, regras de nome).
## Review focus
Modos de falha que nenhum teste desta tarefa cobre, um por linha, o mais provável primeiro.
```

**Bug** (`BUG-NNN`)

```markdown
## Symptom
## Reproduction
```

Depois, `cp-debug --diagnose` acrescenta `## Root cause` (com uma linha
`Evidence:`: o log, a entrada ou a fronteira que provou a causa). A entrega acrescenta
`## Fix` e `## Regression test`.

**Seções que as skills acrescentam ao cartão:** `## Delivery` (cp-build), `## Review`
(cp-review, as revisões anteriores ficam) e `## History`, sempre a última:

```
- 2026-11-19T11:21:03 1-backlog → 3-doing — started (agent)
```

Um pulo de colunas aparece como `⚠ skipped 4-review, 5-testing`. Isto é visível para quem revisa.

### 5.4 Entrega (`## Delivery`, via `cp-build --finish`)

- **Para que serve:** prova de que a tarefa foi feita com TDD.
- **Gate:** documento recusado se faltar seção, se o teste for trivial (`assert True`), se não
  citar um critério ou se faltar evidência vermelha.

````markdown
## What was done
Endpoint que devolve o slot reservado.

## Files changed
- app/booking.py
- tests/test_booking.py

## Tests
- tests/test_booking.py::test_book_slot_st_001_ac_1 — covers ST-001/AC-1

## Red evidence
### tests/test_booking.py::test_book_slot_st_001_ac_1
```
E   ImportError: cannot import name 'book' from 'app.booking'
```

## Verification
Command: python -m pytest -q
Result: exit 0, 42 passed in 3.1s
Commit: 9f2c1ab

## Mutation          (recomendado)
## Rulings           (recomendado: Ruling: <decisão> — <por quê> — <custo se errada>)
````

Sem repositório git ou sem commit: `Commit: none — <motivo>`.

### 5.5 Revisão (`## Review`, via `cp-review --record`)

- **Para que serve:** dois vereditos separados. Aprovar exige Spec `pass` e Quality `approved`.
- **Efeito:** `approved` move o cartão para `5-testing`. `changes requested` devolve para `3-doing`.

```markdown
## Verdict
approved            # ou: changes requested

## Spec
pass                # ou: gap

## Quality
approved            # ou: changes

## Findings
none
# ou:
- Cannot verify: <o que não deu para checar sem mais contexto>
```

`Cannot verify:` é pergunta em aberto, nunca aprovação silenciosa.

**Prova do app rodando (opcional, obrigatória se o perfil exigir).** Com `.context/verify/profile.json`
(gerado por `cp-environment --executable` e `--record-profile`), o pacote de revisão mostra como subir o app e
onde guardar a prova. A revisão pode ter:

```markdown
## Runtime
pass                # ou: fail, ou: not-applicable: <motivo>
- Evidence: caminho/para/a/prova.png
```

`pass` só vale com arquivos que existem e têm conteúdo. `fail` não combina com `approved`. Se o perfil tem
`required: true`, aprovar sem `## Runtime` é recusado. As skills nunca sobem o app: quem revisa sobe e exercita.

**Teste editado ou vermelho.** A entrega pode trazer `## Red triage`, uma linha por teste:
`- tests/test_login.py: stale — a rota mudou de propósito para /session`. As classes são `bug` (o produto
quebrou, o código foi consertado), `stale` (o contrato mudou de propósito) e `flaky` (ambiente, tempo ou dado).
Afrouxar ou apagar uma asserção só para passar é devolvido na revisão.
`cp-review --package ID` gera `.context/reviews/ID.md` para entregar ao revisor
em vez da sessão.

### 5.6a Pedido que acabou de chegar (`inbox/requests/REQ-NNN.md`, via `cp-discover --record-triage`)

- **Para que serve:** pedido vago ou avulso ("dá pra puxar o churn?") é classificado antes de virar trabalho.
- **Seções:** `## Request`, `## Class` (lookup, recurring, diagnostic, decision, exploration, validation),
  `## Questions` (decision, audience, definition, precision, deadline; `unknown` é resposta, chute não),
  `## Score` (value, urgency, effort de 1 a 5; a prioridade é calculada), `## Path` (answer-now, schedule,
  scope-first, redirect) e `## Reply` (a mensagem pronta para enviar).
- **Regra:** sem decisão por trás, a classe é `exploration` e o caminho é `scope-first`; o gravador recusa o resto.
- `--triage-queue` lista os abertos por prioridade. `schedule` vira descoberta ou cartão.

### 5.6b Lançamento e campanha (`docs/04-transition/cp-product-marketing-<modo>.md`)

- **Quem usa:** produto e growth. Modo `launch` (um produto ou uma feature de um produto existente) e `campaign`
  (engajamento e ativação, fora e dentro do produto).
- **Launch:** Positioning, Audience and Segments, Launch Plan, Messaging, Success Metrics, Risks and Dependencies,
  In-Product Work. **Campaign:** Engagement Goal, Segments and Triggers, Campaign Brief, Messaging, Measurement Plan,
  In-Product Work.
- **Regras:** `Success Metrics` e `Measurement Plan` precisam de número (meta e data). `In-Product Work` lista blocos
  `### [notification|walkthrough|banner|changelog|other] título` com `- Story:` e `- Criteria:`, ou `none — <motivo>`.
- `cp-product-marketing --cards` cria um épico e uma história por item, em `1-backlog`. **Nada é enviado nem
  publicado**: o texto de e-mail e de anúncio fica no documento para uma pessoa publicar.

### 5.6c Análise (`analytics/<data>-<título>.md`, via `cp-analytics --record`)

- **Seções:** `## Question`, `## Method`, `## Result` (com os números), `## Decision` (primeira linha `ship`, `iterate`,
  `stop` ou `inconclusive`), `## Caveats` e, opcional, `## Next` (`triage`, `discover` ou `none`) para o insight voltar
  à descoberta.
- **Dados externos:** Google Sheets e Metabase, só leitura. O dono aprova a fonte (`--source-add --approved-by`),
  a chave fica numa variável de ambiente (só o nome é gravado) e cada leitura deixa um recibo (fonte, hora, linhas, hash).

### 5.6 Bugs vindos de auditorias

**Segurança** (`cp-operation-pentest --record`): um bloco por candidato e uma seção de cobertura.
Só `Verdict: confirmed` abre um BUG.

```markdown
## Finding
Class: xss
Location: src/app/views.py:42
Evidence: <trecho com segredos e dados pessoais censurados>
Verdict: confirmed
Severity: high

## Coverage
- src/app/views.py: xss, injection
- src/app/utils.py: all
```

Enquanto algum par módulo × classe não estiver auditado nem dispensado, `--record` sai com
exit 1 e escreve `operation/pentest/closure.md`. Dispensar exige motivo:
`--waive PATH --reason "..."` (mínimo 12 caracteres).

**Design system** (`design-system/MASTER.md`, via `cp-ui --design-system --record`): a identidade
é decidida por uma pessoa, nunca pelo agente.

```markdown
# Design system — <produto>

## Style
Um parágrafo sobre a personalidade visual.

## Colors
- primary: #1D4ED8
- on_primary: #FFFFFF
- background: #FFFFFF
- foreground: #111827

## Typography
- heading: Inter
- body: Inter

## Decision
Chosen by: <nome da pessoa que decidiu>
Alternatives shown: A, B, C
Why: <motivo, nas palavras dela>
```

Cores só em hex de seis dígitos; contraste mínimo de 4.5:1 é checado. `--chosen-by`
precisa bater com `Chosen by`.

**Auditoria de UI** (`cp-ui --audit --record`): cada candidato é `confirmed`,
`dismissed — <motivo>` ou `cannot verify — <por quê>`. Os sete itens do checklist
levam `ok`, `finding`, `not-applicable` ou `not-verified`, sempre com evidência. Sem
evidência a resposta é `not-verified`. Cada achado confirmado vira um BUG por regra e
arquivo. O relatório vai para `ui/audits/<data>.md`. O bug fecha com
`cp-ui --audit --verify BUG-NNN`.

**Testes** (`cp-test --audit`): `tests/profile.json`, `baseline.md`, `static-audit.md`,
`mutation/report.md`, `triage.md` e `closure.md`. Cada módulo precisa de um veredito
(auditado, dispensado com motivo, bloqueado ou nunca auditado) antes de a suíte poder
ser chamada de boa. Lacunas reais viram cartões.

### 5.7 Memória do projeto

| Arquivo | Conteúdo | Quando muda |
|---|---|---|
| `tracking/decisions.md` | ADR com data, status, contexto, decisão e consequências | decisão relevante |
| `tracking/progress.md` | estado e próximos passos | a cada entrega relevante |
| `tracking/rup-log.md` | uma linha por escrita das skills | automático |
| `inbox/*` | itens brutos antes da triagem; depois vão para `processed/` ou viram cartão | triagem |

## 6. GitHub no lugar do Jira

### O que já funciona hoje

Os cartões, documentos e ADRs são arquivos no repositório. Portanto o GitHub já dá:

- **Histórico e autoria:** `git log` e `git blame` em cada cartão.
- **Revisão:** pull request com diff do cartão, da entrega e do documento.
- **Ligação com código:** o `branch` do cartão (`tk-001-...`) é o nome da branch.
- **Backup e busca:** busca de código do GitHub encontra qualquer ID.

### Peças do GitHub (templates, board e importação já existem; CI e branch protection seguem como proposta)

Templates, Project e CODEOWNERS: `cp-backlog --github-templates`, `--github sync --project` e `--github pull`. Do Jira: `--jira-import`.

| Peça | Para quê |
|---|---|
| `.github/ISSUE_TEMPLATE/` com formulários de ideia, bug e tarefa | pessoas fora do fluxo de agentes registrarem entrada; ela cai em `inbox/` e é triada para cartão |
| `.github/pull_request_template.md` espelhando o `## Delivery` | PR com as mesmas seções da entrega |
| `.github/CODEOWNERS` em `.context/` e `design-system/` | decisões de produto passam por dono |
| GitHub Projects com as 8 colunas do kanban | visão de board para quem não abre arquivos; é espelho, a fonte continua sendo o cartão |
| CI que roda a validação dos cartões | impedir cartão inválido ou `status` diferente da pasta |
| Branch protection em `main` | exigir PR e CI verde |

Rascunho do template de PR (proposta):

```markdown
## Cartão
Closes TK-000   <!-- ID do cartão -->

## What was done
## Files changed
## Tests
<!-- path::teste — covers ST-000/AC-0 -->
## Red evidence
## Verification
Command:
Result:
Commit:
```

## 7. Regras do time

1. Todo trabalho tem um cartão. Sem cartão, sem entrega.
2. Cartão novo entra por `cp-backlog` (ou pelo `inbox/` e triagem). Não se cria arquivo de cartão à mão.
3. Mova cartões com `cp-backlog --move ID COLUMN --reason "..."`. O motivo é obrigatório e vai para o `## History`.
4. Teste primeiro, vermelho primeiro. Uma entrega sem evidência vermelha e sem `## Verification` é recusada.
5. Revisão com dois vereditos. Dúvida vira `Cannot verify:`, não aprovação.
6. Decisão relevante vira ADR em `tracking/decisions.md`, com contexto e consequências.
7. Antes de commitar: `git status --short` (commit parcial é o erro mais comum) e rodar a suíte.
8. Nunca edite `docs/06-board.md` nem `docs/06-roadmap.md`.
   Pedido avulso passa pela triagem antes de virar trabalho. Chave de API nunca vai para o chat nem para o repositório.
9. `.context/` vai no mesmo commit do código que ele descreve.

## 8. Limites conhecidos (leia antes de apresentar ao time)

- **IDs sequenciais e branches paralelas.** O próximo ID é o maior existente + 1. Duas pessoas
  criando cartões em branches diferentes podem gerar o mesmo ID e conflitar no merge. O Jira
  não tem esse problema. Mitigação: criar cartões na `main` e só depois abrir a branch.
- **Board e roadmap gerados** (`06-board.md`, `06-roadmap.md`) conflitam em merges. A resolução é
  regenerar com `cp-backlog --roadmap`, não resolver à mão.
- **Quem não usa o terminal** não vê o board sem uma visão pronta. O GitHub Projects da seção 6
  resolve isso: `cp-backlog --github sync --project` espelha os cartões como Issues e coluna do Project.
- **Sem notificação, atribuição ou SLA nativos.** Cartões não têm responsável, estimativa em
  campo estruturado nem alerta de prazo. Isso teria que vir do GitHub (Issues, Projects) ou
  ser aceito como perda.
- **Sem permissões por papel.** Quem tem acesso ao repositório pode editar qualquer cartão.
  CODEOWNERS e branch protection compensam parte disso.
- **A validação cobre a forma, não o conteúdo.** Os scripts garantem as seções, os links entre
  critérios e testes e a evidência vermelha. A qualidade do que está escrito depende de quem
  escreve e de quem revisa.
- **Migração do Jira.** `cp-backlog --jira-import` importa o CSV (use `--open-only` para só os itens abertos); campos
  que o Jira tem e o cartão não tem (responsável, estimativa estruturada, SLA) não vêm.
