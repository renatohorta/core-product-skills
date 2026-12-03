# Prompt do verificador (segundo passe adversarial)

Para cada achado `critico` ou `alto`, outro passe tenta refutá-lo. Leia o código de verdade, não o resumo do revisor.

1. O trecho citado existe como descrito, na linha dita, no estado do merge?
2. O caminho que causa o problema é alcançável? Há validação, filtro, transação ou flag em outra camada que o impede?
3. Há teste que já cobre o caso, ou o ambiente (permissão, tabela pequena) torna o efeito irrelevante?
4. A linha foi alterada pelo PR, ou é código antigo que o PR só tocou?

Resultado em `verificacao`:

- `confirmado`: você tentou refutar e não conseguiu; descreva o caminho completo na evidência.
- `refutado`: encontrou o motivo pelo qual não procede; o achado sai do relatório.
- `plausivel`: não conseguiu confirmar nem refutar; aparece como "a confirmar" e não conta na nota.

Um achado sem verificação é recusado pelo `--record`.
