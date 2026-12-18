"""Boleto bancário de cobrança: validação e formatação da linha digitável.

Valida os dois números que identificam um boleto de cobrança:

* a **linha digitável**, com 47 dígitos, que se digita no internet banking;
* o **código de barras**, com 44 dígitos, que o leitor óptico lê.

Estrutura do código de barras (padrão Febraban): banco (3 dígitos), moeda (1),
dígito verificador geral (1), fator de vencimento (4), valor (10) e campo livre
(25). A linha digitável reorganiza os mesmos dígitos em 5 campos; os três
primeiros ganham um dígito verificador (DV) cada, calculado pelo módulo 10, e o
4º campo é o DV geral, calculado pelo módulo 11 (pesos de 2 a 9, da direita
para a esquerda, pulando o próprio DV; resto 0, 10 ou 11 dá 1).

Fonte: a Febraban publica o padrão só para os associados. As regras acima, e o
exemplo de ``10499.00127 00200.001287 70000.000128 1 10990000016000``, vêm da
"Especificação do Código de Barras para Bloquetos de Cobrança" da Caixa
Econômica Federal (doc. 67.021 v02), que diz seguir o padrão Febraban.
https://tdn.totvs.com.br/download/attachments/271849056/EspecificacaoCodBarrasCobranca_11posicoes_NN.pdf

:func:`is_valid` e :func:`validate` só conferem o tamanho e os dígitos
verificadores. :func:`parse` também lê o banco, a moeda, o valor e o vencimento
(ADR 0036); o vencimento vem de um fator de 4 dígitos que se repete a cada
9.000 dias, então ``parse`` pede uma data de referência para escolher o ciclo.

**Fora do escopo:** o módulo não confere o campo livre (que cada banco
define), nem se o boleto existe, venceu ou foi pago. Também não cobre as
contas de consumo e tributos (arrecadação, que começam com 8 e usam outro
padrão): para elas, use :mod:`pybrdocs.boleto_arrecadacao` (ADR 0039).

Examples:
    >>> from pybrdocs import boleto
    >>> boleto.is_valid("10499.00127 00200.001287 70000.000128 1 10990000016000")
    True
    >>> boleto.format("10499001270020000128770000000128110990000016000")
    '10499.00127 00200.001287 70000.000128 1 10990000016000'
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import NamedTuple

from ._utils import check_input, is_well_formed, only_digits
from .exceptions import InvalidChecksum, InvalidFormat, InvalidLength

__all__ = ["BoletoInfo", "format", "is_valid", "parse", "validate"]

_BARCODE_LENGTH = 44
_LINHA_LENGTH = 47
_COLLECTION_PREFIX = "8"  # arrecadação: outro padrão, não suportado.

# Fator de vencimento: dias desde 07/10/1997 (Santander, "Código de barras",
# abril de 2025, v36). Em 22/02/2025 o fator voltaria a 10000, e passou a
# voltar a 1000: o ciclo tem 9.000 valores (1000 a 9999). Pela conta, o fator
# 9999 cai em 13/10/2049 e o 1000 volta em 14/10/2049; a Convergência Digital
# (2025) cita 13/10/2049 como a data da próxima mudança. Por isso a data é a
# base mais o fator mais um múltiplo de 9.000 dias.
_FACTOR_BASE = date(1997, 10, 7)
_FACTOR_FIRST_RESTART = 1000  # primeiro fator que se repete nos ciclos novos.
_FACTOR_CYCLE = 9000


class BoletoInfo(NamedTuple):
    """O que se lê num boleto de cobrança (resultado de :func:`parse`).

    Attributes:
        bank: Código do banco, 3 dígitos (``"104"``).
        currency: Código da moeda, 1 dígito (``"9"`` é o real).
        amount: Valor em reais, com 2 casas, ou ``None`` se o boleto não
            traz valor (campo com zeros: o pagador informa o valor).
        due_date: Vencimento, ou ``None`` se o boleto não traz fator de
            vencimento (``0000``).

    Note:
        Complexidade: criar uma ``BoletoInfo`` é O(1) em tempo e espaço.

    Examples:
        >>> from datetime import date
        >>> BoletoInfo("104", "9", None, date(2025, 2, 22)).bank
        '104'
    """

    bank: str
    currency: str
    amount: Decimal | None
    due_date: date | None


def _mod10(digits: str) -> int:
    # Pesos 2, 1, 2, 1... da direita para a esquerda; os dígitos de cada
    # produto são somados (18 vira 1 + 8).
    total = 0
    for position, char in enumerate(reversed(digits)):
        product = int(char) * (2 if position % 2 == 0 else 1)
        total += product // 10 + product % 10
    return (10 - total % 10) % 10


def _mod11(digits: str) -> int:
    # Pesos 2 a 9, repetidos, da direita para a esquerda. Os restos 0, 1 e 10
    # dariam o DV 11, 10 e 1: todos valem 1 (o DV nunca passa de 9).
    total = 0
    for position, char in enumerate(reversed(digits)):
        total += int(char) * (position % 8 + 2)
    dv = 11 - total % 11
    return dv if dv < 10 else 1


def _barcode_from_linha(digits: str) -> str:
    # Linha digitável: campo 1 = d[0:9] + DV d[9]; campo 2 = d[10:20] + DV
    # d[20]; campo 3 = d[21:31] + DV d[31]; DV geral d[32]; d[33:47] = fator e
    # valor. No código de barras, o DV geral fica na 5ª posição.
    return (
        digits[0:4]
        + digits[32]
        + digits[33:47]
        + digits[4:9]
        + digits[10:20]
        + digits[21:31]
    )


def _fields_ok(digits: str) -> bool:
    return (
        _mod10(digits[0:9]) == int(digits[9])
        and _mod10(digits[10:20]) == int(digits[20])
        and _mod10(digits[21:31]) == int(digits[31])
    )


def _barcode_ok(barcode: str) -> bool:
    return _mod11(barcode[:4] + barcode[5:]) == int(barcode[4])


def _is_correct(digits: str) -> bool:
    if len(digits) == _BARCODE_LENGTH:
        return _barcode_ok(digits)
    return _fields_ok(digits) and _barcode_ok(_barcode_from_linha(digits))


def _digits(value: str) -> str:
    # Parte comum de format e validate: confere tipo, tamanho e caracteres
    # (ADR 0008) e a quantidade de dígitos.
    digits = only_digits(check_input(value, "Boleto"))
    if len(digits) not in (_BARCODE_LENGTH, _LINHA_LENGTH):
        # A mensagem não repete o valor recebido (LGPD, ADR 0006).
        raise InvalidLength(
            f"Boleto deve ter {_BARCODE_LENGTH} (código de barras) ou "
            f"{_LINHA_LENGTH} (linha digitável) dígitos, "
            f"mas a entrada tem {len(digits)}."
        )
    return digits


def validate(value: str) -> str:
    """Confere o boleto e diz o motivo se for inválido.

    Faz as mesmas checagens de :func:`is_valid`, mas em vez de ``False``
    lança uma exceção que explica o problema. As mensagens nunca repetem o
    valor recebido.

    Args:
        value: Linha digitável (47 dígitos) ou código de barras (44), com ou
            sem pontos e espaços.

    Returns:
        Os dígitos, sem separadores (44 ou 47, como na entrada).

    Raises:
        TypeError: Se ``value`` não for ``str``.
        InvalidFormat: Se tiver caracteres não permitidos, mais de 64
            caracteres ou começar com 8 (arrecadação, não suportada).
        InvalidLength: Se não tiver 44 nem 47 dígitos.
        InvalidChecksum: Se algum dígito verificador não conferir.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso, pelo mesmo motivo de
        :func:`is_valid`: o tamanho é limitado a ``MAX_INPUT_LENGTH`` (64)
        antes de qualquer varredura e o cálculo percorre no máximo 47 dígitos.

    Examples:
        >>> validate("10499.00127 00200.001287 70000.000128 1 10990000016000")
        '10499001270020000128770000000128110990000016000'
        >>> validate("10499.00127 00200.001287 70000.000128 2 10990000016000")
        Traceback (most recent call last):
            ...
        pybrdocs.exceptions.InvalidChecksum: Boleto com dígito verificador incorreto.
    """
    digits = _digits(value)
    if digits.startswith(_COLLECTION_PREFIX):
        raise InvalidFormat(
            "Boleto de arrecadação (começa com 8) não é suportado: só cobrança."
        )
    if not _is_correct(digits):
        raise InvalidChecksum("Boleto com dígito verificador incorreto.")
    return digits


def is_valid(value: object) -> bool:
    """Diz se a linha digitável ou o código de barras do boleto é válido.

    Aceita 47 dígitos (linha digitável) ou 44 (código de barras), com ou sem
    pontos e espaços. Por segurança, recusa entradas com outros caracteres
    (letras, HTML, quebras de linha) ou com mais de 64 caracteres. Nunca lança
    exceção: qualquer entrada inválida, inclusive de outro tipo, retorna
    ``False``. Só confere tamanho e dígitos verificadores; não diz se o boleto
    existe, venceu ou foi pago.

    Args:
        value: Linha digitável ou código de barras do boleto de cobrança.

    Returns:
        ``True`` se o número tem 44 ou 47 dígitos, não começa com 8 e todos os
        dígitos verificadores conferem.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso. O tamanho da entrada
        é limitado a ``MAX_INPUT_LENGTH`` (64) antes de qualquer processamento,
        e o cálculo percorre no máximo 47 dígitos (quantidade fixa).

    Examples:
        >>> is_valid("10499.00127 00200.001287 70000.000128 1 10990000016000")
        True
        >>> is_valid("10499001270020000128770000000128110990000016000")
        True
        >>> is_valid("10499.00127 00200.001287 70000.000128 2 10990000016000")
        False
        >>> is_valid(None)
        False
    """
    if not isinstance(value, str) or not is_well_formed(value):
        return False
    digits = only_digits(value)
    if len(digits) not in (_BARCODE_LENGTH, _LINHA_LENGTH):
        return False
    if digits.startswith(_COLLECTION_PREFIX):
        return False
    return _is_correct(digits)


def format(value: str) -> str:  # noqa: A001 - nome escolhido para a API.
    """Formata a linha digitável; o código de barras volta só com dígitos.

    A linha digitável (47 dígitos) vira ``00000.00000 00000.000000 00000.000000
    0 00000000000000``, como se imprime no boleto. O código de barras (44
    dígitos) não tem máscara e volta com os dígitos juntos. Só confere a
    quantidade de dígitos; não confere os dígitos verificadores. Use
    :func:`is_valid` antes se precisar dessa garantia.

    Args:
        value: Linha digitável ou código de barras, com ou sem separadores.

    Returns:
        A linha digitável mascarada ou os 44 dígitos do código de barras.

    Raises:
        TypeError: Se ``value`` não for ``str``.
        ValueError: Se a entrada não tiver 44 nem 47 dígitos, tiver
            caracteres além de dígitos, espaços, ``.``, ``-`` e ``/``, ou
            mais de 64 caracteres. Na prática é uma subclasse
            (:class:`~pybrdocs.exceptions.InvalidLength` ou
            :class:`~pybrdocs.exceptions.InvalidFormat`).

    Note:
        Complexidade: tempo e espaço O(1) no pior caso. O tamanho da entrada
        é limitado a ``MAX_INPUT_LENGTH`` (64) antes de qualquer
        processamento.

    Examples:
        >>> format("10499001270020000128770000000128110990000016000")
        '10499.00127 00200.001287 70000.000128 1 10990000016000'
        >>> format("123")
        Traceback (most recent call last):
            ...
        pybrdocs.exceptions.InvalidLength: Boleto deve ter 44 (código de barras) ou 47 (linha digitável) dígitos, mas a entrada tem 3.
    """  # noqa: E501 - a saída do doctest precisa ficar numa linha.
    d = _digits(value)
    if len(d) == _BARCODE_LENGTH:
        return d
    return (
        f"{d[:5]}.{d[5:10]} {d[10:15]}.{d[15:21]} {d[21:26]}.{d[26:32]} "
        f"{d[32]} {d[33:]}"
    )


def _due_date(factor: int, reference: date) -> date | None:
    # Fator 0 = sem vencimento. Os fatores de 1 a 999 só existiram no 1º ciclo
    # (antes de 03/07/2000). Os de 1000 a 9999 se repetem a cada 9.000 dias: a
    # data escolhida é a do ciclo mais próximo de ``reference`` (empate vai para
    # o ciclo mais novo). Essa regra é do projeto: a Febraban não publica uma.
    if factor == 0:
        return None
    first = _FACTOR_BASE.toordinal() + factor
    cycles = 0
    if factor >= _FACTOR_FIRST_RESTART:
        distance = reference.toordinal() - first
        cycles = max(0, (distance + _FACTOR_CYCLE // 2) // _FACTOR_CYCLE)
    ordinal = first + cycles * _FACTOR_CYCLE
    if ordinal > date.max.toordinal():
        ordinal -= _FACTOR_CYCLE  # referência perto de 9999: ciclo anterior.
    return date.fromordinal(ordinal)


def parse(value: str, *, reference: date) -> BoletoInfo:
    """Lê banco, moeda, valor e vencimento de um boleto de cobrança.

    Confere o boleto como :func:`validate` (e lança as mesmas exceções) e
    devolve os campos de posição fixa. O campo livre, que cada banco define,
    não é devolvido.

    O fator de vencimento tem 4 dígitos e se repete a cada 9.000 dias (o 1000
    foi 22/02/2025 e será 13/10/2049), então o mesmo número pode ser mais de uma
    data. ``reference`` diz de quando se está olhando o boleto (por exemplo,
    ``date.today()``): vale a data do ciclo mais próxima dela. A função não
    lê o relógio, para dar sempre a mesma resposta (ADR 0036). A regra de
    escolha é do projeto, sem fonte oficial.

    Args:
        value: Linha digitável ou código de barras, com ou sem separadores.
        reference: Data de referência, só por nome.

    Returns:
        Um :class:`BoletoInfo` com banco, moeda, valor e vencimento.

    Raises:
        TypeError: Se ``value`` não for ``str`` ou ``reference`` não for
            ``date``.
        InvalidFormat: Se tiver caracteres não permitidos, mais de 64
            caracteres ou começar com 8 (arrecadação, não suportada).
        InvalidLength: Se não tiver 44 nem 47 dígitos.
        InvalidChecksum: Se algum dígito verificador não conferir.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso, como :func:`validate`;
        a escolha do ciclo é aritmética de inteiros, sem laço.

    Examples:
        >>> from datetime import date
        >>> linha = "10499.00127 00200.001287 70000.000128 1 10990000016000"
        >>> parse(linha, reference=date(2000, 10, 1))
        BoletoInfo(bank='104', currency='9', amount=Decimal('160.00'), due_date=datetime.date(2000, 10, 10))
        >>> parse(linha, reference=date(2026, 12, 18)).due_date
        datetime.date(2025, 6, 1)
    """  # noqa: E501 - a saída do doctest precisa ficar numa linha.
    if not isinstance(reference, date):  # pyright: ignore[reportUnnecessaryIsInstance]
        raise TypeError("reference deve ser date.")
    digits = validate(value)
    if len(digits) == _LINHA_LENGTH:
        digits = _barcode_from_linha(digits)
    cents = int(digits[9:19])
    return BoletoInfo(
        bank=digits[0:3],
        currency=digits[3],
        amount=Decimal(cents).scaleb(-2) if cents else None,
        due_date=_due_date(int(digits[5:9]), reference),
    )
