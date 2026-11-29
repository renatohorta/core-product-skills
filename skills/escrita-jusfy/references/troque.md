# Troque sempre

Palavras de IA, traduções forçadas e tom de comunicado, com a forma que o time usa no Slack. Uma linha por palavra, já sem repetição entre áreas.
Fonte: Slack (ago–nov/2026) e dicionário de linguagem ubíqua v0.5. Para termos com dois sentidos, ver `armadilhas.md`.

<!-- checar: off -->

## Geral (palavras de IA e tom de comunicado)

| Não escreva | Escreva | Área |
|---|---|---|
| robusto, robusta | o que mudou e o efeito ("caem menos") | Geral |
| garantir | a regra ou a ação ("a partir de hoje, toda demanda passa pelo PM") | Geral |
| otimizar, otimização | o número ("o job usa metade da memória") | Geral |
| escalável, governável, sustentável (em lista) | um ganho concreto, ou corte | Geral |
| alavancar | o verbo do efeito ("fazer mais gente voltar") | Geral |
| inteligente, assertivo | o que faz ("a IA responde acesso e plano; o resto vai pra fila humana") | Geral |
| eficiente, ágil, célere | o prazo ("respondemos no mesmo dia") | Geral |
| relevante, significativo, expressivo | o número ("+4,2 p.p.", "12 pedidos na semana") | Geral |
| solução, soluções | o nome do produto (JusScore, Radar de Regularidade) | Geral |
| ecossistema (de soluções) | "as ferramentas da Jusfy", ou nomeie cada uma | Geral |
| insights | o que vimos, com número | Geral |
| fundação, alicerce | **base** ("cria a base para…") | Geral |
| drasticamente, transformar no verdadeiro X | o que o advogado vê ("o prazo urgente aparece quando ele abre o caso") | Geral |
| vale ressaltar, é importante destacar | corte; o importante vem primeiro | Geral |
| sendo assim, dessa forma, nesse sentido, diante disso | comece pelo fato ou pelo pedido | Geral |
| em suma, em resumo (no fim) | o resumo vai no começo | Geral |
| como parte de…, passando para comunicar | vá direto ao que mudou ("Ontem trocamos…") | Geral |
| solicita-se | "Conseguem ajustar?" | Geral |
| qualquer dúvida, estou à disposição; não hesitem | (nada) · ou o caminho, se não for a thread: "dúvida de contrato: @<pessoa do Jurídico>" | Geral |
| talvez seja interessante considerar | "Proposta: …" | Geral |
| endereçar | **tratar**, **passar pro time X** | Geral |
| performar | o número ("converteu 1,2%") | Geral |
| impactar positivamente | o efeito ("reduzir churn") | Geral |
| mitigar | o que evita ("para o cliente não ficar sem crédito") | Geral |
| a nível de | "na infra", "no B2B" | Geral |
| ownership, owner, time dono | **responsável**, **squad dona**, **ponto focal** | Geral |
| deliverable, entregável | **entrega** ("Entrega 1 / Entrega 2") | Geral |
| stakeholders, partes interessadas | quem decide, ou marque com **cc** | Geral |
| decisor | "**bater o martelo**", "**decidimos** …", o nome da função | Geral |
| "não é só X, é Y" | fique com o fato | Geral |

## Engenharia

| Não escreva | Escreva | Área |
|---|---|---|
| ondas de clientes, onda 1/2 | **Fase 1 / Fase 2** com público e data, **rollout progressivo**, **% da base**, **rollout por clientId** | Engenharia |
| lançamento, go-live, cutover | **virada**, **ir pro ar**, **ponto de corte** | Engenharia |
| ativar, habilitar a funcionalidade | **ligar a flag**, **liberar** | Engenharia |
| chave (no sentido de flag) | **flag**, **feature flag**, **FF** | Engenharia |
| implantar, implantação, publicar em produção | **subir pra prod**, **deployar**, **no ar** | Engenharia |
| HML, ambiente de homologação | **stg** / **staging**, **dev**, **prod** | Engenharia |
| modo sombra, calcular escondido | **rodar em paralelo**, **rodar como beta**, **dual write**, **subir com a flag desligada** | Engenharia |
| portão, gate de qualidade | **bloqueia / não bloqueia**, **mínimo da virada**, "valida em stg antes de subir" | Engenharia |
| caminho crítico | **blocker**, "bloqueia FT-X", **prioridade 0** | Engenharia |
| desbloquear | **destravar** | Engenharia |
| reversível, plano de reversão | **rollback**, "desliga a flag sem deploy" | Engenharia |
| correção emergencial | **hotfix**, **fix**, "subir o fix" | Engenharia |
| laço, ciclo de feedback | **fechar o ciclo**, **feedback**, "ir ajustando" | Engenharia |
| fachada (facade) | **gateway** (de tradução, legado) | Engenharia |
| foto (snapshot) | **snapshot**, **dump**, **cópia** | Engenharia |
| chamadores | **consumidores**, "quem chama via API" | Engenharia |
| orquestrar, orquestração | **alinhar**, **puxar**; para sistema, diga o que chama o quê | Engenharia |
| capacidade (do time) | não fale de capacidade no plano; na conversa, "atolado", "fila grande" | Engenharia |
| pronto quando, definição de pronto | **critério de aceite**, "pronto pra subir", "suficiente pra v1" | Engenharia |
| saúde do projeto, status RAG | **farol** (🟢🟡🔴), "no prazo / em risco / atrasado" | Engenharia |
| plantão | **alerta no Slack** e quem olha | Engenharia |
| aprendizado contínuo | **recalibrar**, **retreinar**, "melhorar o modelo com amostra" | Engenharia |
| fato errado | **dado divergente**, **divergiu**, **processo fantasma** | Engenharia |
| loja offline, feature store | **base de pesquisa**, **amostra**, **BigQuery** | Engenharia |
| token de serviço | **M2M**, **client do Hydra** (client_credentials) | Engenharia |
| federação de identidade | **SSO**, **acesso único** | Engenharia |
| contrato de eventos, envelope | **contrato de API**, **webhook**, **payload** | Engenharia |

