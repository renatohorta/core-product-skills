# Rubrica — seis dimensões, notas de 1 a 5

Toda nota tem evidência linkada (PR, linha ou comentário). Sem dado: "sem evidência suficiente", nunca uma nota inventada. Nota só com 5 ou mais PRs com merge na janela.

| Dimensão | Peso | Automático (v1) | Leitura profunda |
|---|---|---|---|
| Correção | 25% | reverts, bugs apontados, correções às pressas | achados confirmados limitam a nota (crítico 2, alto 3, médio 4); veredito `reprovado` limita a 3 |
| Testes que valem | 20% | PRs de código com teste (teto 4) | quanto dos testes falharia sem a mudança; regressão de bug |
| Escopo e clareza | 15% | mediana de linhas (sem lockfiles e migrações) e descrição com card | achados de escopo limitam |
| Revisão e colaboração | 15% | threads resolvidas (precisa de 3 ou mais) | achados limitam |
| Segurança de operação | 15% | nenhum | migração segura, controle, modo de teste, plano de volta |
| Disciplina e regras | 10% | nenhum | base 5 (4 com menos de 3 PRs lidos); achado crítico 1, alto 2, médio 3, baixo 4 |

## Âncoras

**Correção.** Incidentes = PRs revertidos ou com bug apontado. 0 incidentes: 5 (4 se mais de 15% dos PRs tiveram correção às pressas). 1: 3. 2: 2. 3 ou mais: 1.

**Testes (automático).** Parcela dos PRs de código com arquivo de teste: 90% ou mais 4; 70% 3; 50% 2; menos 1. Presença de teste não prova que ele funciona, por isso o teto é 4. Pela leitura: parcela dos PRs cujo teste falharia sem a mudança (`sim` conta 1, `incerto` 0,5, `nao` 0; sem teste ou regressão de bug `nao` conta 0): 90% 5; 70% 4; 50% 3; 25% 2; menos 1.

**Escopo.** Média arredondada de duas notas. Tamanho (mediana): até 200 linhas 5; 400 4; 800 3; 1500 2; acima 1. Descrição com card ligado (80 caracteres ou mais): 90% 5; 70% 4; 50% 3; 30% 2; menos 1.

**Revisão.** Threads resolvidas: 90% 5; 75% 4; 50% 3; 25% 2; menos 1.

**Segurança de operação.** Parcela de `sim` entre os itens aplicáveis (n/a fica de fora), mesma escala de 90/70/50/25. Nenhum item aplicável: sem evidência.

## Contexto (sem nota)

Volume, tempo até o merge, PRs abertos há mais de 14 dias, mistura de tipos, coautoria de IA, revisões feitas em PRs de outros, CI verde na 1ª execução. O autor humano responde pelo que entra; a coautoria de IA não muda a nota.
