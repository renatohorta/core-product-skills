# Armadilhas: termos com mais de um sentido

Termos que mudam de sentido entre áreas da Jusfy. Quando usar um deles, escreva a forma qualificada da última coluna.
Quando há mais de dois sentidos, os extras vão na coluna B, separados por ";". Fonte: Slack (ago–nov/2026) e dicionário de linguagem ubíqua v0.5.

| Termo | Sentido A (área) | Sentido B (área) | Como desambiguar |
|---|---|---|---|
| **antecipação** | Antecipação de recebíveis: advogado recebe antes da liquidação, com taxa (Jusfy Pay) | Antecipação de Processos: a Jusfy compra o crédito judicial, RPV ou precatório (Antecipação); "antecipar tasks" (fala casual) | "antecipação de recebíveis" ou "Antecipação de Processos". Nunca "antecipação" sozinho em texto entre áreas |
| **app** | App mobile da Jusfy, em Flutter (App) | app.jusfy.com.br, a plataforma web (Produto) | "App da Jusfy" (mobile) × "plataforma" (web) |
| **assinatura** | Contrato recorrente do advogado com um plano (Pagamentos) | Assinatura do cliente do advogado (Jusfy Pay); assinatura eletrônica de documento (JusSign, Jornada) | "assinatura" só para Pagamentos; "assinatura do cliente do advogado"; "assinatura eletrônica" |
| **ativo** | Assinatura ativa (Pagamentos) | Conta em uso nos últimos 14 dias (Plataforma/Produto); com acesso (situação de acesso); etapa "Ativo" do cliente do advogado (Jornada) | "assinatura ativa", "pagante", "conta em uso", "com acesso" |
| **backoffice / admin** | Backoffice Jusfy, admin.jusfy.com.br (Plataforma, Suporte) | Painel do parceiro b2b-admin (B2B); backoffice OAB (Comercial); painel admin fintech (Jusfy Pay); backoffice do JusTracker | Diga o nome do painel. Nunca "admin" sozinho |
| **base ativa** | Contas assinantes com acesso hoje; OKR da empresa (Produto) | Lista de contatos assinantes no HubSpot (Marketing) | Em métrica, "base ativa (contas)"; em disparo, "lista de assinantes no HubSpot" |
| **bloqueio** | Bloqueio de usuário: impede o login (Plataforma) | Bloqueio de saldo de parceiro (B2B); bloqueio de conta por fraude (Jusfy Pay); blocker de tarefa (Engenharia) | "bloqueio de usuário", "bloqueio de saldo", "bloqueio de conta", "blocker" |
| **campanha** | Mídia paga da Jusfy (Marketing) | Oferta com cupom e prazo (Marketing/Pagamentos); campanha Google do advogado (Jusfy Ads); campanha interna (Indica Jusfy, Pessoas) | "campanha de mídia", "oferta", "campanha do cliente no Jusfy Ads" |
| **card** | Item no Jira (Engenharia, Produto) | Elemento de tela (Produto/Design) | "card no Jira" × "card na tela" |
| **carteira** | Onde fica o saldo de créditos: conta, organização ou cliente do parceiro (Plataforma, B2B) | Dinheiro do advogado no Jusfy Pay (Jusfy Pay); carteira de processos, com valor e Jurimetria (GDC) | "carteira de créditos", "saldo Jusfy Pay", "carteira de processos" |
| **chave** | Chave de API do cliente da API (B2B) | Chave Pix (Jusfy Pay); chave do Jira (FT-123); "virar a chave" = virada (Engenharia) | Nunca use "chave" para feature flag. Diga "chave de API", "chave Pix", "flag" |
| **checkpoint** | Status curto de projeto (Engenharia, B2B) | Ciclo trimestral líder × liderado, com PDI (Pessoas) | "checkpoint do projeto" × "Checkpoint de Pessoas" |
| **cliente** | Advogado ou escritório que assina a Jusfy (Suporte, Comercial) | Cliente do advogado (Jornada, Jusfy Pay); organização, parceiro, cliente do parceiro, cliente da API (B2B) | Nunca sozinho em texto entre áreas: conta, organização, parceiro, cliente do parceiro, cliente da API, cliente do advogado, lead |
| **cobrança** | A Jusfy cobra o advogado pela assinatura (Pagamentos) | O advogado cobra o cliente dele (Jusfy Pay) | "cobrança da assinatura" × "cobrança do Jusfy Pay" / "link de pagamento" |
| **comissão** | Valor pago à seccional por advogado ativo (Comercial/OAB) | Valor pago ao afiliado por venda (Marketing) | "comissão da seccional" × "comissão do afiliado" |
| **conta** | Conta Jusfy: usuários, créditos, assinatura (Plataforma) | Conta digital Jusfy Pay na Celcoin (Jusfy Pay); conta bancária externa do saque; "contas" como métrica de cadastro (Produto) | "conta" só para a Conta Jusfy; "conta Jusfy Pay"; "conta bancária" |
| **contato** | Telefone ou e-mail de um cliente do advogado (Jornada) | Clique no WhatsApp do advogado numa campanha (Jusfy Ads); objeto Contato do HubSpot (Comercial) | "contato do cliente", "contato gerado pela campanha", "contato no HubSpot" |
| **conversão** | Checkout: quem tentou pagar ÷ quem abriu (Checkout) | Contato gerado pela campanha (Jusfy Ads); lead que virou venda (Comercial); trial → pago (Produto) | Diga o numerador e o denominador: "conversão trial → pago" |
| **cortesia / bônus / liberação** | Cortesia: assinatura sem pagamento, com prazo (Pagamentos) | Bônus: concessão de créditos com acesso (Plataforma); liberação manual: acesso dado no backoffice (Plataforma, Financeiro) | Diga qual: "cortesia de 30 dias", "crédito bônus", "liberação manual até DD/MM" |
| **crédito** | Unidade para usar um produto (Plataforma) | Crédito judicial: RPV, precatório, honorários (Antecipação); verba de anúncios (Marketing); dinheiro no Jusfy Pay | "créditos" só para unidades; "crédito judicial" para Antecipação |
| **CRM** | HubSpot, CRM de vendas e marketing (Comercial) | Clientes / Área do Cliente, onde o advogado gere os clientes dele (Jornada) | "HubSpot" × "CRM de clientes" |
| **dashboard / dash / painel** | Tela inicial da plataforma (Produto) | Dash no Metabase (Dados); Dash B2B / painel da organização (GDC, B2B); dash da Pagar.me (Financeiro) | "Dashboard da plataforma", "dash no Metabase", "Dash B2B" |
| **discovery** | Fase de investigação de produto, 🔵 no farol (Produto) | Captura de mar aberto do JusTracker ⚑ (JusTracker) | "discovery de produto" × "captura de mar aberto" |
| **distribuição** | Captura de processos recém-distribuídos para uma OAB (JusTracker) | Envio do processo a uma vara (Domínio jurídico); roleta de deals (Comercial) | "captura de distribuição"; para deals, "roleta" |
| **DJE** | Diário de Justiça Eletrônico de um tribunal (Domínio jurídico) | Domicílio Judicial Eletrônico do CNJ (B2B, Domínio jurídico) | Escreva "diário" ou "Domicílio" por extenso |
| **esteira** | Pipeline de CI/CD (Engenharia) | Fila de demandas do squad, "voltar pra esteira" (Produto, Suporte); pipeline de dados do lawsuit (GDC); esteira de pagamento da cessão (Antecipação) | "esteira de CI/CD", "fila do squad", "pipeline de dados" |
| **estorno** | Devolver pagamento ao pagador (Financeiro, Jusfy Pay) | Estorno de consumo de créditos (Plataforma); estorno de pedido do parceiro (B2B) | "reembolso", "estorno de consumo", "estorno de pedido". ≠ chargeback |
| **farol** | Status 🟢🟡🔴 da iniciativa (Produto, Engenharia) | Farol de preenchimento do eNPS (Pessoas) | "farol das iniciativas" × "% de respostas do eNPS" |
| **Financeiro** | Time Financeiro interno (Financeiro) | Aba Financeiro do Novo GDC (valor da carteira, GDC); aba Financeiro da ficha do cliente (Jornada) | "time Financeiro", "aba Financeiro do GDC", "aba Financeiro da ficha" |
| **gate** | Gate de eval na PR (IA) | "Gate de advogado" (Jornada); em plano, "portão" (tradução que ninguém usa) | Em plano: "bloqueia / não bloqueia", "ponto de corte" |
| **homologação** | Tarefa de teste de ponta a ponta antes da virada (Engenharia) | Juiz aprova um acordo (Domínio jurídico); ambiente HML (não existe; é stg) | "testes de ponta a ponta"; ambiente é "stg" |
| **IA do whats** | IA WhatsApp / JusZap: add-on que atende os clientes do advogado (Inovação) | IA da Central de Atendimento da própria Jusfy (Suporte); JusHelp, bot que gera oportunidades (Jornada) | "IA WhatsApp (add-on)", "IA da Central de Atendimento", "JusHelp" |
| **jornada** | Squad Jornada (Jornada) | Lifecycle do HubSpot que dispara réguas (Marketing); palavra de enfeite ("jornada do cliente") | "squad Jornada", "lifecycle no HubSpot"; no resto, corte |
| **JusChat** | Backend do JusGPT legado (IA) | Chat de qualificação de leads do JusMatch (Jornada) | "JusGPT legado" × "chat de qualificação do JusMatch" |
| **Jurídico** | Jurídico interno da empresa (Jurídico interno) | Departamento jurídico de empresa cliente B2B (Comercial) | "Jurídico da Jusfy" × "departamento jurídico do cliente" |
| **lead** | Possível cliente da Jusfy, no HubSpot (Comercial, Marketing) | Possível cliente do advogado no JusMatch ou no Jusfy Ads (Jornada) | Diga qual: "lead do JusMatch" (o time usa assim: "card do lead", "desbloquear lead") ou "lead do comercial / HubSpot" |
| **monitoramento** | Acompanhar processos e trazer andamentos (JusTracker, GDC, Comercial) | Alertas e métricas de infra (Engenharia) | "monitoramento de processos" × "alerta no Grafana" |
| **motor** | Motor de prazos (GDC) | Motor novo de IA, Strands (IA); motor de engajamento (Jornada) | Sempre com o complemento |
| **NF / nota fiscal** | NFS-e que a Jusfy emite ao cliente após o pagamento (Financeiro, Pagamentos) | NF mensal que o colaborador PJ manda (Financeiro, Pessoas) | "NF ao cliente" × "NF do colaborador" |
| **OAB** | Número de inscrição do advogado, base do monitoramento (GDC, JusTracker) | Entidade ou seccional parceira (Comercial); Benefício OAB, anuidade paga pelo Jusfy Pay | "número da OAB", "seccional (PR)", "Benefício OAB" |
| **Operações / ops** | Diretoria de CS, Suporte e Gestão de Clientes (Suporte) | Infra e SRE (Engenharia) | "Diretoria de Operações" × "SRE / infra" |
| **organização / tenant** | Organização: cliente B2B com contrato (Plataforma, B2B) | Tenant: cadastro de organização ou parceiro (Engenharia); tenant Microsoft do login corporativo; "escritório" para a TR (Produto) | Fora da engenharia: "organização" ou "parceiro". Em texto misto: "cliente da TR (tenant)" |
| **parceiro** | Empresa que revende a Jusfy com a marca dela, B2B2B (Plataforma, B2B) | OAB/CAA (Comercial); afiliado ou influenciador (Marketing); fornecedor como Celcoin | "parceiro" só para B2B2B; "seccional", "afiliado", "fornecedor" |
| **plano** | Oferta B2C que o advogado assina: Core, Ultimate, Black (Pagamentos) | Plano personalizado (CS); P1–P7 da TR (B2B); pacote de produtos do tenant (B2B); planos exclusivos OAB | "plano" (B2C: Core, Ultimate, Black) × "plano B2B" (P1–P7 da TR, plano padrão ou customizado do tenant) × "contrato" |
| **proposta** | Oferta ao credor após análise do crédito (Antecipação) | Proposta de honorários do advogado ao cliente (Jornada) | "proposta de antecipação" × "proposta de honorários" |
| **publicação** | Ato publicado em diário oficial (Domínio jurídico, JusTracker) | Deploy de uma versão (fala do JusTracker) | Para deploy, "subir"; "publicação" só para diário |
| **régua** | Régua de cobrança, D-3 a C+22 (Pagamentos, Jusfy Pay) | Régua de e-mail ou onboarding (Marketing); régua de testes da qualificação de leads (Jornada) | Sempre com complemento. Para regras de risco, "regras" ou "catálogo de regras" |
| **reembolso** | Devolução de dinheiro de um pagamento (Pagamentos) | Despesa do colaborador lançada no VExpenses (Financeiro) | "reembolso ao cliente" × "reembolso de despesa" |
| **repasse** | Passar uma frente para outra squad, com documento (Produto) | Valor repassado ao parceiro no relatório mensal (B2B) | "repasse da frente" × "repasse financeiro" |
| **réplica** | Réplica do banco de leitura (Engenharia) | Réplicas de pod (Engenharia); peça processual do autor (Domínio jurídico) | "réplica do banco", "nº de pods", "réplica (peça)" |
| **saldo** | Unidades de crédito disponíveis (Plataforma) | Dinheiro recebido no Jusfy Pay (Jusfy Pay) | "saldo de créditos" × "saldo Jusfy Pay" |
| **SLA** | Prazo de resolução do chamado (Suporte) | Prazo de atualização do bot de captura (JusTracker) | "SLA do chamado" × "SLA de captura" |
| **sync** | Importação dos advogados da seccional (Comercial/OAB) | Sincronização de dados (Engenharia); reunião de alinhamento (Produto) | Diga o que sincroniza ou "reunião" |
| **teste** | Teste A/B (Marketing, Produto) | Teste grátis / trial (Pagamentos); teste de software (Engenharia) | "teste A/B", "teste grátis", "testes de ponta a ponta" |
| **ticket** | Conversa no Help Desk do HubSpot (Suporte) | Card do Jira (Engenharia) | Para Jira, "chamado" ou "card" |
| **titular** | Dono da conta Jusfy, × subusuário (Plataforma) | Titular dos dados na LGPD (Jurídico); titular da conta bancária no KYC (Jusfy Pay) | "titular da conta", "titular dos dados", "titular no KYC" |
| **usuário** | Pessoa que faz login (Plataforma) | Merchant do Jusfy Pay, para Suporte e Financeiro; "usuário" como métrica de tela (Produto) | Diga qual ID: user ID ou client ID |
