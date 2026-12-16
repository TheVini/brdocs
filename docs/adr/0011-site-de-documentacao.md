# 0011. Site de documentação com Zensical no GitHub Pages

- **Status:** Aceito
- **Data:** 2026-12-16

## Contexto

A documentação estava espalhada em arquivos Markdown no repositório. Um site
com busca, referência da API gerada das docstrings e uma página por algoritmo
facilita o uso e atrai visitas (por exemplo, a explicação do CNPJ
alfanumérico).

O Material for MkDocs, a opção mais usada, entrou em modo de manutenção em
novembro de 2025: recebe só correções críticas e de segurança. A mesma equipe
lançou o [Zensical](https://zensical.org/) (licença MIT) como sucessor, que lê
o mesmo `mkdocs.yml` e
[suporta o mkdocstrings](https://zensical.org/docs/compatibility/mkdocs/plugins/#mkdocstrings).

## Decisão

- O site é gerado pelo Zensical a partir de `mkdocs.yml` e da pasta `docs/`,
  com a referência da API gerada pelo `mkdocstrings-python`.
- É publicado no GitHub Pages pelo workflow `docs.yml` a cada merge na `main`;
  em todo PR o build roda em modo estrito.
- As ferramentas ficam no extra `docs`, nunca nas dependências de execução
  (ADR 0002). O Zensical exige Python 3.11+, o que só vale para gerar o site.
- Páginas da raiz (CHANGELOG, VERSIONAMENTO, CONTRIBUTING, SECURITY) e os
  scripts de `examples/` entram no site por inclusão (`pymdownx.snippets`),
  sem cópia. Links internos desses arquivos usam URLs absolutas do GitHub,
  porque a inclusão não ajusta caminhos relativos.

## Consequências

- Custo zero: Zensical, mkdocstrings e GitHub Pages são gratuitos para
  repositório público.
- O Zensical ainda está na série `0.x`. Como usamos o `mkdocs.yml` padrão, dá
  para voltar ao Material for MkDocs trocando só o comando de build.
- O modo estrito não confere links dentro de arquivos incluídos; por isso a
  regra das URLs absolutas acima.
