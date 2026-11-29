# Vocabulário: como a Jusfy escreve PARA O CLIENTE

Levantamento em 28/11/2026, só leitura de canais públicos, ago–nov/2026. Foco: o texto que chega ao advogado, ao
escritório, ao cliente B2B ou ao parceiro (e-mail, WhatsApp, macro/snippet do atendimento, banner, modal, mensagem de
erro, onboarding, régua de cobrança).

Fontes: #squad-jusfy-pay (com o doc de copys da Antecipação linkado lá, out), #squad-pagamentos, #squad-checkout,
#reports-plataforma-engenharia, #squad-jornada, #squad-gdc-sala-1, #squad-gdc-sala-2, #atualizações-jusfy,
#jusfy-agency-ads-e-gestão-de-clientes, #feedbacks-clientes, #temp-acessos-credits, #squad-plataforma-engenharia,
#squad-b2b, #squad-sre-devops, #afiliados. Cerca de 20 pessoas: PMs, atendimento, Ops/CRM, marketing, engenharia.

> **O que não apareceu no Slack.** Não há artigo de base de conhecimento, push ou release note para cliente colado
> em canal público. Push só aparece como ideia ("testar via App (push notification) para não gerar custo", PM, nov).
> Novidade de produto não tem envio recorrente: "O que fazemos é enviar emails pontuais pós alguns lançamentos
> importantes" (PM, nov). A base de conhecimento existe no HubSpot e alimenta a IA do atendimento. A maior parte da
> copy real está em docs linkados e em prints. Quando a copy vier do doc, isso está indicado.

---

## 1. Como a Jusfy trata o cliente

