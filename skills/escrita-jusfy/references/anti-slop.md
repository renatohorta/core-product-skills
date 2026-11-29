# Anti-slop: sinais de texto de IA em PT-BR

**Por que isso importa na Jusfy.** Em nov/2026, um pedido longo e bem formatado num canal de squad recebeu a
figurinha `:claude-code:` como resposta, e o TL pediu: *"escrevam demandas aqui sem IA, por favor. IA engole muita
regra de negócio importante, fora que mistura muita informação. Fica difícil entender responsáveis, decisões tomadas
e pedidos."* O problema não é usar IA. É o texto que esconde **quem faz**, **o que foi decidido** e **o que se
pede**. O time nota texto inchado na hora e para de ler. Use a tabela para achar o sinal e trocar pela versão humana.

Fonte: canais públicos do Slack, ago–nov/2026, todas as áreas. Exemplos anonimizados ou montados a partir do padrão.
Detalhe por área: `metodo/referencias/vocabulario/`.

## 1. Palavras-muleta

Adjetivo ou substantivo que soa importante e não diz nada. Troque por número, nome ou efeito.

| Sinal | Exemplo | Versão humana |
|---|---|---|
| robusto | "migração dos bots para uma tecnologia mais robusta" | "migramos os bots para Playwright; caem menos" |
| garantir | "para garantir previsibilidade, padronizamos o fluxo" | "A partir de hoje, toda demanda B2B passa pelo PM." |
| otimizar / otimização | "otimização de infra para processamento mais escalável" | "o job usa metade da memória" |
| escalável, governável, sustentável | "arquitetura mais organizada, governável e escalável" | "cada app tem seu dataset" |
| alavancar | "alavancar o engajamento da base" | "fazer mais advogado voltar na semana" |
| jornada (fora do nome da squad) | "o chamado segue pela jornada correta" | "o chamado cai no time certo" |
| inteligente / assertivo | "responde de forma inteligente e assertiva" | "a IA responde acesso e plano; o resto vai pra fila humana" |
| eficiente / ágil / célere | "retorno mais célere no chamado" | "respondemos o chamado no mesmo dia" |
| relevante / significativo | "notamos um ruído relevante nas demandas" | "chegaram 12 pedidos direto nos devs essa semana" |
| soluções | "ajudar escritórios com nossas soluções" | o nome do produto: "JusScore", "Radar de Regularidade" |
| insights | "o estudo gerou insights" | "30% das consultas repetem o mesmo CNJ" |
| ecossistema | "mais um passo na expansão do ecossistema Jusfy" | "o advogado anuncia no Google e paga pelo Jusfy Pay" |
| fundação, alicerce | "é a fundação das próximas entregas" | "é a base das próximas entregas" |
| superlativo vazio | "reduzindo drasticamente a chance de perder um prazo" | "o prazo urgente aparece quando ele abre o caso" |

## 2. Frases vazias

Conectivo ou abertura que adia o assunto. Quase sempre dá para cortar e começar pela frase seguinte.

| Sinal | Exemplo | Versão humana |
|---|---|---|
| vale ressaltar / é importante destacar | "Vale ressaltar que o serviço de FF tem o mesmo erro" | "O serviço de FF tem o mesmo erro:" |
| sendo assim / dessa forma | "Sendo assim, gostaria do apoio de vocês nesta validação" | "Conferem se os campos chegaram no HubSpot? Lista: …" |
| nesse sentido / diante disso | "Diante disso, entendemos que…" | comece pelo que entendeu |
| em suma / em resumo (no fim) | "Em suma, a entrega reforça nossa visão…" | o resumo vai na primeira linha |
| "Como parte de…" na abertura | "Como parte da evolução da arquitetura de dados, vamos realizar…" | "Ontem trocamos as tabelas do Metabase para o projeto novo." |
| "Passando para comunicar" | "Passando para comunicar que realizamos uma mudança" | diga o que mudou |
| em virtude de / no que tange a | "Em virtude dos últimos chamados…" | "Nos últimos chamados de monitoramento faltou o CNJ." |
| "Gostaria de compartilhar um alinhamento importante" | abertura de post sobre RevOps | "Pessoal, mudou uma coisa no RevOps:" |
| fico à disposição / não hesitem | "não hesitem em chamar, estou à disposição" | (nada) · ou o caminho, se não for a thread: "dúvida de contrato: @<pessoa do Jurídico>" |
| "Contamos com a colaboração de todos" | fecho de comunicado do Jurídico | o pedido concreto, com prazo |
| "A ideia é…" repetido | três parágrafos abrindo com "A ideia é" | "Vamos fazer X." |

