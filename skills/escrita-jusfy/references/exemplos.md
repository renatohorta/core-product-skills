# Exemplos por tipo de mensagem

Aqui moram os formatos de todos os tipos de mensagem (1 a 12). Para cada tipo: o formato em poucas linhas, um par
**Antes (IA) / Depois** e, quando existe, um trecho real bom (anonimizado: pessoas viram papéis, sem dado de cliente
nem valor de contrato). O formato é ordem, não texto: não copie as palavras do "Depois".

Antes de enviar, passe no checklist do `SKILL.md` (§Checklist). Ele é o único.

Convenção: `[Tópico]` só no título. Dono e destinatário sempre com `@` (`@dono: entrega até dd/mm`), nunca `[Dono]`.

**Estrutura base para texto sério** (adapte ao tipo):
`[Tópico]` no título → uma linha dizendo por que o texto existe → contexto em bullets, um fato por linha, de causa
para efeito → a decisão, com o verbo decidir → itens numerados com `@dono:` → o corte ("o que não bloqueia") → pedido nominal com prazo.
Quando o texto é uma pergunta: "Meus objetivos com essa thread: • … • …".

---

## 1. Pedido para outro time

**Formato**
- Título `[Tópico]` + o que você precisa e o que isso destrava. Pedido para uma pessoa (`@`), não para o grupo.
- Pedidos numerados, cada um com o dado exato que falta (rota, id, ambiente).
- Qual é o mais urgente e até quando.
- Sem "Contexto e objetivo": o contexto cabe na primeira linha.

**Antes (IA)** (engenharia)
> :dart: **Contexto e Objetivo**
> No âmbito da iniciativa white label, é fundamental garantir que a b2b-api possua os recursos necessários para
> operar de forma robusta e segura. Nesse sentido, identificamos três dependências críticas junto ao time de
> Plataforma — cada uma essencial para destravar a jornada de provisionamento.
> :key: **1. Credenciais** … :gear: **2. Provisionamento** … :moneybag: **3. Créditos** …
> **Por que isso importa?** Não se trata apenas de configuração, mas de viabilizar a entrega de valor ao parceiro.
> Fico à disposição para qualquer dúvida!

**Depois**
> **[White label] 3 pedidos pra Plataforma, bloqueiam FT-4259**
> 1. Client do Hydra pra b2b-api (client_credentials, audiências `jusfy` e `credits`). Preciso de id e secret de dev,
>    stg e prod.
> 2. Rota de provisionamento de conta (FT-4265): hoje uso `POST /api/internal/partners/accounts`. Esse path serve?
> 3. Rota de crédito (FT-4280): idempotência por (tenantId, orderId), porque o pedido só é único dentro do tenant.
>
> O 1 bloqueia hoje; preciso até quarta. 2 e 3 dá pra fechar no checkpoint de quinta.
> @TL Plataforma

**Real (bom)** (EM para o TL de outra squad, plano white label)
> Por favor priorize P2, P3.4, P3.5 e P3.6, que são as tarefas que destravam o maior número de blocos.

---

## 2. Relato de problema / bug

**Formato**
- Primeira linha: o sintoma, do ponto de vista do cliente.
- Recorte: desde quando, quantos casos, onde acontece e onde não acontece.
- Um identificador para reproduzir (id da conta, CNJ, link do chamado), nunca dado pessoal.
- O que você já testou e o que o suporte está fazendo enquanto isso.
- Pergunta direta para quem resolve.

**Antes (IA)** (suporte)
> Boa tarde, pessoal! Tudo bem? :wave:
> Em virtude dos últimos chamados que estamos atuando, gostaria de compartilhar uma demanda **importante**
> relacionada à experiência de acesso dos nossos clientes. Identificamos que o envio do e-mail de validação não está
> performando conforme o esperado, impactando negativamente a jornada de onboarding. Sendo assim, conseguem nos ajudar
> a endereçar essa questão de forma ágil? Fico à disposição!

**Depois**
> **E-mail de validação não chega para quem não usa Gmail**
> Desde segunda, 6 chamados. Com @gmail chega; com @outlook e domínio próprio do escritório, não chega nem no spam.
> Exemplo para reproduzir: conta `<id>`, cadastro 28/08 às 10h.
> @<TL Plataforma>, consegue olhar hoje? Enquanto isso, o suporte libera o acesso pelo Backoffice.

