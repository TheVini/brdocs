# 0001. Registrar decisões em ADRs

- **Status:** Aceito
- **Data:** 2026-12-15

## Contexto

As decisões do projeto estavam num arquivo local fora do git, invisível para
quem contribui. Sem saber o porquê de uma escolha, contribuidores refazem
discussões ou desfazem decisões sem querer.

## Decisão

Toda decisão que afete a API, o escopo ou a forma de testar vira um ADR curto
em `docs/adr/`, versionado junto com o código.

## Consequências

Mais um arquivo por decisão importante. Em troca, o histórico do raciocínio
fica público e revisável em pull request.
