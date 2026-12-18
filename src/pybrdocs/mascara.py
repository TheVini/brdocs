"""Mascaramento de CPF e CNPJ para logs, relatórios e telas (ADR 0033).

Não é um documento: o módulo não valida nem gera, e por isso não segue o
protocolo :class:`~pybrdocs.types.Document`. Só esconde parte do número para
reduzir a exposição de dado pessoal (LGPD).

Padrão (o caractere oculto é sempre ``*``):

- CPF: oculta os 3 primeiros e os 2 últimos dígitos (``***.813.998-**``).
- CNPJ: oculta os 5 primeiros e os 2 últimos caracteres
  (``**.***.345/01DE-**``), no formato numérico ou no alfanumérico.

Fonte: não existe padrão oficial de máscara. O de CPF segue o costume dos
portais do governo, que escondem os 3 primeiros dígitos e os dígitos
verificadores (escrito de memória, sem fonte oficial conferida); o de CNPJ é
a mesma ideia, decisão do projeto (ADR 0033).

Aviso: mascarar **não** é anonimizar. Os dígitos que sobram ainda restringem
muito os candidatos e podem ser cruzados com outros dados.

Examples:
    >>> from pybrdocs import mascara
    >>> mascara.mask("158.813.998-03")
    '***.813.998-**'
    >>> mascara.mask("12abc34501de35")
    '**.***.345/01DE-**'
"""

from __future__ import annotations

from ._utils import check_input, only_alnum
from .exceptions import InvalidFormat, InvalidLength

__all__ = ["mask"]

_CPF_LENGTH = 11
_CNPJ_LENGTH = 14


def mask(value: str) -> str:
    """Esconde parte de um CPF ou CNPJ, com ou sem pontuação.

    Pelo tamanho: 11 dígitos são um CPF e 14 caracteres são um CNPJ (numérico
    ou alfanumérico). Não confere os dígitos verificadores: mascara também um
    número inválido. Use ``is_valid`` antes se precisar dessa garantia. A
    saída sempre leva a pontuação, e as letras do CNPJ saem em maiúsculas.

    Args:
        value: CPF ou CNPJ, por exemplo ``"158.813.998-03"`` ou
            ``"12ABC34501DE35"``.

    Returns:
        O número com a máscara e a parte escondida trocada por ``*``.

    Raises:
        TypeError: Se ``value`` não for ``str``.
        ValueError: Se não tiver 11 dígitos nem 14 caracteres, tiver caracteres
            além de letras, dígitos, espaços, ``.``, ``-`` e ``/`` (inclusive
            ``*``, ou seja, um valor já mascarado), tiver letras com 11
            caracteres ou mais de 64 caracteres. Na prática é uma subclasse
            (:class:`~pybrdocs.exceptions.InvalidLength` ou
            :class:`~pybrdocs.exceptions.InvalidFormat`). A mensagem nunca
            repete o valor recebido (ADR 0006).

    Note:
        Complexidade: tempo e espaço O(1) no pior caso. O tamanho da entrada é
        limitado a ``MAX_INPUT_LENGTH`` (64) antes de qualquer varredura, e as
        fatias e a montagem da saída têm tamanho fixo (11 ou 14 caracteres).

    Examples:
        >>> mask("158.813.998-03")
        '***.813.998-**'
        >>> mask("15881399803")
        '***.813.998-**'
        >>> mask("12.ABC.345/01DE-35")
        '**.***.345/01DE-**'
        >>> mask("123")
        Traceback (most recent call last):
            ...
        pybrdocs.exceptions.InvalidLength: Para mascarar, a entrada deve ter 11 dígitos (CPF) ou 14 caracteres (CNPJ), mas tem 3.
    """  # noqa: E501 - a saída do doctest precisa ficar numa linha.
    chars = only_alnum(check_input(value, "Documento", letters=True))
    if len(chars) == _CPF_LENGTH:
        if not chars.isdigit():
            raise InvalidFormat("CPF deve ter só dígitos.")
        return f"***.{chars[3:6]}.{chars[6:9]}-**"
    if len(chars) == _CNPJ_LENGTH:
        return f"**.***.{chars[5:8]}/{chars[8:12]}-**"
    raise InvalidLength(
        "Para mascarar, a entrada deve ter 11 dígitos (CPF) ou 14 "
        f"caracteres (CNPJ), mas tem {len(chars)}."
    )
