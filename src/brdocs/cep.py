"""CEP (Código de Endereçamento Postal): validação de formato e formatação.

Atenção: este módulo só confere o formato (8 dígitos). O CEP não tem dígito
verificador, então saber se ele existe exige consultar a base dos Correios
ou uma API. Formato definido pelos Correios (5 dígitos, hífen e 3 dígitos
de sufixo); escrito de memória, sem link oficial conferido.

Examples:
    >>> from brdocs import cep
    >>> cep.is_valid("01001-000")
    True
    >>> cep.format("01001000")
    '01001-000'
"""

from __future__ import annotations

from ._utils import check_input, is_well_formed, only_digits

__all__ = ["format", "is_valid"]

_LENGTH = 8


def is_valid(value: object) -> bool:
    """Diz se o CEP tem formato válido.

    Aceita com ou sem hífen e com espaços. Não confirma se o CEP existe.
    Por segurança, recusa outros caracteres e entradas com mais de 64.
    Nunca lança exceção: qualquer entrada inválida, inclusive de outro tipo,
    retorna ``False``.

    Args:
        value: CEP, por exemplo ``"01001-000"`` ou ``"01001000"``.

    Returns:
        ``True`` se a entrada tem 8 dígitos e não é ``00000-000``.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso. O tamanho da entrada
        é limitado a ``MAX_INPUT_LENGTH`` (64) antes de qualquer processamento.

    Examples:
        >>> is_valid("01001-000")
        True
        >>> is_valid("0100")
        False
        >>> is_valid("00000-000")
        False
    """
    if not isinstance(value, str) or not is_well_formed(value):
        return False
    digits = only_digits(value)
    # 00000-000 tem o formato certo, mas nenhuma faixa de CEP começa em zero.
    return len(digits) == _LENGTH and digits != "0" * _LENGTH


def format(value: str) -> str:  # noqa: A001 - nome escolhido para a API.
    """Formata o CEP como ``00000-000``.

    Args:
        value: CEP com ou sem hífen.

    Returns:
        O CEP com a máscara ``00000-000``.

    Raises:
        TypeError: Se ``value`` não for ``str``.
        ValueError: Se a entrada não tiver exatamente 8 dígitos, tiver
            caracteres além de dígitos, espaços, ``.``, ``-`` e ``/``, ou
            mais de 64 caracteres.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso. O tamanho da entrada
        é limitado a ``MAX_INPUT_LENGTH`` (64) antes de qualquer processamento.

    Examples:
        >>> format("01001000")
        '01001-000'
        >>> format("0100")
        Traceback (most recent call last):
            ...
        ValueError: CEP deve ter 8 dígitos, mas a entrada tem 4.
    """
    digits = only_digits(check_input(value, "CEP"))
    if len(digits) != _LENGTH:
        raise ValueError(
            f"CEP deve ter {_LENGTH} dígitos, mas a entrada tem {len(digits)}."
        )
    return f"{digits[:5]}-{digits[5:]}"
