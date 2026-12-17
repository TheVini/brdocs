"""Exceções que dizem por que um documento é inválido.

Todas herdam de ``ValueError``, então ``except ValueError`` continua pegando
tudo. Use ``validate`` (em ``cpf``, ``cnpj`` e ``cep``) quando precisar do
motivo, por exemplo para mostrar uma mensagem melhor num formulário. Se só
precisa de sim ou não, ``is_valid`` basta (ADR 0004 e ADR 0012).

As mensagens nunca repetem o valor recebido (LGPD, ADR 0006).

Examples:
    >>> from pybrdocs import cpf
    >>> from pybrdocs.exceptions import InvalidChecksum
    >>> try:
    ...     cpf.validate("158.813.998-04")
    ... except InvalidChecksum as erro:
    ...     print(erro)
    CPF com dígito verificador incorreto.
"""

from __future__ import annotations

__all__ = ["InvalidChecksum", "InvalidFormat", "InvalidLength", "ValidationError"]


class ValidationError(ValueError):
    """Base de todos os motivos de invalidez. Herda de ``ValueError``.

    Note:
        Complexidade: criar ou lançar a exceção é O(1) em tempo e espaço.

    Examples:
        >>> from pybrdocs import cnpj
        >>> try:
        ...     cnpj.validate("123")
        ... except ValidationError as erro:
        ...     print(type(erro).__name__)
        InvalidLength
    """


class InvalidFormat(ValidationError):
    """Caracteres não permitidos, entrada longa demais ou padrão que não existe.

    Exemplos: letras num CPF, HTML, mais de 64 caracteres, CPF com todos os
    dígitos iguais ou letras nos dígitos verificadores do CNPJ.

    Note:
        Complexidade: criar ou lançar a exceção é O(1) em tempo e espaço.

    Examples:
        >>> from pybrdocs import cpf
        >>> try:
        ...     cpf.validate("111.111.111-11")
        ... except InvalidFormat as erro:
        ...     print(erro)
        CPF inválido: todos os dígitos são iguais.
    """


class InvalidLength(ValidationError):
    """A quantidade de dígitos (ou caracteres) não é a do documento.

    Note:
        Complexidade: criar ou lançar a exceção é O(1) em tempo e espaço.

    Examples:
        >>> from pybrdocs import cep
        >>> try:
        ...     cep.validate("0100")
        ... except InvalidLength as erro:
        ...     print(erro)
        CEP deve ter 8 dígitos, mas a entrada tem 4.
    """


class InvalidChecksum(ValidationError):
    """O formato está certo, mas os dígitos verificadores não conferem.

    Note:
        Complexidade: criar ou lançar a exceção é O(1) em tempo e espaço.

    Examples:
        >>> from pybrdocs import cnpj
        >>> try:
        ...     cnpj.validate("12.ABC.345/01DE-36")
        ... except InvalidChecksum as erro:
        ...     print(erro)
        CNPJ com dígito verificador incorreto.
    """
