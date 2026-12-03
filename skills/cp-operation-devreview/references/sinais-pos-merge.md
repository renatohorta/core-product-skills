# Sinais depois do merge

Todos são atribuídos ao autor do PR que quebrou, nunca ao de quem corrigiu.

| Sinal | Como é detectado | Limite |
|---|---|---|
| Revert | PR com título `Revert "<título>"` cujo alvo é o PR do mesmo repositório com esse título (o mais recente antes do revert); ou commit com `This reverts commit <sha>` de um commit do PR; em até 30 dias | títulos repetidos: vale o último merge antes do revert |
| Correção às pressas | outro PR do repositório, criado em até 7 dias após o merge, com `fix`, `hotfix` ou `BUG-NNN` no título, que mexe em mais de 50% dos mesmos arquivos do PR original | aproxima por arquivos, não por linhas; lockfiles e migrações automáticas ficam de fora |
| Bug apontado | card `BUG-NNN` em `.context/kanban/**` do repositório cujo `## Root cause` cita `#N`, `/pull/N` ou o sha de um commit do PR | só repositórios com `.context/kanban`; citar arquivo e função não é lido |
| CI na 1ª execução | `statusCheckRollup` do primeiro commit: SUCCESS é verde, FAILURE ou ERROR é vermelho, o resto é desconhecido | repositórios sem CI visível aparecem em `organizacao.md` |
| Coautoria de IA | trailer `Co-Authored-By` com Claude, Copilot, Cursor, GPT, Gemini ou Codex | só contexto, não muda a nota |

Não há `git blame` na coleta; a conferência de código antigo é do revisor na leitura profunda. Merges com bypass da proteção da branch não aparecem na API usada.