**Real (bom)** (suporte → Plataforma)
> Estou com dois clientes que criaram sub usuários hoje. Nenhum consegue acessar.
> 1. Nenhum dos dois consegue acessar 2. Ambos criados hoje 3. A limitação de sub usuários está valendo?

---

## 3. Aviso de incidente

**Formato**
- Primeira linha: o que quebrou, para quem, e o estado agora (resolvido / em andamento).
- Desde quando e quanto tempo durou.
- O que o suporte deve dizer ao cliente.
- Quem está olhando e quando vem a próxima atualização.
- Causa e postmortem depois, em outra mensagem ou doc.

**Antes (IA)** (engenharia → empresa)
> :rotating_light: **Comunicado Importante – Instabilidade no Envio de E-mails** :rotating_light:
> **O que aconteceu?** Identificamos uma instabilidade pontual em nosso provedor de e-mails, impactando a experiência
> de parte dos usuários. **Por que isso importa?** A comunicação é essencial na jornada do advogado.
> **Próximos passos:** • Monitoramento • Análise de causa raiz • Melhoria contínua
> Agradecemos a compreensão de todos! :pray:

**Depois**
> **[Incidente] E-mails para Hotmail e Outlook com atraso de até 2h, em andamento**
> Desde 9h40 de hoje. Gmail e domínio próprio chegam normal.
> Suporte: o e-mail vai chegar, não precisa reenviar. Se o cliente precisa acessar já, liberem pelo Backoffice.
> @<pessoa de Plataforma> está com o provedor. Próxima atualização aqui às 12h.

**Real (bom)** (engenharia → suporte)
> [Report] Identificamos que uma das melhorias que subimos agora pouco estava direcionando os clientes da área logada
> para o login. Resolvemos em 6 minutos.

---

## 4. Decisão

**Formato**
- A decisão, com o verbo decidir, na primeira ou segunda linha ("Decidimos …"), e quem decidiu.
- As opções em uma linha cada e o trade-off em duas linhas.
- O porquê em uma frase.
- O que muda, quem faz e a partir de quando.
- Para decisão de exceção, a prova (link) embaixo.

**Antes (IA)** (financeiro / Jusfy Pay)
> Após uma análise aprofundada do cenário, entendemos que existem diferentes caminhos possíveis para tratar casos de
> antecipação com chargeback posterior. Para avançarmos, o ideal seria termos a definição de alguns pontos:
> • Qual será a conduta padrão? • Quem terá autonomia para aprovar exceções? • Qual fundamentação utilizar?
> • Como comunicar o cliente? Contamos com o alinhamento de todos para seguirmos de forma segura e eficiente.

**Depois**
> **[Jusfy Pay] Chargeback depois de antecipação: decidimos descontar da carteira**
> • Se o saldo cobre, desconta e segue. O advogado recebe o aviso automático.
> • Se o saldo fica negativo, a conta trava saque até zerar. Exceção só com aprovação da liderança do Jusfy Pay.
> Por quê: é o mesmo tratamento do chargeback sem antecipação; não cria regra nova para o suporte.
> @<PM Jusfy Pay>: macro para o suporte até sexta. Vale a partir de segunda. Decidido pela liderança do Jusfy Pay.

**Real (bom na estrutura: opções, trade-off, decisão; não copie as palavras)** (EM, decisão de arquitetura de front)
> Discutimos duas opções: (1) incorporar ao monolito de front; (2) deployar como um front separado. De forma muito
> simples, o trade-off é: a opção (1) evita alguns iframes; a opção (2) evita que a gente adicione mais código no front
> plataforma. A decisão é: vamos fazer a opção (2).

**Real (bom)** (financeiro respondendo ao suporte)
> Pode liberar o pagamento.
> O chargeback descontou o valor da carteira, mas houve outro pagamento da mesma cliente final, deixando o saldo positivo.
> [links das duas transações]

---

## 5. Status / report semanal

**Formato**
- Título com squad e semana.
- Uma linha por iniciativa: farol (🟢🟡🔴 ou ✅), o que aconteceu e a data do próximo marco. Card no link.
- Um aprendizado com número, e o que ele significa em uma linha.
- Próxima semana: 2 ou 3 coisas. Bloqueio com dono, se houver.

**Antes (IA)** (produto)
> :bar_chart: **Status Report Semanal – Squad Jornada**
> :jigsaw: **Visão Geral:** Seguimos avançando de forma consistente nas iniciativas estratégicas, com entregas
> relevantes que reforçam nossa visão de produto. :sparkles: **Destaques:** Fechadas a JUS2-165, a JUS2-153 e a
> JUS2-152, além de avanços significativos na JUS2-170. :pushpin: **Insights:** Observamos oportunidades importantes
> de alavancar a adoção. :rocket: **Próximos passos:** Continuar evoluindo!

