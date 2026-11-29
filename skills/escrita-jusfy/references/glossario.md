# Glossário Jusfy

Tabela A–Z dos termos que a Jusfy usa de fato (domínio jurídico, produtos, contas, créditos, pagamentos, vendas, suporte, produto e engenharia), sem repetição entre áreas.
Como usar: procure com Ctrl+F; se o termo tem ⚠ ou mais de um sentido, diga qual você quer dizer (ver `armadilhas.md`). ⚑ = sentido não confirmado.
Fonte: leitura do Slack (canais públicos, ago–nov/2026) e o dicionário de linguagem ubíqua v0.5 (nov/2026).

| Termo | O que é na Jusfy | Área(s) | Cuidado |
|---|---|---|---|
| **#reports-<squad>** | Canal onde o Suporte leva casos para cada squad. | Suporte | ≠ report de métrica. |
| **2FA / 2F** | Código de login enviado por e-mail (SMS em rollout); maior fonte de chamado em set–nov/2026. | Plataforma, Suporte | Quem não recebe o código: checar lista de supressão ou trocar o e-mail. |
| **Abandono de carrinho / resgate de carrinho** | Quem começou o checkout e não pagou; alvo de régua no HubSpot. | Marketing, Checkout |  |
| **Acionamento / acionar** | Contato que chega do cliente ou parceiro; também chamar outro time. | Suporte, Comercial | Não use "escalar" nesse sentido; "escalar" é de infra. |
| **Acordo** | Desfecho em que as partes fecham acordo; um dos 5 desfechos do modelo de risco. | Domínio jurídico, GDC | Acordo homologado pelo juiz ≠ homologação (teste) da engenharia. |
| **Add-on / addon** | Produto vendido à parte do plano (IA WhatsApp, Contabilidade, Criador de Conteúdo…). | Produto, Pagamentos, Comercial | Não diga "módulo" ou "extensão". |
| **Addon Manager** | Serviço temporário que cobra e liga/desliga os add-ons de Inovação. | Inovação, Pagamentos |  |
| **Adimplente / inadimplente** | Conta com cobrança do ciclo em dia / com cobrança falha e assinatura não cancelada. | Pagamentos, Financeiro | Inadimplente entra em tolerância e depois fica sem acesso. |
| **Aditivo** | Ajuste formal a um contrato (ex.: contrato de cessão). | Antecipação, Jurídico interno |  |
| **Adoção** | % de contas ativas que usam uma feature nova em 30 dias. | Produto | Mais preciso que "engajamento". |
| **Afiliado / programa de afiliados** | Advogados e influenciadores que indicam a Jusfy e ganham comissão por venda. | Marketing | ⚠ Não é "parceiro" (B2B2B, OAB). |
| **AGC** | Aquisição e Gestão de Clientes: domínio do cliente do advogado (CRM, leads, propostas). | Jornada |  |
| **Agente** | Pouco usado como produto; agente de código (Claude) ou atendente humano no Suporte. | IA, Suporte | Para produto, diga o nome: JusHelp, IA WhatsApp, Copilot. |
| **Alerta** | Aviso automático (Grafana, Slack) quando algo quebra. | Engenharia, Dados | "Plantão" ninguém fala; diga quem olha o alerta. |
| **Alinhar / alinhamento** | Combinar algo entre pessoas ou times. | Todas | Prefira a "orquestrar". |
| **All Hands** | Reunião mensal da empresa toda. | Pessoas | Não diga "reunião geral" ou "town hall". |
| **Amostra** | Processos com desfecho conhecido que treinam e melhoram o modelo de risco. | GDC, Dados |  |
| **Análise (de crédito)** | Avaliação do processo enviado para Antecipação de Processos; gera proposta ou devolutiva. | Antecipação, Suporte |  |
| **Análise de risco / risco processual** | Estimativa, por processo, da chance de cada desfecho. | GDC | Não use "régua" para risco. |
| **Andamento / movimentação** | Cada evento que o tribunal registra no processo; base da sugestão de prazos. | Domínio jurídico, GDC, JusTracker |  |
| **Antecipação de Processos** | A Jusfy compra o crédito judicial (processo, RPV, precatório, honorários) e paga à vista. | Antecipação, Financeiro | ⚠ ≠ antecipação de recebíveis do Jusfy Pay. |
| **Antecipação de recebíveis** | Advogado recebe antes da liquidação o valor de uma cobrança do Jusfy Pay, com taxa. | Jusfy Pay | ⚠ ≠ Antecipação de Processos. Diga qual. |
| **App da Jusfy / Jusfy App** | App mobile (Flutter); primeiro módulo é Prazos. | Produto, App | ⚠ "app" também é app.jusfy.com.br (plataforma web). |
| **Assinante** | Conta com assinatura ativa ou atrasada. | Pagamentos | ≠ pagante; ≠ conta com acesso. |
| **Assinatura** | Contrato recorrente de uma conta com um plano; no máximo uma ativa por conta. | Pagamentos | ⚠ ≠ assinatura eletrônica (JusSign) e ≠ assinatura do cliente do advogado. |
| **Assinatura do cliente do advogado** | Cobrança recorrente do advogado para o cliente dele, no Jusfy Pay. | Jusfy Pay | ≠ assinatura (Jusfy cobrando o advogado). |
| **Assinatura eletrônica** | Documento assinado digitalmente pelo JusSign. | Jornada | Não escreva só "assinatura". |
| **Ativação** | Primeiros 30 dias do usuário novo; meta é usar 3+ features. | Produto, Jornada | "Onboarding" é a tela/fluxo, não o período. |
| **Autônomo / escritório / departamento jurídico** | Segmentos do form que separam B2C de B2B. | Comercial, Marketing |  |
| **Autos** | Conjunto de peças e documentos do processo. | Domínio jurídico |  |
| **B2B** | Venda direta a uma organização, com contrato; todos os usuários dela usam os mesmos créditos. | Plataforma, Comercial |  |
| **B2B2B** | Venda por um parceiro que revende a Jusfy com a marca dele (ex.: TR). | Plataforma, B2B |  |
| **B2C** | Venda direta ao advogado, que assina um plano. | Plataforma, Comercial |  |
| **B2G** | Venda a órgão público. | Comercial |  |
| **BaaS** | Banco como serviço: a Celcoin fornece a conta digital do Jusfy Pay. | Jusfy Pay | Para quem não é de engenharia: "a conta digital da Celcoin". |
| **Backfill** | Rodar de novo uma carga para preencher dados antigos. | Engenharia, Dados, JusTracker |  |
| **Backoffice Jusfy / admin / jusfy-admin** | Painel interno da equipe Jusfy (admin.jusfy.com.br): ver conta, cancelar, conceder, trocar e-mail. | Plataforma, Suporte | Evite "admin" sozinho; diga qual painel. |
| **Backoffice OAB / admin-oab** | Painel em que a seccional vê advogados e comissões. | Comercial, Plataforma | ⚠ "backoffice" sozinho é ambíguo. |
| **Banner de regularizar conta** | Aviso de inadimplência na plataforma, vindo do jusfy-credits. | Plataforma, Jornada |  |
| **Base ativa** | Contas com assinatura e acesso hoje; métrica-mãe de produto e OKR da empresa. | Produto, Comercial | ⚠ No HubSpot, lista de contatos assinantes. ≠ conta em uso. |
| **Base de pesquisa (API de risco)** | Banco com a amostra de processos usada pelo modelo de risco. | GDC, Dados | Não diga "feature store" ou "loja offline". |
| **Base fria** | Quem não é assinante: lead ou ex-cliente. | Comercial, Marketing |  |
| **Base legal / finalidade / prazo de retenção** | Os três critérios LGPD para guardar dado depois da exclusão de conta. | Jurídico interno |  |
| **Baseline** | Valor de referência antes da mudança. | Produto, Dados | Não traduza para "linha de base". |
| **Bater o martelo** | Decidir. "Batemos o martelo?" | Todas | Não diga "decisor"; diga quem bate o martelo. |
| **Benefício OAB / pagamento da OAB** | A Jusfy paga a anuidade da OAB do advogado pelo Jusfy Pay. | Jusfy Pay |  |
| **Beta / rodar como beta** | Subir algo novo para poucos, em paralelo ao atual. | Engenharia, Produto | Não diga "modo sombra". |
| **Bilhetagem** | Registro do consumo de créditos por produto. | Plataforma, B2B | Não diga "medição" ou "metering". Para acesso, diga Sistema de Acesso. |
| **Black** | Plano B2C mais alto. | Pagamentos, Comercial | Não traduza para "premium". |
| **Blocker / bloqueado / blocked** | Item que impede outro de andar. | Engenharia, Produto | Não diga "caminho crítico". |
| **Bloco** | Concessão de 30 dias; assinatura trimestral ou anual gera todos os blocos no início. | Plataforma | ≠ bloqueio. |
| **Bloqueio de conta (Jusfy Pay)** | Trava de conta com sinal de fraude. | Jusfy Pay, Financeiro |  |
| **Bloqueio de saldo** | Trava o uso do saldo sem tirar créditos; ainda sem operação no sistema. | B2B | ≠ estorno de pedido. |
| **Bloqueio de usuário** | Impede o usuário de usar a plataforma, sem mexer nas concessões. | Plataforma, Suporte |  |
| **Bônus (concessão)** | Concessão que dá direito de acesso: cortesia, liberação manual, gamificação, campanha. | Plataforma, Suporte | ⚠ Cortesia, bônus e liberação são confundidos. Diga qual. |
| **Bug / Report Bug** | Tipo de chamado no Jira para defeito. | Suporte, Engenharia |  |
| **CAA** | Caixa de Assistência dos Advogados da seccional; fecha o convênio com a Jusfy. | Comercial, Plataforma |  |
| **Cadastro MM** | Serviço de cadastro de processos para cliente B2B: pedido, fila de cadastro, busca por NUP. | B2B, GDC |  |
| **Cancelamento / solicitação de cancelamento** | Pedido do cliente de sair; no JusSub vira cancelamento pendente até o fim do ciclo. | Suporte, Pagamentos | "Churn" é métrica, não fala de atendimento. |
| **Cancelamento de concessões** | Encerra as concessões de assinatura quando a assinatura é cancelada; compras avulsas seguem válidas. | Plataforma |  |
| **Capa (do processo)** | Cabeçalho do processo: classe, partes, vara, valor da causa. | Domínio jurídico, GDC |  |
| **Capacidades (do Copilot)** | Ferramentas que o chat sabe usar: calculadora, jurisprudência, JusFinder. | IA | Não diga "skills" ou "plugins". |
| **Capacity** | Tempo livre do time para pegar algo. | Engenharia | Em plano, não fale de capacidade; diga quem faz e quando. |
| **Captura** | Coleta de dados de processo nos tribunais ou fornecedores. | JusTracker |  |
| **Card** | Item no Jira (história, task, bug). | Engenharia, Produto, Suporte | ⚠ Também elemento de tela. Padrão: [Produto] Assunto: detalhe. |
| **Carga (inicial, histórica)** | Importação em massa de dados para um sistema. | Engenharia, Dados, GDC |  |
| **Cartão Recorrente** | Cobrança mensal no cartão do cliente do advogado até o fim do contrato. | Jusfy Pay |  |
| **Carteira (de créditos)** | Onde fica o saldo de créditos: a conta (B2C), a organização (B2B) ou cada cliente do parceiro (B2B2B). | Plataforma, B2B | ⚠ No Jusfy Pay o dinheiro é "saldo Jusfy Pay". Não diga wallet ou pool. |
| **Casos parecidos** | Card do lead do JusMatch mostrando como terminaram casos semelhantes. | Jornada |  |
| **Catálogo de regras** | Conjunto de regras de prazo usadas pelo motor de prazos. | GDC |  |
| **Celcoin** | Parceiro de banking da conta digital Jusfy Pay. | Jusfy Pay | É fornecedor, não parceiro B2B2B. |
| **Central de Atendimento** | WhatsApp único da Jusfy: IA responde primeiro, humano depois; histórico no HubSpot. | Suporte | Não diga "omnichannel". |
| **Central de Dados** | Projeto Claude para perguntar sobre dados do lakehouse. | Dados |  |
| **Certificado digital (A1)** ⚑ | Certificado ICP-Brasil do advogado ou da empresa, usado para entrar nos sistemas dos tribunais e no Domicílio. | GDC, Jurídico, B2B | Guardar certificado de terceiro depende de parecer do Jurídico. |
| **Cessão / cedente** | Contrato de venda do crédito judicial à Jusfy; cedente é quem vende. | Antecipação, Jurídico interno |  |
| **Chamado** | Card que o Suporte abre no Jira para um squad (projetos ST*). | Suporte, Engenharia | Para card de tech, prefira "chamado" a "ticket". |
| **Chance (de ganhar)** | Como o time fala, internamente, da probabilidade de êxito. | GDC | Para o cliente: "Probabilidade de vitória". |
| **Chargeback** | Contestação do pagamento pelo pagador no cartão; desconta da carteira do advogado. | Jusfy Pay, Financeiro | ≠ estorno (ação da Jusfy). |
| **Chave de API** | Credencial do cliente da API (ck_…); uma por cliente. | B2B | ⚠ "Chave" nunca é feature flag. |
| **Checklist de onboarding** | Documentos pedidos ao cliente do advogado no início (4 itens). | Jornada |  |
| **Checkout / checkout novo** | Fluxo de cadastro e pagamento B2C (/register). "Checkout novo" × "legado". | Checkout, Pagamentos | "Checkout B2B self-service" é outra coisa. |
| **Checkpoint** | Engenharia/B2B: status curto do projeto. Pessoas: ciclo trimestral líder × liderado (com PDI). | Engenharia, Pessoas | ⚠ Diga qual. |
| **Churn / churnado** | Cancelamento; voluntário = advogado cancela, involuntário = falha de pagamento. | Produto, Pagamentos, Comercial | Não diga "evasão". |
| **Ciência** | Momento em que o destinatário toma conhecimento da comunicação; o prazo conta a partir dela. | Domínio jurídico | No Domicílio, abrir o inteiro teor registra ciência. |
| **Citação** | Ato que chama o réu ao processo para se defender. | Domínio jurídico, JusTracker | ≠ intimação. |
| **Cliente** | Não use sozinho: conta, organização, parceiro, cliente do parceiro, cliente da API, pagador, cliente do advogado ou lead. | Todas | ⚠ Suporte usa "cliente" para o advogado. |
| **Cliente da API** | Empresa que integra pela API e paga pelas chamadas. | B2B | Pode ou não ter conta. |
| **Cliente do advogado** | Pessoa ou empresa atendida pelo escritório; no Jusfy Pay, quem paga a cobrança. | Jornada, Jusfy Pay | Não é cliente da Jusfy. Suporte diz "cliente final". |
| **Cliente do parceiro** | Advogado ou escritório que usa a Jusfy pelo produto do parceiro, com conta e carteira próprias. | B2B | Evite "advogado TR", "usuário whitelabel". |
| **Cliente final** | Cliente do advogado (quem paga a cobrança no Jusfy Pay). | Suporte, Jusfy Pay | No B2B, "cliente final" às vezes é o cliente do parceiro. Diga qual. |
| **Clientes / Área do Cliente / CRM de clientes** | Tela onde o advogado gere os clientes dele: lista, quadro, ficha, sugestões. | Jornada | ⚠ CRM ≠ HubSpot. |
| **CNJ (número CNJ)** | Número único do processo no padrão do Conselho Nacional de Justiça (20 dígitos); chave do processo no GDC. | Domínio jurídico, GDC | Também é o órgão. NUP é o mesmo número. |
| **Cobrança** | Pedido de pagamento: Jusfy → advogado (Pagamentos) ou advogado → cliente dele (Jusfy Pay). | Pagamentos, Jusfy Pay | ⚠ Sempre diga qual. |
| **Cobranças vencidas sem execução** | Cobrança recorrente que deveria ter rodado e não rodou. | Pagamentos |  |
| **Código do produto** | Identificador de um produto liberável (ex.: rmc, calc.rmc). | Plataforma, B2B | Definido pela squad dona. |
| **Cofre de credenciais** ⚑ | Onde o GDC guarda, cifradas, as credenciais jurídicas dos clientes (certificado, acesso ao Domicílio). | GDC | Termo do plano; confirmar o nome usado pelo time. |
| **Comarca** | Território de atuação de um juízo de 1ª instância. | Domínio jurídico |  |
| **Comissão** | Valor repassado à seccional (por advogado ativo) ou ao afiliado (por venda). | Comercial, Marketing | ⚠ Diga de quem. |
| **Concessão** | Registro que dá a uma conta direito de acesso, saldo, ou os dois, com início, fim e motivo. | Plataforma | Não chame de "crédito" quando o assunto é acesso. |
| **Conciliação** | Saber qual pagamento casa com qual assinatura, cliente ou pedido. | Financeiro, B2B | Não diga "reconciliação". |
| **Consumidores (de serviço)** | Quem chama um serviço: app, WhatsApp, Mapa. | GDC, Engenharia | Não diga "chamadores". |
| **Consumo** | Débito de unidades por um usuário em um produto; nunca debita duas vezes a mesma ação. | Plataforma |  |
| **Conta** | Conta Jusfy: tem usuários, créditos, assinatura e dados de cobrança. | Plataforma | ⚠ ≠ conta Jusfy Pay (conta digital). Evite cliente/customer. |
| **Conta em uso** | Conta com uso da plataforma nos últimos N dias (padrão 14). | Plataforma, Produto | Evite "ativo". |
| **Conta Jusfy Pay** | Conta digital do advogado na Celcoin; uma ativa por conta. | Jusfy Pay | Não escreva só "conta". |
| **Contas internas** | Contas da própria Jusfy, primeiro público de um rollout. | Engenharia, Produto | Use em vez de "canário". |
| **Contato** | Jornada: telefone/e-mail de um cliente do advogado. Ads: clique no WhatsApp do advogado. HubSpot: objeto Contato. | Jornada, Marketing | ⚠ Diga qual. |
| **Contestação** | Defesa do réu no processo. | Domínio jurídico | ≠ chargeback. |
| **Contrato** | Acordo com organização ou parceiro: vigência, ciclo, pré ou pós-pago. | B2B, Financeiro | Não chame de "plano". |
| **Contrato de API** | Interface/schema combinado entre sistemas. | Engenharia | Não diga "contrato de eventos". |
| **Convênio** | Contrato com CAA/OAB que dá plano especial ao advogado. | Comercial, Pagamentos |  |
| **Copilot / Copiloto** | Novo assistente de IA da plataforma (JusGPT 2.0), em rollout em nov/2026. | IA | As duas grafias convivem. |
| **Copy** | Texto de e-mail, anúncio ou LP. | Marketing | Não diga "redação publicitária". |
| **Core** | Plano B2C de entrada da escada recorrente; substituiu o One. | Pagamentos, Comercial | Slack ainda diz "One". |
| **Corte (de banco)** | Troca final de banco na migração (dump, restore, apontar). | Engenharia, GDC |  |
| **Cortesia** | Assinatura sem pagamento, com prazo; termina no fim do prazo. | Pagamentos, Suporte | ⚠ Não é bônus nem liberação manual. |
| **Cotação** | Custo de um produto em créditos. | Plataforma, B2B | Diga qual: cotação do parceiro ou cotação da chamada. |
| **Cotação da chamada** | Custo em créditos de uma chamada de API, calculado antes de executar. | B2B |  |
| **Cotação do parceiro / tabela própria** | Tabela de custo em créditos própria de um parceiro. | B2B |  |
| **Crédito** | Concessão com saldo de um produto (unidade de uso). | Plataforma | ⚠ Não é dinheiro nem crédito judicial (RPV, precatório). |
| **Crédito universal** | Crédito que vale para vários produtos, com custo diferente por produto. | Plataforma, Produto |  |
| **Créditos avulsos** | Créditos comprados fora do plano (na TR, pacotes de 100). | Plataforma, Pagamentos, B2B | Não diga "top-up" ou "pacote adicional". |
| **Créditos de JusMatch** | Créditos que o plano dá por mês para desbloquear leads. | Jornada |  |
| **Criador de Conteúdo** | Add-on de IA que gera post de Instagram (arte e legenda) e agenda. | Inovação |  |
| **Criativo / arte** | Peça de anúncio. | Marketing | Não diga "peças criativas". |
| **Critério de aceite** | Condição para o card estar pronto; fica no próprio card. | Produto, Engenharia | Não diga "pronto quando". |
| **CS / Sucesso ao Cliente · Expansão** | Time que vende para quem já é cliente: upgrade, plano personalizado, Ads. | Suporte, Comercial | "CS" não é suporte. |
| **CSAT** | Satisfação declarada pelo cliente. | Produto, Suporte |  |
| **CTA** | Botão ou link de ação. | Marketing, Produto | Não diga "chamada para ação". |
| **D-1 / D+0 / D+30** | Dia de referência ou prazo de liquidação. | Financeiro, Jusfy Pay | ⚠ D-3 a C+22 é a régua de cobrança. |
| **Dado divergente** | Informação capturada diferente da fonte (ex.: partes divergentes). | GDC, JusTracker | Não diga "fato errado". |
| **Daily** | Reunião diária curta do squad (às vezes async). | Engenharia, Produto |  |
| **Dar lost / ganho / perda** | Fechamento do deal no HubSpot. | Comercial |  |
| **Dash B2B / panorama de processos** | Dashboard de processos para clientes B2B, com classificação de risco manual. | GDC, B2B | ⚠ "Dashboard" tem vários sentidos. |
| **Dashboard (tela)** | Tela inicial da plataforma, com atalhos para as features. | Produto | ⚠ ≠ dash do Metabase. Diga qual. |
| **Data limite** | Campo do Jira com o prazo do épico. | Engenharia, Produto | ≠ prazo processual. |
| **Deal / negócio** | Registro de venda no HubSpot ("uma deal" ou "o deal"). | Comercial, Suporte | "Oportunidade" é do JusMatch. |
| **Degustação** | Entrada curta e paga (trial pago) que migra para o plano recorrente. | Pagamentos, Produto | ≠ teste grátis. |
| **Deploy / deployar** | Publicar uma versão num ambiente. | Engenharia | Não diga "implantar". |
| **Desbloqueio** | Compra de uma oportunidade do JusMatch com créditos; até 3 advogados por oportunidade. | Jornada |  |
| **Desfecho** | Resultado do processo: procedente, procedente em parte, acordo, improcedente, extinto. | Domínio jurídico, GDC |  |
| **Destravar** | Tirar um bloqueio. | Todas | Não diga "desbloquear" em plano. |
| **Dev / stg / prod** | Ambientes: desenvolvimento, staging, produção. | Engenharia | "HML" não se usa. ≠ Sandbox da API. |
| **Direito de acesso** | Permissão de passar do paywall num período; não depende de saldo. | Plataforma | ≠ saldo; ≠ assinatura ativa. |
| **Discovery** | Fase de investigação antes de construir; 🔵 no farol. | Produto | ⚠ "Discovery" também é a captura de mar aberto do JusTracker. |
| **Disparo / disparar** | Envio em massa por e-mail ou WhatsApp. | Marketing | Não diga "comunicação em massa". |
| **Distribuição** | No JusTracker: captura de processos recém-distribuídos para uma OAB ou parte. No direito: envio do processo a uma vara. | JusTracker, Domínio jurídico | ⚠ ≠ roleta de deals. |
| **DJE (diário)** | Diário de Justiça Eletrônico de cada tribunal. | Domínio jurídico, JusTracker | ⚠ A sigla também aparece para o Domicílio. Escreva por extenso. |
| **DJEN** | Diário de Justiça Eletrônico Nacional, do CNJ; concentra as publicações dos tribunais. | Domínio jurídico, JusTracker |  |
| **Documento fiscal** | Nota ou cupom fiscal; comprovante de cartão não vale para reembolso. | Financeiro |  |
| **Domicílio (Judicial Eletrônico)** | Caixa do CNJ (PDPJ) onde chegam citações e intimações eletrônicas de empresas e pessoas. | Domínio jurídico, B2B | Escreva "Domicílio", não "DJE". |
| **DPO** | Encarregada de dados pessoais, no Jurídico. | Jurídico interno | Não diga "encarregado de proteção de dados". |
| **Dual write** | Gravar em dois destinos ao mesmo tempo durante uma migração. | Engenharia, GDC |  |
| **eNPS / farol de preenchimento** | Pesquisa de clima e o % de respostas por área. | Pessoas | ⚠ "Farol" em engenharia é status 🟢🟡🔴. |
| **Enterprise** | Venda B2B para empresa maior; também nome do form do site. | Comercial |  |
| **Épico** | Unidade principal de planejamento no Jira, ligada a um item de roadmap. | Engenharia, Produto |  |
| **Escritório** | Conta B2C de advogado, com titular e subusuários; também o perfil (nome, CNPJ, logo). | Plataforma, Suporte | ≠ organização. |
| **Esteira** | Fluxo de trabalho: CI/CD, fila de demandas, pipeline de dados ou esteira de pagamento. | Engenharia, Antecipação | ⚠ Diga qual. |
| **Estimativa estatística** | Parte da análise de risco que vem do modelo. | GDC | Não diga "referência estatística". |
| **Estorno** | Devolver pagamento ao pagador; em créditos, devolver unidades consumidas. | Financeiro, Jusfy Pay, Plataforma | ⚠ Diga qual: estorno de consumo, estorno de pedido ou reembolso. |
| **Estorno de consumo** | Devolve à carteira as unidades de um consumo. | Plataforma |  |
| **Estorno de pedido** | Retira os créditos de um pedido de parceiro; ainda sem operação no sistema. | B2B |  |
| **Etapa do cliente** | Fase do cliente do advogado: Potencial, Negociação, Ativo, Inativo. | Jornada | Não diga "status" nem "Finalizado". |
| **Eval / gate de eval** | Teste automático de qualidade de uma capacidade de IA, rodando na PR. | IA |  |
| **Evento (CRM)** | Item do histórico do cliente do advogado. | Jornada | Não diga "atividade" ou "agenda". |
| **Exclusão de conta** | Pedido do usuário para apagar a conta; a LGPD permite guardar parte dos dados. | Jurídico interno, Plataforma |  |
| **Experimente / Freemium** | Plano gratuito de aquisição ("Experimente - Freemium"). | Pagamentos, Marketing | ≠ teste grátis; ≠ Degustação. |
| **Faixa (P1–P7)** | Nível comercial da TR; o Slack diz "plano P1 a P7". | B2B | Nome ainda em decisão. Não use "franquia por faixa". |
| **Fallback / queda para o legado** | Chamada que o motor novo de IA recusa e o legado atende. | IA |  |
| **Farol** | Status da iniciativa: ✅ concluído, 🟢 no prazo, 🟡 em risco, 🔴 atrasado, 🔵 discovery. | Produto, Engenharia | Não diga "semáforo" ou "status RAG". |
| **Fase 1 / Fase 2** | Etapa de rollout, com público e data ("Fase 1: contas internas"). | Engenharia, Produto | Não diga "onda". |
| **Fatura** | Valor cobrado em um ciclo da assinatura. | Pagamentos, Jusfy Pay | Não diga "invoice". ≠ nota fiscal. |
| **Feature** | Funcionalidade; a engenharia diz "feature", comunicação diz o nome da tela ou aba. | Engenharia, Produto | Fora da engenharia, prefira "produto" ou o nome. |
| **Feature flag / flag / FF** | Liga ou desliga código sem deploy (Unleash). | Engenharia | Não é produto. Nunca chame de "chave". |
| **Ficha do cliente** | Tela do cliente do advogado com abas Documentos, Prazos e Tarefas, Processos, Financeiro. | Jornada, GDC |  |
| **Financeiro (aba do GDC)** | Valor da carteira de processos e ganho ou perda potencial. | GDC | ⚠ ≠ time Financeiro; ≠ aba Financeiro da ficha do cliente. |
| **Financeiro (time)** | Área interna: contas a pagar/receber, NF, saques do Jusfy Pay, KYC. | Financeiro | Não diga "departamento financeiro". |
| **Fix / hotfix** | Correção; hotfix é a urgente. "Subir o fix". | Engenharia | Não diga "correção emergencial". |
| **Fornecedor (de dados)** | Empresa externa de dados processuais: Digesto, Judit, Escavador. | JusTracker, GDC | ≠ parceiro. |
| **Franquia de créditos** | Créditos de cada produto recebidos por ciclo do contrato B2B. | B2B | Não chame de "plano". |
| **FUP** | Follow-up com pessoa ou campanha. | Comercial |  |
| **Gamificação / MGM** | Ranking, XP e desafios; indicação (Member Get Member) que dá créditos universais. | Jornada |  |
| **Gateway (de pagamento)** | Empresa que processa o pagamento: Pagar.me, Asaas, Celcoin. | Pagamentos | ≠ JusSub, Jusbill (sistemas da Jusfy). |
| **Gateway de tradução / gateway legado** | Camada que traduz chamadas legadas para o Novo GDC. | GDC, Engenharia | Não diga "fachada". |
| **GDC / Gestão de Casos** | Módulo de processos e prazos do advogado. | GDC, Produto | Também "Processos e Prazos", "JusProcessos". |
| **Gestão de Clientes** | Área que junta Suporte Técnico, Retenção e CS. | Suporte | "Operações" é a diretoria. |
| **Handoff** | Entrega do design (Figma) para dev. | Produto | ≠ repasse (frente inteira). |
| **Handover / passar a bola** | Passar uma frente ou caso para outro time ou pessoa. | Todas |  |
| **Help Desk** | Caixa de conversas do HubSpot onde o atendente trabalha. | Suporte |  |
| **help.jusfy.com.br** | Central de ajuda pública (tópicos, manuais). | Suporte | "Base de conhecimento" é a base da IA. |
| **Homologação** | Tarefa de teste de ponta a ponta antes da virada. | Engenharia, GDC | ⚠ Não é ambiente (use stg). No direito, homologar = juiz aprovar acordo. |
| **Honorários (sucumbenciais / contratuais)** | Remuneração do advogado: paga pela parte vencida / combinada com o cliente. | Domínio jurídico, Antecipação |  |
| **Hub / HubSpot** | CRM de vendas, marketing e atendimento da Jusfy. | Comercial, Marketing, Suporte | ⚠ ≠ CRM de clientes do advogado. |
| **Hydra / client do Hydra / M2M** | Credencial de serviço para serviço (client_credentials). | Engenharia, Plataforma | Não diga "token de serviço". |
| **IA Personalizada ⚑** | Add-on de IA configurada para o escritório; sentido exato não confirmado. | Inovação |  |
| **IA WhatsApp / JusZap / IA do whats** | Add-on: robô de IA no WhatsApp do escritório para atender os clientes do advogado. | Inovação, Suporte | ⚠ ≠ IA da Central de Atendimento da Jusfy. |
| **Ilimitado** | Convenção de 9999 unidades; não existe campo "ilimitado". | Plataforma, B2B |  |
| **Impacto: Atrapalha / Bloqueia o trabalho** | Gravidade do relato N2. | Suporte | Não use "P1/P2". |
| **Impersonate** | Entrar na conta do cliente pelo admin para ver o que ele vê. | Suporte, Plataforma | Não diga "personificar". Não libera o acesso para o advogado: para isso, "liberar pelo admin" ou "desligar o 2FA da conta". |
| **Incidente** | Indisponibilidade ou erro grave em produção; tem workflow no Slack. | Engenharia | Suporte pergunta "estamos com instabilidade?". |
| **Indica Jusfy** | Campanha de indicação de cliente B2B por colaborador. | Pessoas, Comercial | ≠ Indicação de Suporte. |
| **Indicação de Suporte** | Deal que o atendente registra no HubSpot quando o caso vira venda. | Suporte, Comercial |  |
| **Iniciativa / iniciativa horizontal** | Esforço de produto; a horizontal atravessa vários times (projeto IHE). | Engenharia, Produto |  |
| **Inovação (squad)** | Incuba produtos novos (add-ons, LPs, JusScore, Ads) e depois repassa. | Inovação |  |
| **Instância** | Grau de jurisdição (1º grau, 2º grau, tribunais superiores). | Domínio jurídico |  |
| **Inteiro teor** | Texto completo da decisão ou da comunicação. | Domínio jurídico | No Domicílio, consultar gera ciência. |
| **Intimação** | Comunicação à parte ou ao advogado sobre um ato do processo; costuma abrir prazo. | Domínio jurídico | ≠ citação; pode chegar por publicação ou pelo Domicílio. |
| **Item de roadmap / ROADMAP-N** | Item do projeto ROADMAP no Jira; todo épico liga a um. | Produto, Engenharia |  |
| **Item do plano** | O que o plano entrega: créditos, acesso ou algo incluído. | Pagamentos | Não diga "produto" ou "benefício". |
| **Job / cron / worker / rotina** | Tarefa agendada ou em segundo plano. | Engenharia |  |
| **Jornada (squad)** | Squad de clientes do advogado, leads, gamificação, WhatsApp e JusSign. | Jornada | ⚠ "Jornada" no HubSpot = lifecycle. Evite "jornada" como enfeite. |
| **Jurídico (área)** | Jurídico interno da empresa; demandas pelo formulário do Jira. | Jurídico interno | ⚠ "Jurídico" também é o cliente B2B (departamento jurídico). |
| **Jurimetria** | Visão estatística da carteira de processos (fase, tempo, desfecho) no Novo GDC. | GDC, Produto |  |
| **Jurisprudência** | Decisões anteriores dos tribunais usadas como referência. | Domínio jurídico, IA |  |
| **Jusbill** | Sistema de assinaturas da geração anterior, ainda em uso. | Pagamentos |  |
| **JusCalc** | Calculadoras jurídicas (Fácil, Completa, Pensão); a IA monta o plano de cálculo, a engine calcula. | Calculadoras |  |
| **JusChat** | Backend do JusGPT legado e também o chat de qualificação de leads do JusMatch. | IA, Jornada | ⚠ Diga qual. |
| **JusFinder** | Catálogo de consultas por CPF, CNPJ, placa ou nome. | Calculadoras, Produto |  |
| **Jusfy Academy / JusClass** | Cursos para advogados. | Produto, Marketing |  |
| **Jusfy Ads / Jusfy Agency** | Serviço em que a Jusfy monta LP e campanha de Google Ads para o advogado. | Inovação, Marketing | ⚠ "ads" também é a mídia paga da própria Jusfy. |
| **Jusfy Contabilidade / JusCont** | Contabilidade para o advogado (abrir CNPJ, impostos), com contador parceiro. | Inovação, Comercial | ⚠ ≠ contabilidade interna da Jusfy. |
| **Jusfy OAB** | Planos especiais e painel para convênios com OAB/CAA. | Comercial, Plataforma |  |
| **Jusfy Pay** | Produto em que o advogado cobra e recebe dos clientes dele; conta digital do advogado. | Jusfy Pay | "Fintech" é a área, não o produto. |
| **jusfy-credits / Sistema de Acesso** | Fonte da verdade sobre acesso à plataforma e saldo por produto. | Plataforma | Não diga "sistema de créditos" quando o assunto é acesso. |
| **JusGPT / IA da Jusfy** | Chat jurídico de IA; o atual é o "legado", sendo trocado pelo Copilot. | IA |  |
| **JusHelp** | Bot de WhatsApp que atende quem procura advogado e gera oportunidades para o JusMatch. | Jornada |  |
| **JusMatch** | Vitrine de leads (casos de quem procura advogado) que o advogado desbloqueia com créditos. | Jornada |  |
| **Juspay** | Serviço que envia o pagamento ao gateway. | Pagamentos |  |
| **JusProcessos** | Nome antigo/comercial do módulo de processos (e dos e-mails). | GDC, Comercial |  |
| **JusScore** | Consulta de score/risco oferecida ao B2B (RH, imobiliário, KYC). | Inovação, Comercial |  |
| **JusSign** | Assinatura eletrônica de documentos. | Jornada |  |
| **JusSub** | Sistema atual de assinaturas, planos, cupons, ofertas e cortesias. | Pagamentos, Suporte |  |
| **JusTracker** | Serviço de captura e monitoramento de processos e publicações por bots. | JusTracker |  |
| **KR / KRs táticos** | Key result da squad, abaixo do OKR da empresa (KR1, KR2…). | Produto | Não diga "indicador-chave". |
| **KYC** | Verificação de identidade do titular antes do saque (nível 1 basic, nível 2 bank). | Jusfy Pay, Financeiro | Não diga "onboarding financeiro". |
| **Lakehouse / BigQuery** | Plataforma de dados; camada Core é a referência de contas e usuários. | Dados |  |
| **lawsuit / jusfy-lawsuit** | Repositório e serviço do Novo GDC. | GDC, Engenharia | ≠ lilsuit. |
| **Lead** | Possível cliente da Jusfy (advogado, escritório, empresa), acompanhado pelo Comercial no HubSpot. | Comercial, Marketing | ⚠ No JusMatch, "lead" é o possível cliente do advogado ("card do lead"). Diga qual. |
| **Legado** | O sistema antigo que convive com o novo até a virada ("o legado" × "o Novo"). | Engenharia |  |
| **Legal One** | Sistema da TR integrado ao white label. | B2B |  |
| **LGPD** | Lei de dados pessoais; motivo prático para não expor e-mail de cliente em canal público. | Jurídico interno, Todas |  |
| **Liberação manual** | Direito de acesso dado pelo backoffice, com prazo. | Plataforma, Suporte, Financeiro | ⚠ Não é tolerância nem cortesia. |
| **Liberar** | Dar acesso, crédito, produto ou ligar algo para um público. | Todas | Não diga "habilitar" ou "conceder". |
| **Licença ⚑** | Sem definição ainda no B2B. | B2B | Não use até definir. |
| **Light / planos exclusivos** | Planos com desconto da parceria OAB/CAA, em LP própria. | Comercial, Pagamentos |  |
| **lilsuit** | Backend antigo do GDC, com fila Redis. | GDC, Engenharia | ≠ lawsuit. |
| **Link de pagamento** | Cobrança criada pelo advogado e enviada ao cliente dele: avulsa, parcelada ou recorrente. | Jusfy Pay, Financeiro | Não diga "oferta". |
| **Liquidação** | Data em que o valor pago fica disponível no saldo Jusfy Pay. | Jusfy Pay | Não diga "compensação". |
| **Login com Microsoft / tenant Microsoft** | Login corporativo via Microsoft Entra ID. | Plataforma | ≠ tenant (organização). |
| **LP** | Landing page de campanha (domínio page.jusfy). | Marketing | Não diga "página de destino". |
| **Macro / snippet** | Resposta pronta no Help Desk. | Suporte | Não diga "template de resposta". |
| **Mapa do Caso (MdC)** | Ficha do processo: cabeçalho, prazos, andamentos, publicações, relações, documentos. | GDC |  |
| **Mar aberto / Discovery ⚑** | Captura ampla de processos, além das OABs cadastradas. | JusTracker | Sentido exato não confirmado. |
| **Membro** | Login de uma pessoa no Jusfy Pay; vários por merchant. | Jusfy Pay | ≠ subusuário. |
| **Merchant** | Escritório que cobra pelo Jusfy Pay. | Jusfy Pay | Termo de dev; Suporte e Financeiro dizem "usuário" ou "a Dra.". |
| **Metabase** | Ferramenta de BI; "dash do Metabase". | Dados, Produto |  |
| **Migração** | Mover dados ou clientes de um sistema para outro, em lotes. | Engenharia, Dados |  |
| **Modelo de cobrança da API** | Pós-pago (criado pela Jusfy, pago em dinheiro) ou pago com créditos (debita a carteira). | B2B | Não diga "tipo de conta" ou "plano". |
| **Modelo de risco** | Modelo estatístico de 5 desfechos por processo; treinado e ativado manualmente. | GDC, Dados |  |
| **Monitoramento (de processo)** | Acompanhar um processo e trazer andamentos e publicações novas. | JusTracker, GDC, Comercial | ⚠ ≠ monitoramento de infra. |
| **Monólito / jusfy-backend** | Backend principal e mais antigo da plataforma. | Engenharia |  |
| **Motivo da concessão** | Por que a concessão existe: assinatura paga, teste grátis, cortesia, liberação manual, gamificação, compra, contrato. | Plataforma |  |
| **Motor de engajamento** | Iniciativa de Jornada para manter o uso ao longo do mês. | Jornada | ⚠ "Motor" também é motor de prazos e motor novo de IA. |
| **Motor de prazos** | Componente que calcula prazos a partir do catálogo de regras. | GDC |  |
| **Motor novo / Strands** | Serviço novo de IA (ai-platform-service) e o SDK onde roda. | IA |  |
| **MRR** | Receita recorrente mensal (B2C, B2B, Trial, One-Shot). | Financeiro, Produto, Comercial | Não traduza. |
| **mTLS** | Certificado de acesso exigido pela Celcoin para a integração. | Jusfy Pay, SRE | Para quem não é de engenharia: "o certificado de acesso da Celcoin". |
| **MVP / v0 / v1** | Primeira entrega reduzida e as versões seguintes. | Engenharia, Produto |  |
| **N2** | Segundo nível para a IA da Jusfy: formulário que vira item numa fila (#suporte-ia-jusfy-n2). | Suporte, IA | O N1 é o Suporte Técnico. |
| **No ar / ir pro ar** | Disponível em produção. | Todas | Não diga "lançado oficialmente". |
| **Nota fiscal / NF** | NFS-e emitida ao cliente depois do pagamento; também a NF mensal do colaborador PJ. | Financeiro, Pagamentos | ⚠ Diga qual. Não diga "invoice". |
| **Notificação extrajudicial** | Notificação formal recebida fora do processo; vai ao Jurídico na hora. | Jurídico interno |  |
| **Novo GDC** | Novo módulo de Gestão de Casos (backend jusfy-lawsuit), que substitui o legado (lilsuit). | GDC | "O Novo" × "o legado". |
| **NUP** | Número Único do Processo; o mesmo número CNJ. | Domínio jurídico, JusTracker |  |
| **OAB (número)** | Inscrição do advogado na Ordem; unidade de cadastro para monitorar processos. | Domínio jurídico, GDC, JusTracker | ⚠ Também a entidade/seccional. Diga qual. |
| **OAB suplementar** | Inscrição do advogado em outra seccional, também monitorável. | GDC, JusTracker |  |
| **Oferta** | Proposta comercial pronta, enviada por link; também desconto com prazo (ex.: Black November). | Pagamentos, Marketing | Sentido único ainda em decisão. ≠ link de pagamento. |
| **OKRs Company level** | Objetivos da empresa citados em todo lançamento: Base ativa, Churn, MRR. | Produto, Liderança |  |
| **One** | Nome antigo do plano B2C de entrada, trocado por Core. | Pagamentos, Comercial | Ainda aparece no Slack e em LP. |
| **Operações / Diretoria de Operações** | Diretoria de CS, Suporte e Gestão de Clientes. | Suporte | ⚠ "Ops" em engenharia é infra. |
| **Oportunidade** | Possível cliente do advogado, vindo do JusMatch ou de anúncios. | Jornada | O time diz "lead do JusMatch"; "oportunidade" só no texto para o advogado. |
| **Organização (org)** | Cliente B2B com contrato: empresa ou escritório grande; agrupa várias contas. | Plataforma, B2B | Engenharia diz "tenant". ≠ escritório. |
| **Origem do cliente** | Como o cliente do advogado chegou: manual, via OAB, Jusfy Pay, JusMatch. | Jornada |  |
| **Outbound / cadência** | Prospecção ativa B2B a partir de lista de empresas. | Comercial |  |
| **Pacote de produtos** | Produtos que um tenant pode ver e usar. | B2B | Não chame de "plano". |
| **Pagador** | Cadastro de cobrança de uma conta em cada sistema de pagamento. | Pagamentos | ⚠ No Jusfy Pay, pagador é o cliente do advogado. |
| **Pagamento (Jusfy Pay)** | Tentativa de pagamento de uma cobrança no gateway. | Jusfy Pay |  |
| **Pagante** | Conta com pagamento confirmado no ciclo vigente. | Pagamentos, Produto | ≠ assinante. |
| **Pagar.me** | Gateway de pagamento; o painel é "a dash da Pagar.me". | Pagamentos, Financeiro |  |
| **Painel admin (fintech) / fila** | Tela interna onde o Financeiro aprova saque, antecipação e KYC. | Jusfy Pay, Financeiro |  |
| **Painel da CAA** | Painel da Jusfy OAB para as CAAs. | Comercial |  |
| **Painel da organização** | Painel do cliente B2B (hoje "Dashboard B2B"). | B2B |  |
| **Painel do parceiro / b2b-admin** | Painel de gestão do parceiro (ex.: painel da TR). | B2B | Não diga "console do parceiro". |
| **Paliativa (solução)** | Contorno temporário enquanto tech corrige. | Suporte | Não diga "workaround". |
| **Parceiro** | Empresa que revende a Jusfy com a marca dela (B2B2B). | Plataforma, B2B | ⚠ ≠ fornecedor, afiliado, OAB/CAA. |
| **Paridade funcional** | O novo faz tudo o que o antigo fazia. | Engenharia, GDC |  |
| **Parte / polo ativo / polo passivo** | Quem está no processo; ativo = autor, passivo = réu. | Domínio jurídico, GDC |  |
| **Paywall** | Barreira que bloqueia quem não tem direito de acesso. | Plataforma, Produto |  |
| **PDPJ** | Plataforma Digital do Poder Judiciário (CNJ): APIs de processos e Domicílio; "base PDPJ" do risco. | Domínio jurídico, GDC, JusTracker |  |
| **Pedido de créditos / aviso de compra** | Compra de créditos do parceiro para um cliente dele; entra como crédito comprado. | B2B |  |
| **Perfil do escritório** | Identidade do escritório (logo, contato) usada na cobrança e no onboarding. | Jornada, Jusfy Pay |  |
| **Pesquisa (JusTracker)** | Busca diária por OAB ou parte para achar processos novos. | JusTracker |  |
| **Pessoas / People** | Área de RH. | Pessoas | Não diga "recursos humanos". |
| **Phishing** | Golpe por e-mail ou WhatsApp se passando por alguém da empresa. | Pessoas, Todas |  |
| **Pipe / pipeline / funil** | Etapas do deal no HubSpot. | Comercial | ⚠ Em Dados, pipe = pipeline de dados. |
| **Placar de pontos / scorecard** | Score antigo do risco, marcado como obsoleto. | GDC |  |
| **Plano** | Oferta com preço e ciclo que o advogado assina (Core, Ultimate, Black, Degustação). | Pagamentos | ⚠ No B2B diga "plano B2B" (P1–P7, padrão ou customizado) ou "contrato". |
| **Plano especial / grupo de planos** | Plano de convênio CAA e o agrupamento que define os créditos. | Pagamentos, Suporte |  |
| **Plano padrão** | Plano B2C de prateleira. | Comercial | ≠ plano personalizado. |
| **Plano personalizado** | Plano negociado por CS ou vendas para escritório ou empresa. | Comercial, Suporte | "Plano enterprise" só no form. |
| **Plano-b2b** | Catálogo de produtos de um tenant (nome proposto para não colidir com Pagamentos). | B2B | Ainda em discussão; prefira "pacote de produtos". |
| **Plataforma Jusfy** | Produto web do advogado (app.jusfy.com.br). | Produto |  |
| **Pós-pago** | Uso até um teto, pago depois pelo consumo. | B2B, Comercial |  |
| **Postmortem** | Análise depois de um incidente. | Engenharia, Suporte |  |
| **PR** | Pull request ("a PR" ou "o PR"). | Engenharia |  |
| **PRD** | Documento de requisitos da iniciativa. | Produto | Não diga "spec" ou "documento de visão". |
| **Pré-pago** | Créditos comprados antes do uso. | B2B, Comercial |  |
| **Precatório** | Pagamento de condenação do poder público acima do teto da RPV, em fila. | Domínio jurídico, Antecipação | ≠ crédito da plataforma. |
| **Probabilidade de vitória** | Nome, para o cliente, da chance de ganho de cada processo. | GDC, Produto | Use só em texto externo; internamente "chance". |
| **Procedente / procedente em parte / improcedente / extinto** | Desfechos: autor ganha tudo, ganha parte, perde, ou processo encerrado sem mérito. | Domínio jurídico, GDC |  |
| **Processo fantasma ⚑** | Processo que aparece na base sem existir de fato ou duplicado. | JusTracker, GDC | Sentido exato não confirmado. |
| **Processos e Prazos** | Nome do menu do módulo de processos. | GDC |  |
| **Procon / Reclame Aqui** | Reclamação pública ou ao órgão de consumidor; sobe a prioridade do chamado. | Suporte, Jurídico interno |  |
| **Produto** | Funcionalidade liberável com código; pode consumir saldo ou não. | Plataforma | ⚠ ≠ feature flag, item do plano, linha comercial. |
| **Produto de API / API das Calculadoras** | Cálculos e consultas vendidos por API, com chave. | B2B |  |
| **Proposta** | Antecipação: oferta ao credor após análise. Jornada: proposta de honorários do advogado ao cliente. | Antecipação, Jornada | ⚠ Diga qual. |
| **Protocolo da cessão** | Registro da cessão no processo; depois vai para pagamento. | Antecipação |  |
| **Protótipo (navegável)** | Protótipo clicável em Figma ou artifact. | Produto | Não diga "mockup". |
| **Provisionamento de conta** | Criar ou achar a conta do usuário no primeiro acesso (SSO, webhook). | Plataforma, B2B |  |
| **Publicação** | Ato publicado em diário oficial (DJEN, DJE); fonte de intimações. | Domínio jurídico, JusTracker | ⚠ No JusTracker também = deploy. |
| **Puxar** | Assumir uma tarefa, chamar uma reunião ou buscar dados. | Todas |  |
| **Qualificação do lead / juiz automático** | Pipeline de IA que avalia leads do JusMatch. | Jornada, IA |  |
| **Radar de Regularidade ⚑** | Produto B2B de Inovação lançado em nov/2026; só LP e campanha vistas. | Inovação, Comercial |  |
| **Reativação** | Cliente que volta a assinar; tipo de negócio no HubSpot. | Comercial, Suporte |  |
| **Recurrence** | Serviço que gera a fatura de cada ciclo. | Pagamentos |  |
| **Reembolso** | Devolução de dinheiro de um pagamento; ou despesa do colaborador lançada no VExpenses. | Pagamentos, Financeiro | ⚠ Diga qual. |
| **Refinamento / pré-refino** | Reunião para detalhar cards antes de puxar. | Produto, Engenharia | Não diga "grooming". |
| **Régua** | Sequência automática de mensagens: régua de cobrança (D-3 a C+22) ou régua de e-mail/onboarding. | Pagamentos, Jusfy Pay, Marketing | ⚠ Diga qual. Nunca para risco. |
| **Renovação** | Início do bloco seguinte: zera o saldo ou estende a validade. | Plataforma |  |
| **Repasse** | Produto: passar uma frente para outra squad (com doc). B2B: valor repassado ao parceiro. | Produto, B2B | ⚠ Diga qual. |
| **Réplica** | Engenharia: réplica do banco ou réplica de pod. Direito: resposta do autor à contestação. | Engenharia, Domínio jurídico | ⚠ Diga qual. |
| **Reportado → Em análise → Confirmar solução → Resolvido por tech** | Status do chamado no Jira; "Arquivado ou não procedente" encerra sem ação. | Suporte, Engenharia | Use o status, não "fechado". |
| **Rescisão** | Encerramento de contrato B2B. | Financeiro, Jurídico interno | Não diga "distrato". |
| **Responsável / ponto focal / squad dona** | Quem cuida de algo. | Todas | Não diga "time dono" ou "owner". |
| **Retenção / salvos / perdidos** | Quem pediu cancelamento e ficou / saiu. | Suporte | Não diga "taxa de recuperação". |
| **Retorno / devolutiva** | Resposta ao cliente, ou do squad ao Suporte. | Suporte, Antecipação | ≠ feedback (opinião). |
| **Roleta / roletar** | Distribuição automática de deals ou conversas entre o time. | Comercial, Suporte | Não diga "round-robin". |
| **Rollback** | Voltar a versão anterior. | Engenharia | Não diga "reversível"; diga "tem rollback". |
| **Rollout (progressivo, por %, por clientId)** | Liberar algo novo aos poucos. | Engenharia, Produto, IA | Não diga "ondas". |
| **RPV** | Requisição de Pequeno Valor: pagamento de condenação do poder público abaixo do teto. | Domínio jurídico, Antecipação |  |
| **Safra** | Grupo de entrada por dia, semana ou mês, comparado safra a safra. | Produto, Checkout | Não diga "coorte". |
| **Sala de guerra / war room** | Call aberta para resolver incidente. | Engenharia |  |
| **Saldo (de créditos)** | Unidades disponíveis para consumir em um produto. | Plataforma | ⚠ ≠ saldo Jusfy Pay (dinheiro). Saldo zero não tira o acesso. |
| **Saldo Jusfy Pay / saldo disponível / em liquidação** | Dinheiro do advogado no Jusfy Pay: o que já pode sacar × o que ainda vai liquidar. | Jusfy Pay | O time diz "carteira"; o dicionário evita. |
| **Sandbox** | API pública de teste, sem chave e sem cobrança. | B2B | ≠ ambientes dev/stg/prod. |
| **Saque** | Retirada manual do saldo Jusfy Pay para conta bancária externa; o Financeiro aprova. | Jusfy Pay, Financeiro | Não diga "resgate". |
| **Seccional** | OAB de um estado, citada pela UF ("PR", "MG"). | Comercial | ≠ número da OAB. |
| **Segredo de justiça** | Processo com acesso restrito às partes. | Domínio jurídico |  |
| **Self-service / sem proprietário** | Venda que entrou pelo site, sem vendedor. | Comercial |  |
| **Sistema processual (eproc, PJe, ESAJ)** | Sistema do tribunal de onde os bots capturam dados. | Domínio jurídico, JusTracker | "Sistema" sozinho confunde com os nossos. |
| **Situação de acesso** | Por que a conta passa, ou não, do paywall agora: pago, em tolerância, teste grátis, cortesia, liberação manual, bônus, contrato, sem acesso. | Plataforma | ≠ status da assinatura. |
| **SLA** | Suporte: prazo de resolução combinado com o squad (GDC: 48h). JusTracker: prazo de atualização do bot. | Suporte, JusTracker | ⚠ Diga qual. |
| **Snapshot / dump** | Cópia de dados num momento. | Engenharia, Dados | Não diga "foto". |
| **SSO / acesso único** | Login único com o sistema do parceiro ou da empresa. | Plataforma, B2B | Não diga "federação de identidade". |
| **Status da assinatura** | Ativa, atrasada, cancelamento pendente, cancelada, cortesia. | Pagamentos | ≠ situação de acesso. |
| **STGDC, STP, STJ, STPEJ, STJCC, STI, STJF** | Projetos Jira de chamados do Suporte, um por squad. | Suporte | Não é o projeto FT (engenharia). |
| **Subir** | Publicar em algum ambiente (PR, deploy, flag, LP). "Subir pra prod". | Todas | Não diga "implantar". |
| **Subusuário** | Usuário extra de uma conta; usa os créditos do titular. | Plataforma, Suporte | Grafia varia (sub-usuário, sub usuário, "sub da conta"). |
| **Sugestão (CRM)** | Próximo passo proposto pelo sistema para um cliente do advogado (S1 a S9). | Jornada | Não diga "tarefa". |
| **Sugestão de prazos** | Prazos sugeridos por IA a partir dos andamentos. | GDC, IA |  |
| **Suporte Técnico** | Time de atendimento N1 ao cliente. | Suporte | Não é TI interna nem SRE. |
| **Sustentação** | Manter o sistema depois da entrega. | Engenharia, Produto |  |
| **Sync (OAB)** | Importação dos advogados da seccional para o backoffice OAB. | Comercial | ⚠ Em engenharia, sync = sincronização ou reunião. |
| **Task / tarefa** | Item de trabalho no Jira; "puxar uma task". | Engenharia, Suporte |  |
| **Taxa (Jusfy Pay)** | Percentual por meio de pagamento, parcelas e prazo de recebimento. | Jusfy Pay |  |
| **Tenant** | Cadastro de uma organização ou parceiro; termo de engenharia. | Plataforma, B2B | Fora da engenharia diga organização ou parceiro. ≠ tenant Microsoft. |
| **Termos de Uso / Termo de Aceite / Política de Privacidade** | Documentos legais públicos, publicados pelo Jurídico no admin. | Jurídico interno | Não diga "T&C" ou "EULA". |
| **Teste A/B / split URL** | Duas versões no ar medindo conversão (VWO). | Marketing, Produto | ⚠ "Teste" também é teste grátis. |
| **Teste grátis / trial / 7 dias grátis** | Período de entrada antes da cobrança cheia. | Pagamentos, Produto, Marketing | ≠ Degustação (paga); ≠ teste A/B. |
| **Ticket** | Conversa no Help Desk do HubSpot; às vezes card do Jira. | Suporte | Para card de tech, diga "chamado". |
| **Tipo de concessão** | Gratuito, Bônus, Comprado, De assinatura; define acesso e ordem de consumo. | Plataforma |  |
| **Tipo de negócio** | Categoria do deal: Reativação, Upgrade para Black, Novo Cliente, Plano Personalizado, IA WhatsApp… | Comercial, Suporte |  |
| **Titular** | Usuário dono da conta Jusfy. | Plataforma, Suporte | ⚠ Na LGPD, dono dos dados; no KYC, titular da conta bancária. |
| **Tolerância** | Prazo, depois de uma cobrança falhar, em que a conta mantém acesso. | Plataforma, Pagamentos | ≠ liberação manual. |
| **TPV** | Volume total pago no dia ou no mês. | Financeiro, Jusfy Pay | Não diga "GMV". |
| **TR (Thomson Reuters)** | Primeiro parceiro B2B2B do white label. | B2B |  |
| **Transação** | Tentativa de pagamento no gateway, com resultado. | Pagamentos |  |
| **Tribunal** | Órgão do Judiciário (TJ, TRT, TRF…), cada um com sistema próprio. | Domínio jurídico |  |
| **Troca de plano** | Recria os blocos com os limites do novo plano; descarta o saldo restante. | Plataforma, Pagamentos |  |
| **Ultimate** | Plano B2C intermediário e recomendado. | Pagamentos, Comercial |  |
| **Upgrade / up-sell** | Subir de plano ou comprar mais; "Upgrade primeiro" é o padrão do checkout interno. | Comercial, Produto, CS |  |
| **Usuário** | Pessoa que faz login; pertence a uma conta. | Plataforma | ⚠ ≠ cliente (conta). Diga qual ID: client ID ou user ID. |
| **Usuários engajados com 1+ processos** | Objetivo do GDC: usuário com ao menos um processo monitorado. | GDC, Produto | ≠ base ativa. |
| **Vazamento de acesso** | Conta que passa do paywall sem concessão válida ou sem motivo rastreável; meta zero. | Plataforma |  |
| **Verba / investimento** | Valor mensal de mídia no Jusfy Ads. | Marketing | Não diga "orçamento de mídia". |
| **Vigência** | Período em que a assinatura dá direito de acesso; cancelada segue vigente até o fim do ciclo pago. | Pagamentos |  |
| **Vínculo processo × cliente** | Ligação de um processo a um cliente do advogado no CRM. | GDC, Jornada |  |
| **Virada** | Troca do sistema antigo pelo novo ("virada do GDC"). | Engenharia, Produto | Não diga "go-live" ou "cutover". |
| **Weekly** | Reunião semanal (dos TLs, de produto, da área). | Todas |  |
| **Whitelabel / white label** | Produto Jusfy com a marca de outra empresa; use o nome do projeto (Whitelabel Geral Jusfy, Integração Calculadoras HQ, Automação Jurídica End-to-End). | B2B |  |
