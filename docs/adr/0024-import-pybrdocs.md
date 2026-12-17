# 0024. O nome do import passa a ser `pybrdocs`

- **Status:** Aceito
- **Data:** 2026-12-17

## Contexto

O pacote é publicado no PyPI como `pybrdocs`, mas o import era `brdocs`
(`pip install pybrdocs`, `from brdocs import cpf`). Ter dois nomes confunde
quem instala e quem lê o código, e o README e a página do PyPI precisavam
explicar a diferença. A decisão de mudar o nome do import foi pedida e
confirmada pelo mantenedor, que quer o nome `pybrdocs` em todas as
referências, sem manter o antigo.

Isso contraria o `VERSIONAMENTO.md` (renomear sem aviso é uma quebra) e a regra
de só remover depois de um `DeprecationWarning`. O mantenedor aceitou o custo:
o pacote está na série 0.x, a 0.3.0 foi a primeira publicação e a base de
usuários ainda é pequena.

## Decisão

O pacote importável passa de `brdocs` para `pybrdocs` (`src/pybrdocs/`). **Não
há alias nem aviso de descontinuação:** `import brdocs` deixa de funcionar. A
mudança é uma **QUEBRA** e vai numa minor da série 0.x (0.4.0), com a migração
descrita no CHANGELOG: trocar `brdocs` por `pybrdocs` nos imports. O nome da
distribuição no PyPI não muda.

## Consequências

- Todo código que importa `brdocs` precisa ser atualizado; a troca é mecânica
  (`from pybrdocs import cpf`).
- Uma busca por `brdocs` no repositório só deve achar este ADR e a nota de
  migração do CHANGELOG.
- Fica mais simples: um nome só no `pip`, no import, na documentação e no PyPI.
- Se for preciso ajudar a migração, uma distribuição `brdocs` que só reexporta
  `pybrdocs` pode ser publicada à parte; não faz parte desta decisão.