**Depois**
> **[Jornada] semana 23–27/11: 1 em risco**
> ✅ JusMatch · Nova vitrine: no ar para toda a base (épico)
> 🟢 JusMatch · Casos parecidos: primeiras partes no ar; lançamento 01/12 (épico)
> 🟡 Documentos no Strands: falta o upload em lote; trava em Plataforma, @<TL Plataforma> responde até terça
> 📊 Só 3,9% das contas pagantes ativas compraram algum lead. Falta comprador, não falta lead.
> ➡ Próxima semana: lançar Casos parecidos; testar oferta de lead no onboarding.

**Real (bom)** (marketing, status de frente)
> Pessoal, segue os ajustes:
> 1º Incluímos de novo os planos personalizados abaixo do componente de planos.
> 2º Fizemos a nova home B2B.
> 3º O monitoramento ainda está no fluxo antigo, finalizamos segunda.

---

## 6. Anúncio de lançamento

**Formato**
- Título `[Tipo - Área] Nome da coisa`.
- 1 ou 2 frases: o que o advogado (ou o time) passa a fazer.
- Por que: o problema de antes, com número se tiver.
- Como vamos medir, em uma linha. Onde reportar bug, só se não for a própria thread.
- Parabéns ao time em uma linha. Aba nova = 4 linhas; não 30.

**Antes (IA)** (suporte / CS)
> **Chegou a nova Central de Atendimento!** :raised_hands::rocket:
> Com o objetivo de tornar nosso atendimento mais inteligente, ágil e eficiente, lançamos uma experiência omnichannel
> que transforma a jornada do cliente. **Mas afinal… o que muda na prática?**
> > *01 — Um único ponto de contato* > *02 — IA assertiva* > *03 — Mais proximidade*
> *Mais simples para o cliente. Mais inteligente para a Jusfy.* :green_heart:

**Depois**
> **[Lançamento - Atendimento] Central de Atendimento no WhatsApp**
> A partir de hoje o cliente fala com a gente por um único WhatsApp. A IA responde primeiro (acesso, plano, segunda
> via); se precisar de humano, a conversa segue no HubSpot com o histórico. Humano: seg–sex, 9h–18h.
> Vamos medir: % resolvido pela IA e tempo até a primeira resposta humana.
> Parabéns, time de Atendimento e de IA!

**Real (bom)** (produto, formato da casa)
> [Melhoria - Área do Cliente] Aba Documentos na ficha do cliente
> A ficha do cliente agora mostra todos os arquivos do Drive vinculados a ele. O advogado abre o cliente e vê se falta
> documento.
> Vamos medir: % de contas ativas que abrem a aba em 30 dias e % de documentos do Drive vinculados a um cliente.

---

## 7. Pergunta

**Formato**
- A pergunta na primeira linha, fechada se possível (sim/não, número, A ou B).
- Por que pergunta agora (prazo, cliente esperando, fim de semana).
- Para quem (@), e o que você já sabe.
- Várias perguntas: numere, uma por item. Pergunta grande: "Meus objetivos com essa thread".

**Antes (IA)** (comercial / growth)
> Olá, time! Espero que estejam todos bem! :blush:
> Gostaria de trazer uma reflexão importante a respeito das expectativas de performance das campanhas de Ads. Nesse
> sentido, um lead nos questionou sobre a previsibilidade de resultados, o que nos levou a considerar se não seria
> interessante estruturarmos uma abordagem mais assertiva para esse tipo de questionamento, alavancando a conversão.

**Depois**
> @<pessoa de Growth>, conseguimos estimar custo por lead para Consumidor e Família no MT?
> O lead perguntou quantos leads consegue com um investimento mensal fixo. Reunião com ele amanhã às 14h.
> Se não dá pra estimar, me digam e eu explico que é expectativa, não garantia.

**Real (bom)** (EM, pergunta para entender um contexto)
> **[Consultas de fornecedor]** Queria algumas aqui pra eu pegar o contexto: 1- … 2- … 3- …
> Meus objetivos com essa thread:
> • Entender o contexto atual
> • Ver se estamos bem de observabilidade
> • Usar o trabalho pra dar uma visibilidade melhor pro financeiro.

---

## 8. Repasse / handoff de lead ou caso

