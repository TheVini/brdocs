"""Boleto de arrecadação (convênio): contas de consumo e tributos.

Valida os dois números que identificam um boleto de arrecadação:

* a **linha digitável**, com 48 dígitos (4 blocos de 11 dígitos, cada um
  seguido do seu dígito verificador);
* o **código de barras**, com 44 dígitos, que o leitor óptico lê.

Estrutura do código de barras (padrão Febraban de arrecadação): produto (1
dígito, sempre ``8``), segmento (1), identificador de valor (1: ``6`` e ``7``
usam o módulo 10, ``8`` e ``9`` o módulo 11), dígito verificador geral (1), valor
(11, em centavos), e 29 dígitos de identificação da empresa ou órgão e campo
livre, que cada empresa define. A linha digitável é o código de barras (sem o
DV geral) cortado em 4 blocos de 11 dígitos, e cada bloco ganha um DV pelo mesmo
módulo do identificador de valor.

Fonte: "Layout Padrão de Arrecadação/Recebimento com Utilização do Código de
Barras", versão 8, da Febraban (seções 04, 07 e 09).
https://cmsarquivos.febraban.org.br/Arquivos/documentos/PDF/Layout%20-%20C%C3%B3digo%20de%20Barras%20-%20Vers%C3%A3o%208%20-%2011_05_2026.pdf
O exemplo de teste (``84670000000109910422023123100000000000054321``) é do
README do pacote ``febraban-barcode``, que é outra implementação.

:func:`is_valid` e :func:`validate` só conferem o tamanho, o identificador de
valor e os dígitos verificadores. :func:`parse` também lê o segmento, o
identificador e o valor (ADR 0038).

**Fora do escopo:** o módulo não confere o segmento (a Febraban define 1 a 7 e
9), a empresa nem o campo livre, não lê o vencimento (quando existe, está no
campo livre, em posição que muda com a empresa) e não diz se o boleto existe,
venceu ou foi pago. O boleto bancário de cobrança (44 e 47 dígitos, começa
com qualquer dígito menos 8) fica em :mod:`pybrdocs.boleto`.

Examples:
    >>> from pybrdocs import boleto_arrecadacao
    >>> boleto_arrecadacao.is_valid(
    ...     "84670000000-9 10991042202-0 31231000000-4 00000054321-5"
    ... )
    True
    >>> boleto_arrecadacao.format("846700000009109910422020312310000004000000543215")
    '84670000000-9 10991042202-0 31231000000-4 00000054321-5'
"""

from __future__ import annotations

from decimal import Decimal
from typing import NamedTuple

from ._utils import check_input, is_well_formed, only_digits
from .exceptions import InvalidChecksum, InvalidFormat, InvalidLength

__all__ = ["ArrecadacaoInfo", "format", "is_valid", "parse", "validate"]

_BARCODE_LENGTH = 44
_LINHA_LENGTH = 48
_PRODUCT = "8"  # arrecadação; outro dígito é boleto de cobrança.
_BLOCK = 11  # dígitos de cada bloco da linha, sem o DV do bloco.
_MOD10_IDS = ("6", "7")  # valor efetivo (6) e de referência (7), módulo 10.
_MOD11_IDS = ("8", "9")  # valor efetivo (8) e de referência (9), módulo 11.
_EFFECTIVE_IDS = ("6", "8")  # valor em reais; 7 e 9 são valor de referência.