| Aspecto | Como é | Evidência |
|---|---|---|
| **Pronome** | **você**, sempre. Nunca "o senhor", nunca "Vossa Senhoria" | "Você avalia o valor oferecido e decide se quer seguir" (e-mail Antecipação, out) |
| **Abertura de e-mail/WhatsApp em massa** | **"Olá, [NOME]!"** | Todas as 6 peças do doc de copys da Antecipação (out) |
| **Abertura no atendimento 1:1** | **"Dr(a). [Nome],"** na primeira linha e **você** no resto. Fecha com pergunta e repete o nome | "Dr(a). XXXXXXX, entendi! … Faz sentido avançarmos desta forma, XXXXXXX?" (macro Agency, nov) |
| **"Doutor" no Slack** | Entre colegas é brincadeira ("bom dia doutor", "testa lá doutor"). **Não** prova que a Jusfy é formal com o cliente | #squad-jusfy-pay, #squad-sre-devops (set–nov) |
| **Nem todo usuário é advogado** | O onboarding pergunta "Você é advogado?". 86% dizem que sim, então só use "Dr(a)." quando souber que a pessoa é advogada | "16,4 mil usuários já responderam… 86,1% se declaram advogados" (#atualizações-jusfy, out) |
| **Assinatura** | **"Time Jusfy"** ou **"Um abraço, Time Jusfy"**. Sem nome de pessoa em disparo em massa | Doc de copys Antecipação (out) |
| **Formalidade** | Média: cordial e direta, frase curta, sem "prezado" nem "atenciosamente". Termos jurídicos usados com precisão (cessão definitiva, deságio, RPV, precatório, honorários sucumbenciais) | Doc de copys Antecipação (out) |
| **Emoji** | **WhatsApp**: no máximo 💚 (verde da marca) e 👉 antes do link. **E-mail, banner, tela, erro**: nenhum. Os 🚀✨ dos anúncios internos não vão para o cliente | "pela Jusfy Pay. 💚" · "👉 Quero antecipar meu crédito: [LINK]" (WhatsApp Antecipação, out) |
| **CTA** | Primeira pessoa, verbo + objeto: "Quero antecipar meu crédito", "Analisar meu crédito", "Enviar outro processo", "Quero voltar à Jusfy" | Doc de copys (out) |
| **Caminho na plataforma** | Menu com ">" : "Jusfy Pay > Antecipação", "Jusfy Pay > Cobrança automática" | E-mail Antecipação; anúncio da régua (nov) |
| **Tom que escala** | Na cobrança o tom muda conforme o dia: "2 dias após: em atraso, **tom cordial** · 7 dias após: cobrança, **tom firme** · 15 dias: última mensagem" | Régua Jusfy Pay (#atualizações-jusfy, nov) |
| **Remetente** | Nome de exibição definido pela Plataforma/SRE, porque afeta a entrega (Terra recusou "Contato Jusfy"; outro fluxo precisou de "Jusfy Contato"). Não mude por conta própria | #squad-sre-devops (set), #squad-b2b (nov) |

---

## 2. Glossário: termo interno × o que o cliente vê

| Termo interno | O que o cliente vê / ouve | Como aparece (trecho curto, canal, mês) | Nunca mostrar / cuidado |
|---|---|---|---|
| **paywall** | a tela de **planos** / "assine" | "evento de dashboard/checkout pré-paywall, onde a pessoa vê os planos e preços" (#temp-acessos-credits, out) | "paywall", "cair no paywall" |
| **crédito** (unidade de uso) | "créditos", "consultas", "cálculos por mês" | "No Ultimate, o limite passa a ser de 20 cálculos por mês" (#squad-pagamentos, nov) | **Ambíguo**: na Antecipação, "crédito" é **crédito judicial** ("Quero antecipar meu crédito"). Numa copy que fala dos dois, diga "crédito judicial" |
| **SUBSCRIPTION / BONUS / FREE / cortesia / release** | "seu plano", "seu acesso" | "um novo tipo de créditos, free que não passa do paywall" (#squad-jornada, out) | Tipos de crédito, "bônus de gamificação", "release" |
| **flag / feature flag** | nada, ou o selo **beta** | "usamos a tag beta e infos deixando claro que ela vai melhorar" (#squad-gdc-sala-2, nov) | "flag", "rollout", "% da base" |
| **chamado / ticket / task / card** | **atendimento**, conversa na **Central de Atendimento** (WhatsApp) | "o atendimento fica com quem recebeu o contato" (#jusfy-agency-…, nov) | Número de chamado (STGDC-…), "subir task" |
| **macro / snippet** | (o próprio texto) | "Snippet criado: `Jusfy Agency (Ads) \| Usar página/site já do escritório`" (#jusfy-agency-…, nov) | Interno. Nome do snippet = `Produto \| Situação` |
| **régua / dunning / retentativa** | **lembrete de pagamento**; "a cobrança não passou" | "o cliente do advogado recebe os lembretes de pagamento por e-mail e SMS" (#atualizações-jusfy, nov) | "régua", "dunning", "D+3" |
| **cobrança recusada** | "a cobrança não passou", "regularize antes do bloqueio" | "Informar que a cobrança não passou e pedir regularização antes do bloqueio" (#squad-pagamentos, out) | "recusa por saldo insuficiente", código do adquirente |
| **churnado / inativo / ex-assinante** | "desde a última vez que você esteve com a Jusfy", "voltar à Jusfy" | "Tem novidade por aqui desde a última vez que você esteve com a Jusfy" (doc de copys, out) | "churn", "churnou", "inativo" |
| **lead / oportunidade** (JusMatch) | **oportunidade**, **lead**, "fechou contrato" | "Você fechou contrato com este lead?" (#squad-jornada, nov) | "fechado" sozinho ("me causa estranheza"), "lost deal" |
| **pagador / cliente do advogado** | **seu cliente** | "antecipação do crédito para você ou para o seu cliente" (WhatsApp Antecipação, out) | "pagador", "cliente final", "cliente-b2c" |
| **2FA / 2F** | **código de acesso** | "inclusive o código de acesso. Se o seu código demorar…" (banner, #reports-plataforma-engenharia, nov) | "2FA", "OTP" |
| **migração de planos legados / [MIGRADO]** | "reajuste", "seu novo plano" | "o e-mail de reajuste" (#squad-pagamentos, nov) | "legado", "[MIGRADO]", "coorte" |
| **coorte / base de teste 10% / grupo de controle** | nada | "a base de teste (aleatória aqui), com 10%" (#squad-pagamentos, nov) | Qualquer menção a teste A/B |
| **CTA** | o botão | "O CTA destas comunicações é …/antecipacao/como-funciona" (#squad-jusfy-pay, out) | — |
| **LP** | "página dedicada à sua campanha" | "criarmos uma página dedicada à sua campanha, sem alterarmos… seu site atual" (macro Agency, nov) | "LP", "LP do Gerador" |
| **elegibilidade / fora do escopo** | "elegível", "ainda não conseguimos fazer uma proposta" | "Analisamos o caso, mas neste momento ainda não conseguimos fazer uma proposta" (doc de copys, out) | "reprovado", "negado" |
| **especialista** | "falar com um especialista" (botão do modal de cancelamento e do e-mail) | "só o CTA de falar com especialista" (#squad-pagamentos, nov) | — |
| **instabilidade de terceiro** | nome do fornecedor + o que muda para o cliente | "Uma instabilidade da Microsoft está atrasando os e-mails" (banner, nov) | "incidente", "SES", "fila" |
| **titular / subusuário / organização / tenant** | **escritório**, "usuário principal" | "o user principal/escritório controle o que o subuser pode acessar" (#squad-jusfy-pay, nov) | "tenant", "subuser", "client_id" |
| **JusBill, JusSub, jusfy-credits, Ensure, JCC** | nada | "Que é JCC?" (pergunta no próprio time, #squad-pagamentos, nov) | Nome de sistema interno nunca aparece |
| **nomes de ferramenta** | só o nome **atual** do produto | "nao tem mais juspdf ha mto tempo" (#atualizações-jusfy, ago) | Nome antigo na IA/macro: "TIRO NO PÉ se comunicar com o cliente com esse tipo de copy" (liderança, ago) |

---

## 3. Troque sempre (copy para cliente)

| Não escreva | Escreva | Evidência |
|---|---|---|
| "Seu acesso foi interrompido" (quando ainda não foi) | "A cobrança não passou. Seu acesso continua até [dia]; regularize antes disso." | "o e-mail atual do D2 diz 'seu acesso foi interrompido'… dos 4.846 clientes… apenas 3 estavam sem acesso" (#squad-pagamentos, out) |
| Texto que promete o que o cliente não consegue fazer | Só a ação que existe na tela | "Não tem como o cliente mudar o e-mail. A frase final dá a entender que sim" (atendimento, nov) |
| "Fechado" / "Negócio ganho" | "Você fechou contrato com este lead?" | (#squad-jornada, nov) |
| "Uma nova solução pensada para a realidade da advocacia" | O que dá para fazer: "Agora dá para antecipar RPV, precatório e honorários pela Jusfy Pay." | Doc de copys, v1 × v2 (out) |
| "As respostas a este e-mail não são recebidas" sem alternativa | "Dúvidas? Responda este e-mail" ou o WhatsApp da Central de Atendimento | "avisa que as respostas não são recebidas, sem oferecer um caminho claro para dúvidas" (#squad-pagamentos, nov) |
| Mensagem de erro técnica ("serviço de créditos indisponível", "erro interno") | O que aconteceu + o que não foi cobrado + o que fazer: "Não conseguimos fazer a consulta agora e nada foi descontado. Tente de novo em alguns minutos." (sugestão) | "o cliente vê 'serviço de créditos indisponível'" (#squad-plataforma-engenharia, nov) |
| "O título excede o limite permitido" | "O título do prazo é maior que o limite atual de 45 caracteres. Você pode mantê-lo assim ou encurtar para permitir a edição." | (#squad-gdc-sala-1, nov) |
| "Prezado(a)", "Atenciosamente" | "Olá, [NOME]!" … "Um abraço, Time Jusfy" | Nenhuma copy real usa "prezado"; todas abrem com "Olá" (doc de copys, out) |
| "Clique aqui" | CTA em 1ª pessoa: "Quero antecipar meu crédito" | Doc de copys (out) |
| "empréstimo", "financiamento" (Antecipação) | "cessão definitiva, com deságio. Não é empréstimo e não gera uma dívida para você." | Doc de copys (out) |
| "Feature nova disponível" | "Novo na Jusfy Pay" (selo do banner) + o benefício em verbo | Banner Antecipação (out) |

---

## 4. Padrões bons (anonimizados)

### P1. Banner de instabilidade (in-app, tela de login)
```
Atraso nos e-mails para Hotmail e Outlook
Uma instabilidade da Microsoft está atrasando os e-mails para esses endereços,
inclusive o código de acesso. Se o seu código demorar, aguarde alguns minutos
antes de pedir outro.
```
Título = sintoma. Uma frase de causa. Uma frase do que fazer. O PM pediu para mostrar **só para quem tem hotmail,
outlook, live ou msn**, e o atendimento cortou uma frase que sugeria uma ação impossível. (#reports-plataforma-engenharia, nov)

### P2. E-mail de novidade (base ativa)
```
ASSUNTO: A Jusfy agora antecipa créditos judiciais
Olá, [NOME]!
Você tem um crédito reconhecido, mas ainda precisa esperar pelo pagamento? [dor, em pergunta]
[o que é, em 2 frases, com o termo jurídico certo]
[o que entra: RPVs, precatórios, honorários…]
1. Envie seu processo  2. Avalie a proposta  3. Contrato e assinatura  4. Pagamento
Para começar, acesse Jusfy Pay > Antecipação.
[CTA] Quero antecipar meu crédito
Time Jusfy
```
(doc de copys, v1, out)

### P3. E-mail de "não" (pedido recusado)
```
ASSUNTO: Sobre a análise do seu crédito judicial
Olá, [NOME]! Obrigado por enviar seu processo para análise.
Analisamos o caso, mas neste momento ainda não conseguimos fazer uma proposta.   ← o "não" na 2ª frase
Isso acontece porque … trabalhamos com um escopo específico.                     ← por quê
Esse retorno não significa que haja qualquer problema com o seu processo…        ← o que NÃO significa
Se você tiver outro processo com RPV ou precatório federal, pode enviá-lo.        ← alternativa concreta
[CTA] Enviar outro processo · Dúvidas? Responda a este e-mail.
```
(doc de copys, out)

### P4. Macro/snippet de atendimento (WhatsApp)
```
Dr(a). [Nome], entendi! Faz todo sentido querer aproveitar o site do seu escritório.   ← valida o pedido
No Jusfy Agency (Ads), a recomendação é uma página dedicada à campanha,
sem mexer no seu site atual.                                                          ← recomendação
Assim a página conversa com o que a pessoa pesquisou no Google e tem um caminho
direto para falar com você.                                                           ← porquê, em benefício do cliente
Faz sentido avançarmos desta forma, [Nome]?                                           ← pergunta + nome
```
Fica salvo como snippet `Produto | Situação`. Um colega revisa antes "pra não ficar redundante". (#jusfy-agency-…, nov; texto encurtado)

### P5. Régua (cada mensagem diz a verdade daquele dia)
```
D2  (ainda tem acesso)  A cobrança não passou. Regularize antes do bloqueio.
D3                      Seu acesso termina no dia 5. Este é o último aviso antes do bloqueio.
D7/D15 (já sem acesso)  Seu acesso foi interrompido. [como regularizar]
```
Proposta do PM de Pagamentos (#squad-pagamentos, out). Na régua do Jusfy Pay a ideia é a mesma: o tom vai de cordial a firme,
no máximo 1 mensagem por dia por canal, só em dia útil das 8h às 18h, e a última avisa o advogado (#atualizações-jusfy, nov).

### P6. Microcopy de onboarding e de tela
"Você é advogado?" · "Por onde você quer começar?" · "Ainda não tenho site" · "Você fechou contrato com este lead?"
Pergunta curta, você, resposta de um clique, e uma opção para quem ainda não tem a coisa.
(#atualizações-jusfy, out; #squad-jornada, nov)

---

## 5. Sinais de slop na copy para cliente e a versão humana

| Sinal | Exemplo real | Versão humana |
|---|---|---|
| **Frase-slogan de efeito** | "Afinal, o tempo do Judiciário não precisa ser o tempo do seu escritório. Nem do seu cliente." (doc de copys v2, out) | Corte. Diga o fato: "Dá para receber antes do pagamento judicial." |
| **Autoelogio institucional** | "É mais uma frente da Jusfy construída a partir de uma realidade que conhecemos de perto: a do advogado, do processo ao financeiro." (v2) | Corte. O cliente quer saber o que ganha e o que faz |
| **"Solução pensada para…"** | "uma nova solução pensada para a realidade financeira do advogado" (v2) | "Agora você pode antecipar RPV, precatório e honorários pela Jusfy Pay." |
| **Entusiasmo inflado no 1:1** | "Mas quero muito te trazer uma super dica aqui!" · "uma página assertiva" (macro, nov) | "Tenho uma recomendação:" · "uma página sobre o que a pessoa pesquisou" |
| **Redundância** | "Através de uma nova página, dedicada para essa nova campanha" (macro, nov) | "Com uma página só da campanha" |
| **Benefício genérico** | "nós vamos otimizar a oferta de leads para você e aumentar suas chances de conquistar clientes" (rascunho de modal, nov) | "Sua resposta ajuda a gente a mandar leads mais parecidos com os que você fecha." |
| **Texto que contradiz a tela** | "seu acesso foi interrompido" com o acesso funcionando: "Isso reduz a credibilidade das próximas mensagens" (out) | Escreva a mensagem para o estado real do cliente naquele dia (P5) |
| **IA com base desatualizada** | Onboarding via WhatsApp citando ferramenta que não existe mais (ago) | Revise nomes de produto antes de ligar o disparo. Em dúvida, segure o envio |
| **Banner empilhado** | "corremos o risco de um usuário fechar esse e aparecer o outro… para não spamar o usuário" (PM, nov) | Um banner por vez. Desligue o antigo quando ligar o novo |
| **Erro de revisão** | ".." no fim de frase e "[CTA] ]" no doc v2 (out) | Leia o texto final renderizado, não o rascunho |
| **Emoji de anúncio interno** | 🚀 ✨ 🎉 em texto para cliente | WhatsApp: 💚 ou 👉, uma vez. E-mail e tela: nenhum |

**Antes de enviar:** use o checklist do `SKILL.md` (§Checklist) e rode `checar.py --externo`. Duas coisas que só
valem para cliente: não culpe tribunal, Microsoft ou banco sem a causa confirmada; e, se o assunto toca prazo
processual, diga o que acontece com o prazo (ele conta da publicação, não do dia em que aparece na Jusfy).
O formato de e-mail para cliente está em `exemplos.md` §11.
