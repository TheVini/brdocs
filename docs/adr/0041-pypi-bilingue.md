# 0041. Página do PyPI em português e inglês

- **Status:** Aceito
- **Data:** 2026-12-18

## Contexto

O Vinicius pediu (2026-12-18) a documentação do PyPI também em inglês. A página
do PyPI vem do `PYPI.md` (`readme` no `pyproject.toml`) e o PyPI mostra **um
único** texto por versão, sem seletor de idioma. O ADR 0040, item 3, deixou o
`PYPI.md` fora da tradução e pediu um ADR novo para isso. A regra de docs em
português (`CLAUDE.md`, ADR 0026) pede uma segunda exceção (regra de trabalho 1).

Conferido contra `docs/arquitetura.md` e `VERSIONAMENTO.md`: o `PYPI.md` é só
metadado do pacote, sem mudança de API, comportamento ou complexidade.

## Decisão

1. O `PYPI.md` passa a ter **duas partes na mesma página**: o texto em português,
   como estava, e, depois dele, uma seção `# pybrdocs (English)` com a tradução.
   Nada do português foi removido; o trecho "Command line (English)", que já
   existia, foi movido para a seção em inglês.
2. Os dois lados se ligam no topo de cada parte por âncora. As âncoras dependem
   de o PyPI gerar ids nos títulos; **não foi conferido** (só se vê numa versão
   publicada). Se não funcionarem, o aviso no topo continua dizendo que o inglês
   está no fim da página.
3. O **português é a referência**; os exemplos de código são iguais nos dois.
4. Mudou o `PYPI.md`? Atualize as duas partes no mesmo PR. O
   `tests/test_packaging.py` confere que as duas partes existem e que os blocos
   `python` são idênticos.
5. O resto da documentação (guia, ADRs, docstrings, `docs/`, `CHANGELOG.md`,
   site) **continua só em português**; os links da parte em inglês avisam isso.
6. Segue valendo o ADR 0040 em tudo o mais; só o item 3 dele fica substituído.

## Consequências

- Quem não lê português entende o pacote já na página do PyPI.
- A página fica mais longa e a tradução pode ficar para trás; o teste do item 4
  cobre só os blocos de código.
- A mudança só aparece no PyPI na **próxima versão publicada**; a página de uma
  versão já publicada não muda.
- Sem impacto em API, versão nem complexidade (ADR 0010).
