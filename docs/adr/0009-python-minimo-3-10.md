# 0009. Python mínimo 3.10

- **Status:** Aceito
- **Data:** 2026-12-15

## Contexto

O `pyproject.toml` declarava `requires-python = ">=3.9"`. O Python 3.9 chegou
ao fim da vida em outubro de 2025 ([calendário oficial](https://devguide.python.org/versions/))
e o primeiro CI no GitHub falhou porque o `actions/setup-python` não oferece
mais o 3.9 no runner `ubuntu-latest` (Ubuntu 26.04). No macOS ARM ele também
não existe.

O `VERSIONAMENTO.md` (seção 5) diz que suportamos as versões que ainda recebem
correções de segurança, e que a remoção de uma versão é anunciada no
CHANGELOG uma versão antes. Esse aviso prévio protege quem já instala o
pacote. Como nenhuma versão foi publicada no PyPI, não há quem proteger.

## Decisão

A versão mínima passa a ser o Python 3.10, sem o anúncio prévio, porque o
pacote ainda não foi publicado. O autor confirmou a decisão em 2026-12-15.
Daqui em diante, a seção 5 do `VERSIONAMENTO.md` vale sem exceções.

## Consequências

- O CI testa do 3.10 ao 3.14 em Linux, Windows e macOS, sem runners antigos.
- `X | None` funciona sem `from __future__ import annotations`. As
  importações existentes continuam válidas e não precisam ser removidas.
- Quem ainda usa Python 3.9 não consegue instalar o `pybrdocs`.
- O próprio Python 3.10 também chegou ao fim da vida em 1º de outubro de 2026
  ([PEP 619](https://peps.python.org/pep-0619/)), mas o `actions/setup-python`
  ainda o oferece em todos os runners. A seção 5 do `VERSIONAMENTO.md` permite
  manter a mínima declarada. Quando o 3.10 sair dos runners, ou numa próxima
  minor, suba a mínima para 3.11 com aviso no CHANGELOG uma versão antes.