class ArrecadacaoInfo(NamedTuple):
    """O que se lê num boleto de arrecadação (resultado de :func:`parse`).

    Attributes:
        segment: Código do segmento, 1 dígito (``"1"`` prefeituras, ``"2"``
            saneamento, ``"3"`` energia elétrica e gás, ``"4"``
            telecomunicações, ``"5"`` órgãos governamentais, ``"6"`` carnês e
            assemelhados, ``"7"`` multas de trânsito, ``"9"`` uso exclusivo do
            banco). Não é conferido contra essa lista.
        value_id: Identificador de valor, 1 dígito: ``"6"`` valor efetivo (DV
            módulo 10), ``"7"`` valor de referência (módulo 10), ``"8"`` valor
            efetivo (módulo 11) e ``"9"`` valor de referência (módulo 11).
        amount: Valor em reais, com 2 casas, só quando ``value_id`` é ``"6"``
            ou ``"8"`` e o campo não é zero. Com ``"7"`` ou ``"9"`` o número é
            um valor de referência (não são reais) e vem ``None``; com o campo
            zerado o pagador informa o valor, e também vem ``None``.

    Note:
        Complexidade: criar uma ``ArrecadacaoInfo`` é O(1) em tempo e espaço.

    Examples:
        >>> ArrecadacaoInfo("4", "6", None).segment
        '4'
    """

    segment: str
    value_id: str
    amount: Decimal | None


def _mod10(digits: str) -> int:
    # Pesos 2, 1, 2, 1... da direita para a esquerda; os dígitos de cada
    # produto são somados (18 vira 1 + 8). DV = 10 - resto, ou 0 se o resto é 0
    # (Febraban, seção 07).
    total = 0
    for position, char in enumerate(reversed(digits)):
        product = int(char) * (2 if position % 2 == 0 else 1)
        total += product // 10 + product % 10
    return (10 - total % 10) % 10


def _mod11(digits: str) -> int:
    # Pesos 2 a 9, repetidos, da direita para a esquerda. DV = 11 - resto; resto
    # 0 ou 1 dá DV 0 e resto 10 dá DV 1 (Febraban, seção 09). Diferente do
    # boleto de cobrança, em que o DV 0 vira 1.
    total = 0
    for position, char in enumerate(reversed(digits)):
        total += int(char) * (position % 8 + 2)
    remainder = total % 11
    # 11 - 10 já dá 1: o resto 10 não precisa de caso próprio.
    return 0 if remainder in (0, 1) else 11 - remainder


def _dv(digits: str, value_id: str) -> int:
    return _mod10(digits) if value_id in _MOD10_IDS else _mod11(digits)


def _barcode_from_linha(digits: str) -> str:
    # Cada bloco da linha tem 11 dígitos e 1 DV: o código de barras é a união
    # dos 4 blocos, sem os DVs dos blocos.
    return "".join(digits[i : i + _BLOCK] for i in range(0, _LINHA_LENGTH, _BLOCK + 1))


def _blocks_ok(digits: str, value_id: str) -> bool:
    return all(
        _dv(digits[i : i + _BLOCK], value_id) == int(digits[i + _BLOCK])
        for i in range(0, _LINHA_LENGTH, _BLOCK + 1)
    )


def _barcode_ok(barcode: str) -> bool:
    # DV geral: calculado sobre as 43 posições, sem o próprio DV (posição 4).
    return _dv(barcode[:3] + barcode[4:], barcode[2]) == int(barcode[3])


def _digits(value: str) -> str:
    # Parte comum de format e validate: confere tipo, tamanho e caracteres
    # (ADR 0008) e a quantidade de dígitos.
    digits = only_digits(check_input(value, "Boleto de arrecadação"))
    if len(digits) not in (_BARCODE_LENGTH, _LINHA_LENGTH):
        # A mensagem não repete o valor recebido (LGPD, ADR 0006).
        raise InvalidLength(
            f"Boleto de arrecadação deve ter {_BARCODE_LENGTH} (código de "
            f"barras) ou {_LINHA_LENGTH} (linha digitável) dígitos, "
            f"mas a entrada tem {len(digits)}."
        )
    return digits


def _to_barcode(digits: str) -> str:
    return _barcode_from_linha(digits) if len(digits) == _LINHA_LENGTH else digits


