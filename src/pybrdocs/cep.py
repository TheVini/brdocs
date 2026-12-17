"""CEP (Código de Endereçamento Postal): validação de formato e formatação.

Atenção: este módulo só confere o formato (8 dígitos). O CEP não tem dígito
verificador, então saber se ele existe exige consultar a base dos Correios
ou uma API. Formato definido pelos Correios (5 dígitos, hífen e 3 dígitos
de sufixo); escrito de memória, sem link oficial conferido.

Examples:
    >>> from pybrdocs import cep
    >>> cep.is_valid("01001-000")
    True
    >>> cep.format("01001000")
    '01001-000'
"""

from __future__ import annotations

from ._utils import check_input, is_well_formed, only_digits
from .exceptions import InvalidFormat, InvalidLength

__all__ = ["format", "is_valid", "validate"]

_LENGTH = 8


def _digits(value: str) -> str:
    # Parte comum de format e validate: confere tipo, tamanho e caracteres
    # (ADR 0008) e a quantidade de dígitos.
    digits = only_digits(check_input(value, "CEP"))
    if len(digits) != _LENGTH:
        raise InvalidLength(
            f"CEP deve ter {_LENGTH} dígitos, mas a entrada tem {len(digits)}."
        )
    return digits


def validate(value: str) -> str:
    """Confere o formato do CEP e diz o motivo se for inválido.

    Faz as mesmas checagens de :func:`is_valid` (só o formato, não confirma
    se o CEP existe), mas em vez de ``False`` lança uma exceção que explica
    o problema. As mensagens nunca repetem o valor recebido.

    Args:
        value: CEP com ou sem hífen.

    Returns:
        Os 8 dígitos do CEP, sem máscara.

    Raises:
        TypeError: Se ``value`` não for ``str``.
        InvalidFormat: Se tiver caracteres não permitidos, mais de 64
            caracteres ou for ``00000-000``.
        InvalidLength: Se não tiver exatamente 8 dígitos.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso, pelo mesmo motivo de
        :func:`is_valid`: o tamanho é limitado a ``MAX_INPUT_LENGTH`` (64)
        antes de qualquer varredura.

    Examples:
        >>> validate("01001-000")
        '01001000'
        >>> validate("00000-000")
        Traceback (most recent call last):
            ...
        pybrdocs.exceptions.InvalidFormat: CEP inválido: nenhuma faixa de CEP começa com zeros.
    """  # noqa: E501 - a saída do doctest precisa ficar numa linha.
    digits = _digits(value)
    if digits == "0" * _LENGTH:
        raise InvalidFormat("CEP inválido: nenhuma faixa de CEP começa com zeros.")
    return digits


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
            mais de 64 caracteres. Na prática é uma subclasse
            (:class:`~pybrdocs.exceptions.InvalidLength` ou
            :class:`~pybrdocs.exceptions.InvalidFormat`).

    Note:
        Complexidade: tempo e espaço O(1) no pior caso. O tamanho da entrada
        é limitado a ``MAX_INPUT_LENGTH`` (64) antes de qualquer processamento.

    Examples:
        >>> format("01001000")
        '01001-000'
        >>> format("0100")
        Traceback (most recent call last):
            ...
        pybrdocs.exceptions.InvalidLength: CEP deve ter 8 dígitos, mas a entrada tem 4.
    """
    digits = _digits(value)
    return f"{digits[:5]}-{digits[5:]}"