## Produto e dados

| Não escreva | Escreva | Área |
|---|---|---|
| funcionalidade | **feature**, **aba**, **ferramenta** ou o nome da tela | Produto |
| usuário final | **advogado** (comunicação), **usuário** (métrica), **conta** (base) | Produto |
| coorte | **safra** (ou cohort) | Produto, Dados |
| taxa de retenção, evasão | **churn**, "segue pagando" | Produto |
| receita recorrente mensal | **MRR** | Produto |
| indicador-chave de resultado | **KR** | Produto |
| objetivos estratégicos da empresa, north star | **OKRs Company level** | Produto |
| período de teste, avaliação gratuita | **trial**, **teste grátis**, **7 dias grátis**, **Degustação** (diga qual) | Produto |
| jornada de descoberta | **discovery** | Produto |
| documento de requisitos, spec | **PRD** | Produto |
| entrega para desenvolvimento | **handoff** (design), **repasse** (frente inteira) | Produto |
| semáforo | **farol** | Produto |
| painel analítico | **dash no Metabase** | Dados |
| linha de base | **baseline** | Dados |
| assistente de IA genérico, agente de IA | o produto: **Copilot**, **JusGPT**, **JusHelp**, **IA WhatsApp** | Produto, IA |
| skills, plugins (do Copilot) | **capacidades** | IA |
| medição, metering | **consumo**, **bilhetagem** | B2B |
| franquia por faixa | **plano P1–P7**, "assinatura mensal de N créditos" | B2B |
| pacote adicional, top-up | **créditos avulsos**, **pacote de 100** | B2B, Produto |
| entitlement | "**produtos que a org tem direito**", "liberado produto a produto" | B2B |
| wallet, pool, saldo do dono | **carteira** (de créditos) | Plataforma |
| cliente B2B, org | **organização** (engenharia: tenant) | Plataforma |
| owner, conta principal, dono da conta | **titular** | Plataforma |

## Comercial e marketing

| Não escreva | Escreva | Área |
|---|---|---|
| prospect, potencial cliente | **lead** | Comercial |
| oportunidade de negócio (no HubSpot) | **deal**, **negócio** | Comercial |
| distribuição round-robin | **roleta**, **roletar** | Comercial |
| encaminhar ao time responsável, handoff | **passar o lead**, **passar a bola**, **caso de CS** | Comercial |
| upsell, expansão de receita na base | **upgrade**, time de **Expansão** | Comercial |
| página de destino | **LP** | Marketing |
| chamada para ação | **CTA** | Marketing |
| texto publicitário, redação | **copy** | Marketing |
| comunicação em massa, envio massivo | **disparo**, **disparar** | Marketing |
| fluxo de nutrição, automação de marketing | **régua de e-mail**, **régua de onboarding** | Marketing |
| reengajamento, win-back | **reativação**, **resgate** | Marketing |
| público inativo / não convertido | **base fria** (assinantes: **base ativa**) | Marketing |
| orçamento de mídia | **verba**, **investimento** | Marketing |
| público semelhante | **lookalike** | Marketing |
| peças criativas | **criativo**, **arte** | Marketing |
| lançar, ativar a campanha | **colocar no ar**, **rodar** | Marketing |
| suspender a veiculação | **pausar o ads** | Marketing |
| acompanhamento | **FUP** | Comercial |
| entidade de classe, órgão parceiro | **OAB**, **seccional**, **CAA**, ou a UF | Comercial |
| programa de embaixadores | **programa de afiliados**, **influ** | Marketing |
| solicitação recebida | **acionamento**, "caiu aqui", "chegou pra mim" | Comercial |
| plano básico / pro / premium | **Core**, **Ultimate**, **Black** | Comercial |