def _check(digits: str) -> None:
    # Ordem dos erros: produto, identificador de valor, dígitos verificadores.
    barcode = _to_barcode(digits)
    if barcode[0] != _PRODUCT:
        raise InvalidFormat(
            "Boleto de arrecadação deve começar com 8; os outros são cobrança."
        )
    value_id = barcode[2]
    if value_id not in _MOD10_IDS + _MOD11_IDS:
        raise InvalidFormat(
            "Boleto de arrecadação com identificador de valor inválido "
            "(deve ser 6, 7, 8 ou 9)."
        )
    if not _barcode_ok(barcode) or (
        len(digits) == _LINHA_LENGTH and not _blocks_ok(digits, value_id)
    ):
        raise InvalidChecksum("Boleto de arrecadação com dígito verificador incorreto.")


def validate(value: str) -> str:
    """Confere o boleto de arrecadação e diz o motivo se for inválido.

    Faz as mesmas checagens de :func:`is_valid`, mas em vez de ``False``
    lança uma exceção que explica o problema. As mensagens nunca repetem o
    valor recebido.

    Args:
        value: Linha digitável (48 dígitos) ou código de barras (44), com ou
            sem pontos, hifens e espaços.

    Returns:
        Os dígitos, sem separadores (44 ou 48, como na entrada).

    Raises:
        TypeError: Se ``value`` não for ``str``.
        InvalidFormat: Se tiver caracteres não permitidos, mais de 64
            caracteres, não começar com 8 ou tiver identificador de valor
            diferente de 6, 7, 8 e 9.
        InvalidLength: Se não tiver 44 nem 48 dígitos.
        InvalidChecksum: Se algum dígito verificador não conferir.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso. O tamanho é limitado a
        ``MAX_INPUT_LENGTH`` (64) antes de qualquer varredura e o cálculo
        percorre no máximo 48 dígitos (quantidade fixa).

    Examples:
        >>> validate("84670000000-9 10991042202-0 31231000000-4 00000054321-5")
        '846700000009109910422020312310000004000000543215'
        >>> validate("84670000000-9 10991042202-0 31231000000-4 00000054321-6")
        Traceback (most recent call last):
            ...
        pybrdocs.exceptions.InvalidChecksum: Boleto de arrecadação com dígito verificador incorreto.
    """  # noqa: E501 - a saída do doctest precisa ficar numa linha.
    digits = _digits(value)
    _check(digits)
    return digits


def is_valid(value: object) -> bool:
    """Diz se a linha digitável ou o código de barras de arrecadação é válido.

    Aceita 48 dígitos (linha digitável) ou 44 (código de barras), com ou sem
    pontos, hifens e espaços. Por segurança, recusa entradas com outros
    caracteres (letras, HTML, quebras de linha) ou com mais de 64 caracteres.
    Nunca lança exceção: qualquer entrada inválida, inclusive de outro tipo,
    retorna ``False``. Só confere tamanho, o produto 8, o identificador de
    valor e os dígitos verificadores; não diz se o boleto existe, venceu ou foi
    pago.

    Args:
        value: Linha digitável ou código de barras do boleto de arrecadação.

    Returns:
        ``True`` se o número tem 44 ou 48 dígitos, começa com 8, o
        identificador de valor é 6, 7, 8 ou 9 e todos os dígitos verificadores
        conferem.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso. O tamanho da entrada
        é limitado a ``MAX_INPUT_LENGTH`` (64) antes de qualquer processamento,
        e o cálculo percorre no máximo 48 dígitos (quantidade fixa).

    Examples:
        >>> is_valid("84670000000-9 10991042202-0 31231000000-4 00000054321-5")
        True
        >>> is_valid("84670000000109910422023123100000000000054321")
        True
        >>> is_valid("84670000000-9 10991042202-0 31231000000-4 00000054321-6")
        False
        >>> is_valid(None)
        False
    """
    if not isinstance(value, str) or not is_well_formed(value):
        return False
    digits = only_digits(value)
    if len(digits) not in (_BARCODE_LENGTH, _LINHA_LENGTH):
        return False
    try:
        _check(digits)
    except (InvalidFormat, InvalidChecksum):
        return False
    return True


