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

## Leitura profunda

Os vereditos substituem Testes pela parcela de testes que falhariam sem a mudança (90% 5, 70% 4, 50% 3, 25% 2, abaixo 1), dão nota a Segurança de operação (parcela de proteções presentes) e a Disciplina (base 5, ou 4 com menos de 3 PRs lidos, limitada pelo pior achado), e limitam Correção, Testes e Escopo pelo pior achado confirmado (crítico 2, alto 3, médio 4). Veredito `reprovado` limita Correção a 3.

## Contexto (sem nota)

Volume, PRs sem incidente, confiança pelo volume, tempo até o merge, PRs abertos há mais de 14 dias, mistura de tipos, coautoria de IA, threads resolvidas, revisões feitas em PRs de outros, CI verde na 1ª execução. O autor humano responde pelo que entra; a coautoria de IA não muda a nota.

## Limites conhecidos

A correção às pressas é aproximada por arquivos e favorece quem não toca em arquivos quentes; o "bug apontado" só existe em repositórios com `.context/kanban`. Os dois pesam menos que o resto justamente por isso (30% e uma taxa com peso pelo volume).