## 3. Calques do inglês e tradução forçada

Dois erros opostos: verbo inglês aportuguesado à força, e jargão que o time fala em inglês traduzido para o português.

| Sinal | Exemplo | Versão humana |
|---|---|---|
| endereçar (= tratar) | "já podemos endereçar pro time de Plataforma" | "passar pro time de Plataforma" |
| performar | "a LP performou abaixo" | "a LP converteu 1,2%, metade da antiga" |
| impactar positivamente | "impactar positivamente a retenção" | "reduzir churn em X pontos" (ou "não medimos ainda") |
| mitigar | "liberação mitigando problemas com os clientes" | "para o cliente não ficar sem crédito na migração" |
| a nível de | "a nível de infra" | "na infra" |
| suportar (= aceitar) | "o fluxo não suporta sem expiração" | "o fluxo não aceita assinatura sem data de fim" |
| ownership, stakeholder, deliverable | "o ownership dessa entrega" | "quem é dono", "responsável", "entrega" |
| onda, modo sombra, portão, fachada, implantação | "onda 1 em modo sombra até passar o portão" | "Fase 1 com a flag desligada; não sobe sem validar em stg" |
| decisor, time dono, caminho crítico | "o decisor do time dono do caminho crítico" | "quem bate o martelo", "squad dona", "blocker" |
| jargão de marketing traduzido | "página de destino", "chamada para ação", "coorte" | LP, CTA, safra |
| jargão de CX importado | "omnichannel", "deflection", "jornada de atendimento" | Central de Atendimento, "IA × humano", roleta |

## 4. Estruturas

A forma denuncia antes do conteúdo. São os sinais mais fáceis de ver de longe.

| Sinal | Exemplo | Versão humana |
|---|---|---|
| tríade de abstrações | "mais organização, controle e consistência" | um ganho concreto: "mudança no HubSpot passa por RevOps" |
| "não é só X, é Y" | "Não foi só trocar um sistema: o time criou a base para…" | "Agora preço e oferta mudam sem depender do gateway." |
| "Não foi X: foi Y" de efeito | "Não foi volume: foi conversão." | "Mais cartões com 15% menos visitas." |
| pergunta retórica como título | "Por que isso importa?", "Mas afinal… o que muda na prática?" | a resposta vira a primeira frase |
| "transformar X no verdadeiro Y" | "a ficha vira o verdadeiro centro de comando do caso" | "a ficha mostra prazos, andamentos e publicações numa tela só" |
| revelação com dois-pontos em toda seção | "O ponto crítico é: …", "A conta fecha: …" | use uma vez, para a decisão |
| travessão para aparte | "MGM — pilar central da nossa estratégia — em destaque" | vírgula, parêntese curto ou outra frase |
| lista de substantivos sem verbo | "• Gestão de Licenças • Produto de API • White label" | "Em andamento: licenças (beta 05/12), rotas de API (stg)" |
| voz passiva de ofício | "solicita-se ao time responsável a adequação da campanha" | "Cliente quer a campanha só de Trabalhista. Conseguem ajustar?" |
| lista de perguntas abertas no lugar de proposta | "o ideal seria termos a definição: • quem… • qual… • como…" | "Proposta: liberar o saldo dela. Alguém contra até amanhã?" |
| próximos passos sem dono | "1. Consolidar prospectos 2. Fechar escopo" | "@<PM>: consolidar prospectos até sexta" |
| seções numeradas num post de Slack | "1. Escopo e método 2. Resumo executivo … 8. Conclusão" | resultado em 2 linhas + link do doc |
| conclusão que repete o começo | "Assim, conseguimos atender… sem comprometer a LGPD." | feche com o pedido ou o próximo passo |
| slogan no fim | "Mais simples para o cliente. Mais inteligente para a Jusfy." | o pedido ou o próximo passo |

