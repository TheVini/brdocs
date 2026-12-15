# 0007. `generate` com `random` e `rng` injetável

- **Status:** Aceito
- **Data:** 2026-12-15

## Contexto

`generate` serve para dados de teste. Testes precisam ser reproduzíveis, e
números de teste não precisam ser imprevisíveis.

## Decisão

`generate` usa o módulo `random` e aceita `rng: random.Random | None`. Com a
mesma semente, a saída é a mesma em todas as versões de Python suportadas; ela
faz parte do contrato (ver `VERSIONAMENTO.md`).

## Consequências

Não é criptograficamente seguro, e isso está documentado. Mudar o algoritmo
de geração passa a ser mudança incompatível.
