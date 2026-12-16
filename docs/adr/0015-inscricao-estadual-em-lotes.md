# 0015. Inscrição estadual: UFs novas entram em lotes, com mais de um tamanho e prefixo

- **Status:** Aceito
- **Data:** 2026-12-16
- **Complementa:** [ADR 0014](0014-inscricao-estadual-por-uf.md), só no item
  "Cada UF nova entra em PR próprio". O resto do ADR 0014 continua valendo.

## Contexto

O ADR 0014 previa um PR por UF nova. Faltam 22 UFs, e 22 PRs pequenos
custariam mais revisão do que ajudam, porque as regras de cada UF são
independentes e curtas. Algumas UFs também não cabem no modelo inicial de "um
tamanho por UF": a BA aceita 8 ou 9 dígitos, PE aceita o e-Fisco (9) e o
formato antigo CACEPE (14), e GO só aceita certos prefixos. Em 2026-12-16 o
Vinicius escolheu entregar as UFs em lotes.

## Decisão

- As UFs novas entram em **lotes de 4 a 6 UFs por PR**, as maiores primeiro.
  Cada PR lista, por UF, a fonte oficial e as lacunas (o que veio de outra
  fonte ou foi só conferido contra outra biblioteca). Cada lote continua sendo
  uma versão minor: só cresce `SUPPORTED_UFS`.
- Uma UF pode aceitar **mais de um tamanho** quando o roteiro oficial aceita.
  `format` usa a máscara do tamanho recebido; `generate` gera só no formato
  atual (o primeiro da tabela do módulo), sem parâmetro novo.
- Quando o roteiro exige um **prefixo** (como GO), `is_valid` o confere, e
  `validate` lança `InvalidFormat` para prefixo errado. `format` só confere a
  quantidade de dígitos, como já fazia com os DVs.
- Quando duas fontes oficiais divergem (o Sintegra e a secretaria da UF),
  vale a união do que as duas aceitam, sinalizada no código e no site: recusar
  uma inscrição real é pior do que aceitar uma faixa a mais, porque o módulo
  não diz se a inscrição existe.

## Consequências

- Menos PRs para revisar, cada um um pouco maior; um erro numa UF atrasa o
  lote inteiro.
- A mensagem de tamanho errado lista os tamanhos aceitos ("8 ou 9 dígitos").
- Aceitar a união de duas fontes pode deixar passar um número numa faixa que
  uma delas já não usa; a lacuna fica documentada por UF.