## 5. Tom

Comunicado institucional no lugar de conversa entre colegas.

| Sinal | Exemplo | Versão humana |
|---|---|---|
| saudação longa antes do assunto | "Hey, time! Uma ótima semana, tudo bem por aí? Um (super) help aqui?" | "Fala time, dúvida sobre NF B2C:" |
| desculpa excessiva | "Não sei se é o canal certo, desculpem incomodar, se possível…" | "Pergunta pra Plataforma:" |
| hedge | "talvez seja interessante considerarmos um fluxo mais claro" | "Proposta: um PM faz a triagem antes do dev." |
| "entendemos que" em toda frase | "Entendo que o alinhamento técnico precisa vir de Engenharia…" | "Engenharia já validou?" |
| linguagem de comunicado | "Respostas oficiais de prazos serão centralizadas e comunicadas" | "Prazo quem passa é o PM." |
| entusiasmo de campanha | "Chegou a nova Central! :raised_hands: Bora comemorar! :rocket::tada:" | um emoji no título, se quiser |
| frase de efeito sobre "a visão" | "reforça nossa visão de uma plataforma integrada" | corte |
| motivacional ou metáfora esportiva | "O placar aqui é trazermos ainda mais resultados. 💪" | "Canal para trocar leads entre Comercial e CS." |
| celebração genérica | "É muito gratificante… Estamos apenas no início." | "Fechamos a primeira antecipação de processo! Parabéns, time." |
| agradecimento que vira lista de chamada | 10 menções no fim do post | marque só quem precisa agir |

## 6. Formato

| Sinal | Exemplo | Versão humana |
|---|---|---|
| post que não cabe numa tela | diagnóstico de 1.200 palavras colado no canal | 5 linhas + link do doc |
| emoji como título de cada bloco | ":jigsaw: Nova vitrine… :sparkles: Experiência… :green_heart: Marca" | títulos simples, no máximo um emoji |
| header em mensagem curta | "O que aconteceu / Por que importa / Próximos passos" em 6 linhas | aviso direto |
| ✅ em toda linha | "✅ Regras atualizadas ✅ Entrada simplificada ✅ PDF" | lista normal ou uma frase |
| negrito em meia frase | 10 trechos em negrito num post | negrito só no pedido ou no prazo |
| itálico em palavra inglesa | "_status report_", "_invite_", "_help_" | inglês sem itálico: "status", "convite" |
| tabela colada que vira texto corrido | "Campo Propriedade Status componente ✅ Chega correto…" | tabela no doc; no Slack, "as 5 propriedades chegam certas" |
| siglas de card em cadeia | "Fechadas a JUS2-165, a JUS2-153 e a JUS2-152" | "documentos no Strands fechados (cards no link)" |
| número de precisão falsa | "taxa de acerto de >80%" sem fonte | o número com fonte, ou "não medimos ainda" |
| formato de bot copiado por pessoa | "🔴 ALERTA — N cobranças… · ▲ ▼ · *Sent using Claude*" | ok para bot; pessoa escreve 2–3 números |

## Antes de enviar

Use o checklist do `SKILL.md` (§Checklist). Ele é o único; este catálogo só ajuda a achar o sinal.
