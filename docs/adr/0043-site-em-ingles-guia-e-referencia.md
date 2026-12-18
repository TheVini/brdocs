# 0043. Site: guia e referência em inglês

- **Status:** Aceito
- **Data:** 2026-12-18

## Contexto

O Vinicius pediu (2026-12-18) o site (`thevini.github.io/pybrdocs`) também em
inglês e, perguntado, escolheu traduzir **só o guia e a referência**. O ADR 0040
(item 3, mantido pelo 0041) deixou o site só em português e pediu um ADR novo
para traduzi-lo (regra de trabalho 1 do `CLAUDE.md`).

Conferido contra `docs/arquitetura.md` e `VERSIONAMENTO.md`: é só documentação;
sem mudança de API, comportamento, dependência ou complexidade (ADR 0010). Não
se adiciona plugin de i18n ao Zensical, para não criar dependência de
documentação nem mexer no site em português.

## Decisão

1. Nasce a pasta `docs/en/` com três páginas: `index.md`, `guide.md` (tradução do
   `guia.md`) e `reference.md`. No `nav` entram numa seção **English**.
2. A **referência em inglês é um índice** (módulos, funções e o que cada um é).
   As docstrings são em português (ADR 0026 e `CLAUDE.md`) e o `mkdocstrings`
   as publica como estão; por isso a página aponta para a referência em
   português, que continua a gerada das docstrings.
3. O **português é a referência**. Os links da parte em inglês para algoritmos,
   ADRs e changelog levam a páginas em português, e as páginas dizem isso.
4. Mudou o `docs/guia.md`? Atualize o `docs/en/guide.md` no mesmo PR. O
   `tests/test_docs.py` confere que as páginas existem, estão no `nav` e que a
   referência em inglês cita todo módulo público.
5. Algoritmos, ADRs, exemplos, changelog e o resto do site **continuam só em
   português**. Segue valendo o ADR 0040 em tudo o mais; só o item 3 dele (sobre
   o site) fica substituído.

## Consequências

- Quem não lê português usa o guia do site e acha a lista da API.
- Duas páginas para manter em dia; o teste cobre só a existência e os módulos,
  não o texto.
- O site não tem seletor de idioma: o início em português ganha um link para a
  parte em inglês, e vice-versa.
- Sem impacto em API, versão nem complexidade.
