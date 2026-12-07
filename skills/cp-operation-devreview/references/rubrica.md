# Rubrica v2: taxas, volume e escala contínua

Notas de 1 a 5 em escala contínua (uma casa decimal na tela). Toda nota tem evidência linkada. Sem dado: "sem evidência suficiente", nunca uma nota inventada. Nota só com 5 ou mais PRs com merge na janela.

## Princípios

1. **Taxa, não contagem.** O que conta é a proporção por PR. Três incidentes em 679 PRs (0,44%) são melhores que dois em 54 (3,7%). Quem entrega mais não é punido por isso.
2. **Peso pelo volume.** Cada taxa é puxada para a média da organização com o peso de K PRs: `taxa = (ocorrências + K × média_org) / (PRs + K)`. Com poucos PRs a nota fica perto da média (poucos PRs sem incidente não valem 5); com muitos, vale a taxa do próprio dev. O volume aparece como "confiança" (menos de 15 PRs baixa, até 99 média, 100 ou mais alta) e como "PRs sem incidente".
3. **Escala contínua.** Interpolação linear entre os pontos de ancoragem, sem degraus, para que 97% e 82% de teste não virem a mesma nota.
4. **A média da organização é calculada na própria janela** e impressa no `metodo.md`.

| Dimensão | Peso | K | Como é calculada |
|---|---|---|---|
| Correção | 25 | incidentes 100, às pressas 50 | 70% taxa de incidentes (reverts + BUGs que citam o PR) e 30% taxa de correções às pressas |
| Testes que valem | 20 | 10 PRs de código | parcela de PRs de código com teste; 1 + 3 × parcela (teto 4: 5 só com a leitura profunda) |
| Escopo e clareza | 15 | 10 PRs | 40% tamanho (mediana de linhas) e 60% descrição com card; sem arredondar |
| Revisão e colaboração | 0 | | fora da nota: a revisão é cada vez mais automática (bots). Threads resolvidas e revisões feitas em PRs de outros aparecem só como contexto |
| Segurança de operação | 15 | | só com a leitura profunda |
| Disciplina e regras | 10 | | só com a leitura profunda |

A nota geral é a média ponderada das dimensões que têm nota (pesos renormalizados) e informa quanto dos pesos cobre.

## Pontos de ancoragem

- **Incidentes por PR:** 0,2% → 5 · 0,5% → 4 · 1% → 3 · 2% → 2 · 4% ou mais → 1.
- **Correções às pressas por PR:** 3% → 5 · 6% → 4 · 10% → 3 · 15% → 2 · 25% ou mais → 1.
- **Mediana de linhas (sem lockfiles nem migrações):** 150 → 5 · 300 → 4 · 600 → 3 · 1200 → 2 · 2500 ou mais → 1.
- **Descrição:** 1 + 4 × parcela de PRs com 80 caracteres ou mais e card ligado.

## Leitura profunda (sem tetos)

Quem foi lido deixa de ter teto. Cada dimensão passa a depender do que a leitura encontrou, como taxa por PR lido, nunca como "pior achado":

- **Peso do achado confirmado:** crítico 2, alto 1, médio 0,25, baixo 0,05. Achado alto ou crítico só conta se o segundo passe o confirmou; refutado sai e plausível aparece como "a confirmar" sem custo. Contestação aceita remove o achado.
- **Achados por PR lido** (soma dos pesos ÷ PRs lidos) viram nota por interpolação: 0 → 5 · 0,1 → 4,3 · 0,25 → 3,5 · 0,5 → 2,5 · 1 → 1,5 · 2 ou mais → 1. O mesmo achado pesa menos numa amostra maior.
- **Correção e Escopo:** a nota automática menos 80% da distância entre 5 e a nota da leitura. A leitura só desconta: "nenhum achado" não sobe a nota, porque ela não mede o que a parte automática mede (taxas de incidente, descrições). Veredito `reprovado` soma 1 aos achados de Correção.
- **Disciplina:** só a nota da leitura (achados de disciplina por PR lido).
- **Testes:** substitui a automática pela parcela dos PRs com teste aplicável cujo teste falharia sem a mudança (`sim` 1, `incerto` 0,5, `nao` 0; sem teste ou regressão de bug `nao` conta 0): 0 → 1 · 25% → 2 · 50% → 3 · 70% → 4 · 90% ou mais → 5. PR em que teste não se aplica (CI, Dockerfile, documentos) responde `n/a` e fica fora da conta.
- **Segurança de operação:** parcela de proteções presentes entre os itens aplicáveis, com a mesma escala. Nenhum item aplicável: sem evidência.
- **Amostra:** 8 PRs por dev com menos de 100 PRs com merge, 12 até 299, 20 a partir de 300. PRs com revert ou bug vêm primeiro, depois os com correção às pressas, no máximo o tamanho da amostra. De cada PR se leem os arquivos de produção com mais linhas alteradas até cobrir 60% delas (no máximo 5) mais até 3 testes tocados; documentos, lockfiles, gerados, migrações e JSON ficam de fora (`--diff`).
- **Contas com cara de automação** (4 ou mais PRs por dia, ou merge em minutos com 100 ou mais PRs) são listadas no pacote e podem sair da leitura com `--excluir-leitura`; continuam nas métricas.

A confiança de cada nota é a média da confiança que o leitor declarou.

## Nota mês a mês

A nota do mês e a acumulada usam as mesmas dimensões e pesos da nota geral, para que as três sejam comparáveis. Correção e Escopo são calculados com os PRs do mês (ou acumulados) e levam o mesmo desconto da leitura profunda do período. Testes, Operação e Disciplina são os do período inteiro, porque um mês tem poucos PRs lidos. Sem leitura profunda, o mês só tem as dimensões automáticas (e Testes fica no teto 4). Abaixo de 5 PRs com merge não há nota. A nota acumulada do último mês é igual à nota geral.

## Contexto (sem nota)

Volume, PRs sem incidente, confiança pelo volume, tempo até o merge, PRs abertos há mais de 14 dias, mistura de tipos, coautoria de IA, threads resolvidas, revisões feitas em PRs de outros, CI verde na 1ª execução. O autor humano responde pelo que entra; a coautoria de IA não muda a nota.

## Limites conhecidos

A correção às pressas é aproximada por arquivos e favorece quem não toca em arquivos quentes; o "bug apontado" só existe em repositórios com `.context/kanban`. Os dois pesam menos que o resto justamente por isso (30% e uma taxa com peso pelo volume).