## Suporte e CS

| Não escreva | Escreva | Área |
|---|---|---|
| escalar para N2 / para engenharia | **acionar** o squad, **subir a task**, levar no `#reports-<squad>` | Suporte |
| abrir um ticket de suporte (para tech) | **abrir chamado**, **subir a task** | Suporte |
| volume de contatos, demandas recebidas | **acionamentos**, **casos** | Suporte |
| workaround, contorno | **paliativa**, "de forma paliativa" | Suporte |
| resolver o ticket, concluir o atendimento | **finalizar o cliente**, **dar retorno**, status **Resolvido por tech** | Suporte |
| ticket encerrado sem ação | **Arquivado ou não procedente** | Suporte |
| severidade crítica, P1 | **Bloqueia o trabalho**, "com prioridade" | Suporte |
| base de conhecimento (para cliente) | **help.jusfy.com.br**, **tópico**, **manual** | Suporte |
| template de resposta | **macro**, **snippet** | Suporte |
| acessar a conta do cliente, personificar | **impersonate** | Suporte |
| conceder acesso, habilitar | **liberar**, **ativar o plano**, **cortesia** (diga qual) | Suporte |
| revogar acesso | **bloquear o acesso** | Suporte |
| prevenção de churn | **retenção**, **salvos / perdidos** | Suporte |
| atendimento omnichannel, deflection | **Central de Atendimento**, **IA × humanos** | Suporte |
| incidente em andamento? | "estamos com instabilidade?" | Suporte |
| aguardando resposta do cliente | **aguardando retorno**, **Confirmar solução** | Suporte |

## Financeiro e pagamentos

| Não escreva | Escreva | Área |
|---|---|---|
| reverter a cobrança, devolução | **estorno**, **reembolso** (diga qual) | Financeiro |
| contestação, disputa (cartão) | **chargeback** | Jusfy Pay |
| resgate, retirada de fundos | **saque** | Jusfy Pay |
| verificação de identidade, onboarding financeiro | **KYC** | Jusfy Pay |
| compensação, disponibilização dos fundos | **liquidação**, **D+30** | Jusfy Pay |
| recebível adiantado | **antecipação de recebíveis**, **taxa de antecipação** | Jusfy Pay |
| carteira (para o dinheiro do advogado) | **saldo Jusfy Pay**, **saldo disponível**, **em liquidação** | Jusfy Pay |
| cobrança automática | **régua de cobrança** | Jusfy Pay, Pagamentos |
| invoice | **fatura** ou **nota fiscal** | Pagamentos |
| faturamento (NF do colaborador) | **mandar a NF**, "notas solicitadas" | Financeiro |
| reconciliação | **conciliação** | Financeiro |
| cliente pagante em atraso, devedor | **inadimplente** | Pagamentos |
| adquirente, PSP | **gateway** (Pagar.me, Asaas, Celcoin) | Pagamentos |
| GMV, volume transacionado | **TPV** | Financeiro |
| cliente (no cadastro de cobrança), customer | **pagador** | Pagamentos |

## Jurídico e pessoas

| Não escreva | Escreva | Área |
|---|---|---|
| distrato, encerramento contratual | **rescisão do contrato** | Jurídico |
| solicitação ao departamento jurídico | **mandar pro Jurídico**, "abrir pelo formulário" | Jurídico |
| encarregado de proteção de dados | **DPO** | Jurídico |
| eliminação de dados pessoais | **exclusão de conta** | Jurídico |
| T&C, EULA | **Termos de Uso**, **Termo de Aceite**, **Política de Privacidade** | Jurídico |
| probabilidade de êxito (interno) | **chance**; para o cliente, **Probabilidade de vitória** | Jurídico, GDC |
| régua (para regras de risco) | **regras**, **catálogo de regras** | GDC |
| recursos humanos, RH | **Pessoas**, **People** | Pessoas |
| reunião geral, town hall | **All Hands** | Pessoas |
| pesquisa de clima | **eNPS** | Pessoas |
| ciclo de avaliação | **Checkpoint**, **AVD**, **PDI** | Pessoas |
| ressarcimento de despesas | **reembolso**, "lançar no VExpenses" | Pessoas, Financeiro |
| férias coletivas | **recesso** | Pessoas |
| cultura organizacional | **Jeito Jusfy** | Pessoas |
| onboarding (de colaborador) | **boas-vindas** | Pessoas |

<!-- checar: on -->