**Formato**
- Menção de quem assume (uma pessoa) + link (deal, chamado, processo).
- Uma linha: quem é (sem dado pessoal), o que quer, desde quando.
- O que já foi dito ao cliente e o que foi prometido.
- Prazo, se o cliente está esperando.

**Antes (IA)** (comercial → CS)
> Olá, pessoal! Tudo bem por aí? Passando para compartilhar uma oportunidade muito interessante que chegou até mim e
> que acredito que possa fazer mais sentido para o time de CS, considerando o perfil e as necessidades do cliente.
> Trata-se de um escritório com grande potencial que demonstrou interesse em nossas soluções. Sendo assim, gostaria de
> realizar o handoff para que possam dar continuidade ao atendimento. Qualquer dúvida, estou à disposição!

**Depois**
> @<pessoa do CS> `<link do deal>`: escritório já cliente B2C, quer o JusScore no plano atual.
> Falei que você entra em contato até amanhã. Não falei de preço.

---

## 9. Comunicado de mudança de processo

**Formato**
- Primeira linha: a regra nova e a partir de quando.
- O porquê, em uma frase (o que deu errado, com número).
- O que fazer, em uma linha, com o caminho exato (formulário, link, canal) e o prazo de resposta, se houver.
- Para quem vale, a partir de quando, e o que fazer com o que já está no meio.
- Para quem não vale, se houver dúvida real.
- Quem responde o que não cabe no caminho (uma pessoa, com @); quando você volta com o resultado.

**Antes (IA)** (pessoas / financeiro)
> :warning: **Novo fluxo de reembolso de despesas!**
> Com o objetivo de trazer mais agilidade, transparência e controle para o processo de reembolso, informamos que as
> solicitações passarão a ser centralizadas em uma nova ferramenta, otimizando o fluxo de aprovações e assegurando a
> conformidade das prestações de contas. Contamos com a colaboração de todos! :handshake:

**Depois**
> **[Reembolso] A partir de terça (01/12), despesa só é reembolsada se for lançada no VExpenses em até 5 dias**
> Em novembro, 23 reembolsos atrasaram porque o comprovante chegou por e-mail sem a aprovação do líder.
> No app: foto do comprovante e categoria. Seu líder aprova lá; o pagamento sai na sexta seguinte.
> Despesa de novembro ainda não enviada: mande pelo e-mail antigo até sexta (04/12). Depois disso, só pelo VExpenses.
> Cartão corporativo fica fora: a fatura vem direto para o Financeiro.
> Sem acesso ao app? @<pessoa do Financeiro> libera até segunda.

**Real (bom)** (financeiro, aviso para a empresa)
> O pedido da nota fiscal chegará hoje em um formato novo: vocês vão receber um e-mail do financeiro com o valor da
> nota e um botão "Enviar nota fiscal". É só clicar e anexar o PDF da nota. É só me chamar.

**Real (bom)** (financeiro, com o caso da transição)
> A partir de hoje (23/01), cobrança fora da plataforma é só por link de pagamento. Não passem mais a
> chave PIX avulsa. Se cair um PIX na chave antiga: aceitem o comprovante, orientem sobre o link e me avisem
> aqui. Em 1 semana eu trago aqui quantas cobranças já foram pelo link.

---

## 10. Documento / plano curto

**Formato**
- Título `[Plano …]` + "O objetivo é <fazer isto> para <este resultado>." Uma a três frases, sem histórico.
- Contexto em bullets de causa → efeito, se precisar.
- Itens numerados com `@dono:` no item; dependência escrita ("3 depende de 1").
- O corte: "Concluindo de 1 a N temos X. O ponto (k) não bloqueia."
- Pedido final nominal com data. Detalhe fica em doc linkado.

**Antes (IA)** (pessoas)
> **Plano Estratégico de Onboarding 2027**
> **1. Contexto** A Jusfy vive um momento de crescimento acelerado, o que torna fundamental garantir uma experiência
> de integração robusta, humanizada e escalável. **2. Objetivos** • Engajamento • Pertencimento • Produtividade
> **3. Pilares** … **4. Cronograma** … **5. Próximos passos** • Alinhar com lideranças • Validar materiais
> **6. Conclusão** Em suma, o novo onboarding reforça nossa cultura e alavanca a performance dos novos talentos.

