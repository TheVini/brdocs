# 0040. README em inglês como tradução do README em português

- **Status:** Aceito
- **Data:** 2026-12-18

## Contexto

O Vinicius pediu (2026-12-18) o README também em inglês. Hoje toda a
documentação é em português (`CLAUDE.md`: docs, docstrings e comentários em
português; ADR 0026: a documentação é em português), e só a seção da linha de
comando tinha um trecho em inglês. Um `README.en.md` contraria essa regra, então
ela precisa de uma exceção registrada (regra de trabalho 1).

Conferido contra `docs/arquitetura.md` e `VERSIONAMENTO.md`: o README não é API
pública nem entra no pacote como código, então não há mudança de comportamento
nem de versão.

## Decisão

1. **`README.en.md`** é uma tradução fiel do `README.md`, com as mesmas seções,
   tabelas, exemplos e avisos de fonte (o que foi escrito de memória continua
   dito). O **README em português é a referência**: se divergirem, vale ele.
2. Os dois se ligam no topo. O resto da documentação (guia, ADRs, docstrings,
   `docs/`, `CHANGELOG.md`) **continua só em português**; o README em inglês avisa
   isso onde aponta para esses arquivos.
3. **Não há tradução do `PYPI.md`** (a página do PyPI segue em português) nem do
   site. Quem quiser isso pede um ADR novo. *(O `PYPI.md` foi traduzido depois,
   pelo [ADR 0041](0041-pypi-bilingue.md); o site segue só em português.)*
4. O teste `tests/test_readme_en.py` confere que os blocos de código dos dois
   READMEs são idênticos e que as seções têm a mesma quantidade, para a tradução
   não ficar para trás sem aviso.
5. Mudou o `README.md`? Atualize o `README.en.md` no mesmo PR.
6. Os exemplos não mudam (sem dados pessoais reais; números gerados ou o exemplo
   oficial da Receita).

## Consequências

- Quem não lê português entende o que a biblioteca faz e como usar sem sair do
  GitHub.
- Todo PR que muda o README passa a pedir a tradução; o teste do item 4 lembra,
  mas só dos blocos de código e das seções, não do texto corrido.
- A tradução é feita à mão e pode ter falhas de redação: o português é a fonte.
- Sem impacto em complexidade (ADR 0010), API, versão nem CHANGELOG.