def format(value: str) -> str:  # noqa: A001 - nome escolhido para a API.
    """Formata a linha digitável; o código de barras volta só com dígitos.

    A linha digitável (48 dígitos) vira ``00000000000-0 00000000000-0
    00000000000-0 00000000000-0``: 4 blocos de 11 dígitos, cada um com o seu DV
    depois do hífen, como se imprime no boleto. O código de barras (44 dígitos) não tem máscara e volta
    com os dígitos juntos. Só confere a quantidade de dígitos; não confere os
    dígitos verificadores. Use :func:`is_valid` antes se precisar dessa
    garantia.

    Args:
        value: Linha digitável ou código de barras, com ou sem separadores.

    Returns:
        A linha digitável mascarada ou os 44 dígitos do código de barras.

    Raises:
        TypeError: Se ``value`` não for ``str``.
        ValueError: Se a entrada não tiver 44 nem 48 dígitos, tiver
            caracteres além de dígitos, espaços, ``.``, ``-`` e ``/``, ou
            mais de 64 caracteres. Na prática é uma subclasse
            (:class:`~pybrdocs.exceptions.InvalidLength` ou
            :class:`~pybrdocs.exceptions.InvalidFormat`).

    Note:
        Complexidade: tempo e espaço O(1) no pior caso. O tamanho da entrada
        é limitado a ``MAX_INPUT_LENGTH`` (64) antes de qualquer
        processamento.

    Examples:
        >>> format("846700000009109910422020312310000004000000543215")
        '84670000000-9 10991042202-0 31231000000-4 00000054321-5'
        >>> format("123")
        Traceback (most recent call last):
            ...
        pybrdocs.exceptions.InvalidLength: Boleto de arrecadação deve ter 44 (código de barras) ou 48 (linha digitável) dígitos, mas a entrada tem 3.
    """  # noqa: E501 - a saída do doctest precisa ficar numa linha.
    d = _digits(value)
    if len(d) == _BARCODE_LENGTH:
        return d
    return " ".join(f"{d[i : i + _BLOCK]}-{d[i + _BLOCK]}" for i in range(0, 48, 12))


def parse(value: str) -> ArrecadacaoInfo:
    """Lê segmento, identificador de valor e valor de um boleto de arrecadação.

    Confere o boleto como :func:`validate` (e lança as mesmas exceções) e
    devolve os campos de posição fixa. A empresa e o campo livre, que cada
    empresa define, não são devolvidos, nem o vencimento (quando existe, está no
    campo livre).

    Args:
        value: Linha digitável ou código de barras, com ou sem separadores.

    Returns:
        Um :class:`ArrecadacaoInfo` com segmento, identificador de valor e
        valor (``None`` se for valor de referência ou se estiver zerado).

    Raises:
        TypeError: Se ``value`` não for ``str``.
        InvalidFormat: Se tiver caracteres não permitidos, mais de 64
            caracteres, não começar com 8 ou tiver identificador de valor
            inválido.
        InvalidLength: Se não tiver 44 nem 48 dígitos.
        InvalidChecksum: Se algum dígito verificador não conferir.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso, como :func:`validate`;
        depois só lê fatias de tamanho fixo.

    Examples:
        >>> parse("84670000000109910422023123100000000000054321")
        ArrecadacaoInfo(segment='4', value_id='6', amount=Decimal('10.99'))
    """
    barcode = _to_barcode(validate(value))
    cents = int(barcode[4:15])
    effective = barcode[2] in _EFFECTIVE_IDS
    return ArrecadacaoInfo(
        segment=barcode[1],
        value_id=barcode[2],
        amount=Decimal(cents).scaleb(-2) if cents and effective else None,
    )
