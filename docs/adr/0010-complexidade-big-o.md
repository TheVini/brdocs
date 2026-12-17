# 0010. Documentar a complexidade (Big O) de todo código

- **Status:** Aceito
- **Data:** 2026-12-16

## Contexto

O autor pediu que todo desenvolvimento, inclusive o gerado por IA, passe por
uma análise de complexidade algorítmica com notação Big O. O `pybrdocs` valida
entradas vindas de formulários, então um laço ou uma regex que cresça mais que
o necessário vira vetor de negação de serviço (ver ADR 0008, em que uma entrada
de 100 MB levava cerca de 1 s).

A revisão do código existente mostrou que toda a API pública é O(1), porque o
tamanho da entrada é limitado a 64 caracteres antes de qualquer varredura. O
`generate` é O(1) esperado, com repetição só quando a base sai com todos os
caracteres iguais.

## Decisão

- Toda função nova ou alterada, pública ou interna, documenta tempo e espaço no
  pior caso (e o esperado, quando há sorteio) numa seção `Note:` da docstring,
  dizendo o que é n e o que o limita.
- Quem gera ou altera código revisa a análise existente e evita complexidade
  quadrática ou pior sem justificativa, preferindo o algoritmo mais simples.
- Mudança que piore a ordem de complexidade, ou que remova o limite de entrada
  do ADR 0008, exige um ADR novo.
- `tests/test_complexity.py` prova a ordem de execução (recusa antecipada) sem
  medir tempo, que é instável em CI.

## Consequências

- A docstring ganha mais algumas linhas por função, e a análise precisa ser
  atualizada junto com o código.
- Sem custo em tempo de execução nem dependências.
- Revisões e IAs passam a ter um critério objetivo para recusar laços ou regex
  que cresçam com a entrada.
