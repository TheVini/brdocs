"""Contratos (protocolos) que todo módulo de documento cumpre.

Cada documento é um módulo, não uma classe: ``cpf``, ``cnpj``, ``cep``. Os
protocolos abaixo descrevem a forma desses módulos. Eles servem para três
coisas:

1. Escrever código genérico e tipado, que aceita qualquer documento.
2. Garantir, nos testes e no type checker, que um documento novo segue a
   mesma API dos outros.
3. Documentar o contrato em um lugar só.

Examples:
    >>> from pybrdocs import cnpj, cpf
    >>> from pybrdocs.types import Document
    >>> def normalize(doc: Document, value: str) -> str | None:
    ...     return doc.format(value) if doc.is_valid(value) else None
    >>> normalize(cpf, "15881399803")
    '158.813.998-03'
    >>> normalize(cnpj, "123") is None
    True
"""

from __future__ import annotations

import random
from typing import Protocol, runtime_checkable

__all__ = ["Document", "GeneratableDocument"]


@runtime_checkable
class Document(Protocol):
    """Contrato mínimo de um documento: validar e formatar.

    Regras que o tipo não consegue expressar, e que os testes verificam:

    - ``is_valid`` nunca lança exceção, nem para entradas de outro tipo.
    - ``format`` lança ``ValueError`` para tamanho errado e ``TypeError``
      para não-``str``, com mensagens que não repetem o valor recebido.
    - Ambas aceitam a entrada com ou sem pontuação e com espaços.

    Examples:
        >>> from pybrdocs import cep
        >>> isinstance(cep, Document)
        True
    """

    def is_valid(self, value: object) -> bool:
        """Diz se ``value`` é um documento válido."""
        ...

    def format(self, value: str) -> str:
        """Devolve ``value`` com a máscara padrão do documento."""
        ...


@runtime_checkable
class GeneratableDocument(Document, Protocol):
    """Documento que também gera números válidos para testes.

    ``generate`` precisa aceitar ``masked`` e ``rng`` por nome, e o mesmo
    ``rng`` com a mesma semente sempre gera o mesmo número.

    Examples:
        >>> from pybrdocs import cep, cpf
        >>> isinstance(cpf, GeneratableDocument)
        True
        >>> isinstance(cep, GeneratableDocument)
        False
    """

    def generate(self, *, masked: bool = ..., rng: random.Random | None = ...) -> str:
        """Gera um número válido, só para testes."""
        ...
