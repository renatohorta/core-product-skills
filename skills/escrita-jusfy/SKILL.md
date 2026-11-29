---
name: escrita-jusfy
description: "Use whenever you write or rewrite any text for Jusfy people or customers, in PT-BR: Slack messages and threads, requests to another team, bug/incident reports, decisions, status reports, launch notes, e-mails, docs, plans, Jira cards. Makes the text objective (pyramid principle: the point first), concise, with owner and ask, in the words Jusfy actually uses, and free of AI slop. Includes formats per message type, a company glossary, ambiguity traps and a checker script."
---

# Escrita Jusfy

O objetivo é que qualquer texto da Jusfy diga o essencial na primeira frase, com as palavras que o time usa, e que
ninguém precise ler duas vezes para saber **o que aconteceu, o que foi decidido, quem faz e o que se pede**.

## 1. Comece pelo ponto (princípio da pirâmide)

```
1ª frase   → a resposta, a decisão, o pedido ou o objetivo
depois     → 2 a 5 pontos que sustentam, cada um começando pelo que importa
por último → detalhe, contexto, links
```

Teste: **se a pessoa ler só a primeira frase, ela sabe o essencial?** Se não, reescreva a primeira frase.

| Não | Sim |
|---|---|
| "Ontem tivemos uma reunião com a Plataforma, discutimos vários pontos sobre créditos e chegamos à conclusão de que…" | "A carteira de créditos fica por cliente da TR, não por advogado. Decidimos ontem com a Plataforma." |
| "Gostaria de compartilhar alguns pontos sobre o boleto do plano Black…" | "O boleto do plano Black venceu ontem para 3 contas sem cobrar. @pagamentos, olham hoje?" |

## 2. As regras

1. **A primeira frase é o ponto.** Nunca saudação, contexto ou "passando para avisar".
2. **Um assunto por mensagem.** Outro assunto, outra thread.
3. **Pedido e próximo passo: uma pessoa, uma ação, uma data.** "@<pessoa do Financeiro>, preenche o forms até quarta?"
   Grupo só para aviso; pedido vai para uma pessoa. Uma pergunta por pedido ("dá pra fazer rollback hoje?"), não
   "fix ou rollback?". "Ajuda para X" não é pedido.
4. **Decisão explícita**: com o verbo decidir ("Decidimos manter o iframe até janeiro"), quem decidiu e o porquê em uma frase.
5. **Número, data e nome da coisa no lugar de adjetivo.** "6 chamados desde segunda", não "volume relevante".
6. **Diga o que não muda**, o que não bloqueia e o que fazer com o que já está no meio de uma mudança.
7. **Assuma o limite do dado e o próprio erro**, sem rodeio. "É um primeiro sinal." "Errei no dia 16: o certo é…"
8. **O essencial não pode ser lacuna.** Sem saber o dono, o problema ou o efeito para o cliente, pergunte antes de
   enviar. Lacuna no detalhe pode (`<?>`); no ponto, não.
9. **Confira a coerência**: a causa explica o efeito, a paliativa resolve, a data bate com o dia da semana.
10. **Curto e falado.** Frase curta, voz ativa, palavra comum, parágrafo de até 3 linhas, cabe numa tela. Lista só
    para coisas paralelas. Soa como você falando com o time, não como comunicado.

## 3. Formatos por tipo de mensagem

Os formatos estão em `references/exemplos.md`, com pares antes/depois: pedido para outro time · relato de problema ·
aviso de incidente · decisão · status · anúncio · pergunta · repasse de lead ou caso · mudança de processo ·
documento/plano · e-mail para cliente · convite.

**Os formatos são ordem, não texto.** Não copie palavras dos modelos nem dos exemplos: escreva com as suas.

- **Título**: `[Assunto em poucas palavras]`, o nome da coisa. Dono vai com `@`, nunca entre colchetes.
- **Documento, plano, épico**: a introdução diz só o objetivo ("O objetivo é <isto> para <este resultado>"), em 1 a 3
  frases. Épico ou card: **Hoje** (o estado) · **Problema** (o que o advogado ou o time perde, com número) · **Entrega** ·
  **Ganho**, uma linha cada. Nome de épico: verbo + resultado, 4 a 9 palavras, que alguém de outro time entenda.
- **Texto para cliente** (e-mail, WhatsApp, tela, macro): "você", sem jargão interno, sem emoji fora do WhatsApp.
  Não culpe tribunal, banco ou fornecedor sem confirmar; se o assunto toca prazo processual, diga o que acontece
  com o prazo. Regras em `references/texto-para-cliente.md`.

## 4. As palavras da Jusfy

**Se ninguém do time fala a palavra no Slack, ela não entra.** Tradução forçada e palavra de ofício denunciam texto
de IA.

- Procure o termo em `references/glossario.md` antes de inventar. Troque palavras de IA pelas do time com
  `references/troque.md`.
- Termos com dois sentidos estão em `references/armadilhas.md`. Diga qual:
  - **cliente**: o advogado/escritório, ou o cliente do advogado.
  - **régua**: de cobrança (Pagamentos, Jusfy Pay) ou de e-mail (marketing). Para risco, "regras".
  - **lead**: da Jusfy (HubSpot) ou "lead do JusMatch". "Oportunidade" só no texto para o advogado.
  - **plano**: B2C (Core, Ultimate, Black) ou plano B2B (P1–P7).
  - **cobrança**: o que a Jusfy cobra, ou o que o advogado cobra do cliente dele (Jusfy Pay).
  - **estorno × reembolso**: escolha um; não use os dois como sinônimos.
- Inglês do dia a dia fica (deploy, rollout, flag, card, task, lead, deal, churn, MRR). Inglês de enfeite sai.

## 5. Sem cara de IA

O time rejeita texto de IA porque ele esconde quem faz, o que foi decidido e o que se pede. Catálogo completo em
`references/anti-slop.md`; os sinais mais comuns:

<!-- checar: off -->
- abertura vazia ("Hey, time! Tudo bem?", "Passando para comunicar", "Como parte da evolução…");
- pergunta retórica como título ("Por que isso importa?"), emoji em cada bloco, negrito em meia frase;
- muletas (robusto, garantir, otimizar, alavancar, jornada, ecossistema, solução) e conectivos vazios (vale
  ressaltar, sendo assim, nesse sentido, em suma);
- calques (endereçar, performar, mitigar, a nível de) e inglês de enfeite (ownership, deliverable, insights);
- "não é só X, é Y", tríade de adjetivos, travessão para aparte, slogan no fim, "fico à disposição".
<!-- checar: on -->

## 6. Checklist (o único)

1. A primeira frase diz o ponto?
2. Cada pedido e próximo passo tem @pessoa, ação e data?
3. Adjetivo virou número, nome ou data? Termo ambíguo diz qual?
4. A causa explica o efeito, a paliativa resolve, a data bate com o dia?
5. Cabe numa tela, soa como você falando, e nenhuma frase veio copiada do modelo?
6. Rodei o checador e li cada sinal (é dica, não regra)?

```bash
python3 scripts/checar.py texto.md              # ou: pbpaste | python3 scripts/checar.py -
python3 scripts/checar.py --externo email.md    # texto para cliente: aponta jargão interno
python3 scripts/checar.py --blocos msgs.md      # várias mensagens separadas por --- ou ##
```