**Depois**
> **[Plano Onboarding 2027]**
> O objetivo é que quem entra tenha acesso, padrinho e primeira tarefa no primeiro dia.
> O contexto é:
> • Em 2027 entram mais pessoas por mês do que em 2026
> • Hoje acesso e equipamento são pedidos por pessoa, sem lista
> • Por isso, parte de quem entra passa o primeiro dia sem acesso
> 1. @<pessoa de Pessoas>: checklist de entrada por área, no Notion, até 15/12.
> 2. @<pessoa de TI>: acessos criados pelo checklist, um dia antes da entrada. Depende de 1.
> 3. @liderancas: cada uma escolhe padrinho e primeira tarefa na semana anterior.
> 1 a 3 é o mínimo para janeiro. Trilha de cultura não bloqueia; vem em fevereiro.
> @liderancas, mandem até 10/12 o que falta no checklist da sua área.

**Real (bom)** (EM, plano de virada; dono adaptado para `@`)
> **[Plano Virada Novo GDC]**
> 1. @eng-dados: carga dados antigo-GDC → novo-GDC … 8. @time-gdc: testar novo sistema.
> Concluindo de 1 a 8 teremos o novo-GDC em produção. Esse é o ponto de corte e nosso foco e objetivo prioritário.
> Os pontos (5) e (7) não bloqueiam a virada.

**Real (bom)** (EM, contexto em bullets de causa → efeito)
> O contexto é:
> • Estamos acelerando white label e B2B
> • Isso tá obrigando a gente a revisar nossas entidades de dados
> • Essas mudanças forçam migrações que mudam a estrutura dos dbs
> • Isso eventualmente quebra as pipes de dados

---

## 11. E-mail para cliente (escritório, parceiro)

**Formato**
- Assunto = o ponto, não o nome do relatório ("Novembro: 37 processos novos, nenhum andamento perdido").
- Saudação curta ("Olá, <nome>,") pode; a 1ª frase depois dela é o ponto.
- Se houve falha: o que o cliente perdeu (ou não perdeu) vem antes de qualquer número bom.
- Termos do cliente, não os internos (captura → busca; distribuição → processos novos em nome do escritório).
  Ver `texto-para-cliente.md`.
- O que a pessoa precisa fazer, ou que não precisa fazer nada.
- Fecho: como tirar dúvida (responder o e-mail) + nome e cargo.

**Antes (IA)** (CS → escritório)
> Assunto: Relatório Mensal de Monitoramento – Novembro
> Prezada Dra. [Nome], espero que esteja bem!
> É com grande satisfação que compartilhamos o relatório mensal da sua conta. Nossa solução de captura identificou
> 37 novas distribuições, reforçando nosso compromisso com a sua produtividade. Vale ressaltar que, em virtude de
> uma instabilidade pontual, alguns andamentos podem ter sido impactados. Seguimos à disposição!

**Depois**
> **Assunto: Novembro: nenhum andamento perdido e 37 processos novos**
> Olá, Dra. [Nome],
> Nenhum andamento dos seus processos ficou de fora em novembro. Entre 10 e 12/11, os do TJ-X chegaram com até
> 1 dia de atraso; conferimos um por um e todos estão na Jusfy.
> A busca também encontrou 37 processos novos em nome do escritório, já na sua lista de processos.
> Você não precisa fazer nada. Se tiver dúvida, responda este e-mail.
> [Nome] · Customer Success, Jusfy

---

## 12. Convite (All Hands, evento, reunião)

**Formato**
- Título `[Evento]` + dia da semana, dd/mm, hh–hh, onde (presencial, online ou os dois).
- Pauta em uma linha e quem conduz.
- Para quem; se é obrigatório; se precisa confirmar.
- O que a pessoa faz ou leva antes (pergunta, forms, acesso liberado) e até quando.
- Link. Se grava ou não.

**Antes (IA)** (pessoas)
> :tada: **Save the date: All Hands de Dezembro!** :tada:
> Olá, time! Espero que estejam todos bem! É com muita alegria que convidamos todos para o nosso All Hands, um
> momento especial de conexão, alinhamento estratégico e celebração das nossas conquistas. Não percam!
> Contamos com a presença de todos! :rocket:

**Depois**
> **[All Hands] Quinta, 17/12, 16h–17h30, no escritório e no Meet `<link>`**
> Pauta: resultado de 2026, metas de 2027 por área e 20 min de perguntas. Conduzem o CEO e o CPO.
> Para toda a Jusfy, sem confirmação. Pergunta para a mesa vai no forms `<link>` até terça (15/12).
> Fica gravado; o link da gravação sai neste canal na sexta.
