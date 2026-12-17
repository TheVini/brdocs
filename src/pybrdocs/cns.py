"""CNS (Cartão Nacional de Saúde, "Cartão SUS"): validação, formatação e geração.

O CNS tem 15 dígitos e dois tipos, que se reconhecem pelo primeiro dígito:

* **definitivo** (começa com 1 ou 2): os 11 primeiros dígitos são o PIS/NIT da
  pessoa, seguidos de ``000`` ou ``001`` e de 1 dígito verificador (DV);
* **provisório** (começa com 7, 8 ou 9): a soma dos 15 dígitos, multiplicados
  pelos pesos de 15 a 1, é divisível por 11.

Fonte: o documento "Algoritmos Aplicativo de carga SIB-XML", da ANS, traz o
cálculo das duas formas (pesos de 15 a 5 nos 11 primeiros dígitos, módulo 11,
e o ``001`` quando o DV daria 10; pesos de 15 a 1 e resto 0 no provisório).
https://www.gov.br/ans/pt-br/arquivos/assuntos/espaco-da-operadora-de-plano-de-saude/aplicativos-ans/sib/sibalgoritmosxml1002072026.pdf

**Sem fonte oficial:** a ANS não diz que o 1º dígito deve ser 1, 2, 7, 8 ou
9. Essa regra e a máscara ``000 0000 0000 0000`` vêm do ``validate-docbr``
(``CNS.py``); o Ministério da Saúde e o DataSUS não publicam, até onde achei,
uma especificação. Ver o ``README_DETAILED.md``.

Examples:
    >>> from pybrdocs import cns
    >>> cns.is_valid("158 8139 9869 0000")
    True
    >>> cns.format("158813998690000")
    '158 8139 9869 0000'
"""

from __future__ import annotations

import random

from ._utils import check_input, is_well_formed, only_digits
from .exceptions import InvalidChecksum, InvalidFormat, InvalidLength

__all__ = ["format", "generate", "is_valid", "validate"]

_LENGTH = 15
_PIS_LENGTH = 11
_DEFINITIVE_FIRST = "12"
_PROVISIONAL_FIRST = "789"
# Pesos de 15 a 1, da esquerda para a direita.
_WEIGHTS = tuple(range(15, 0, -1))


def _weighted_sum(digits: str) -> int:
    return sum(int(d) * w for d, w in zip(digits, _WEIGHTS, strict=False))


def _definitive_tail(pis: str) -> str:
    # Os 4 últimos dígitos do CNS definitivo: "000" ou "001" e o DV.
    total = _weighted_sum(pis)
    dv = 11 - total % 11
    if dv == 11:
        return "0000"
    if dv == 10:
        # Com DV 10, soma-se 2 e o sufixo vira "001".
        return f"001{11 - (total + 2) % 11}"
    return f"000{dv}"


def _is_correct(digits: str) -> bool:
    if digits[0] in _DEFINITIVE_FIRST:
        return digits[_PIS_LENGTH:] == _definitive_tail(digits[:_PIS_LENGTH])
    return _weighted_sum(digits) % 11 == 0


def _digits(value: str) -> str:
    # Parte comum de format e validate: confere tipo, tamanho e caracteres
    # (ADR 0008) e a quantidade de dígitos.
    digits = only_digits(check_input(value, "CNS"))
    if len(digits) != _LENGTH:
        # A mensagem não repete o valor recebido (LGPD, ADR 0006).
        raise InvalidLength(
            f"CNS deve ter {_LENGTH} dígitos, mas a entrada tem {len(digits)}."
        )
    return digits


def _first_is_known(digits: str) -> bool:
    return digits[0] in _DEFINITIVE_FIRST + _PROVISIONAL_FIRST


def validate(value: str) -> str:
    """Confere o CNS e diz o motivo se for inválido.

    Faz as mesmas checagens de :func:`is_valid`, mas em vez de ``False``
    lança uma exceção que explica o problema. As mensagens nunca repetem o
    valor recebido.

    Args:
        value: Número do CNS, com ou sem espaços.

    Returns:
        Os 15 dígitos, sem separadores (a forma que se guarda no banco).

    Raises:
        TypeError: Se ``value`` não for ``str``.
        InvalidFormat: Se tiver caracteres não permitidos, mais de 64
            caracteres ou não começar com 1, 2, 7, 8 ou 9.
        InvalidLength: Se não tiver exatamente 15 dígitos.
        InvalidChecksum: Se o dígito verificador não conferir.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso, pelo mesmo motivo de
        :func:`is_valid`: o tamanho é limitado a ``MAX_INPUT_LENGTH`` (64)
        antes de qualquer varredura e o cálculo percorre 15 dígitos.

    Examples:
        >>> validate("898 0000 0000 0000")
        Traceback (most recent call last):
            ...
        pybrdocs.exceptions.InvalidChecksum: CNS com dígito verificador incorreto.
    """
    digits = _digits(value)
    if not _first_is_known(digits):
        raise InvalidFormat("CNS inválido: deve começar com 1, 2, 7, 8 ou 9.")
    if not _is_correct(digits):
        raise InvalidChecksum("CNS com dígito verificador incorreto.")
    return digits


def is_valid(value: object) -> bool:
    """Diz se o CNS (definitivo ou provisório) é válido.

    Aceita o número com ou sem espaços. Por segurança, recusa entradas com
    outros caracteres (letras, HTML, quebras de linha) ou com mais de 64
    caracteres. Nunca lança exceção: qualquer entrada inválida, inclusive de
    outro tipo, retorna ``False``. Não diz se o cartão existe ou está ativo.

    Args:
        value: Número do CNS, por exemplo ``"158 8139 9869 0000"``.

    Returns:
        ``True`` se o número tem 15 dígitos, começa com 1, 2, 7, 8 ou 9 e o
        dígito verificador (ou a soma ponderada, no provisório) confere.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso. O tamanho da entrada
        é limitado a ``MAX_INPUT_LENGTH`` (64) antes de qualquer processamento,
        e o cálculo percorre 15 dígitos (quantidade fixa).

    Examples:
        >>> is_valid("158 8139 9869 0000")
        True
        >>> is_valid("158 8139 9869 0001")
        False
        >>> is_valid("")
        False
        >>> is_valid(None)
        False
    """
    if not isinstance(value, str) or not is_well_formed(value):
        return False
    digits = only_digits(value)
    if len(digits) != _LENGTH or not _first_is_known(digits):
        return False
    return _is_correct(digits)


def format(value: str) -> str:  # noqa: A001 - nome escolhido para a API.
    """Formata o CNS em grupos ``000 0000 0000 0000``.

    Só confere a quantidade de dígitos; não confere o primeiro dígito nem o
    dígito verificador. Use :func:`is_valid` antes se precisar dessa garantia.
    Não encontrei máscara oficial: esta é a do ``validate-docbr``.

    Args:
        value: Número com ou sem espaços.

    Returns:
        O número no formato ``000 0000 0000 0000``.

    Raises:
        TypeError: Se ``value`` não for ``str``.
        ValueError: Se a entrada não tiver exatamente 15 dígitos, tiver
            caracteres além de dígitos, espaços, ``.``, ``-`` e ``/``, ou
            mais de 64 caracteres. Na prática é uma subclasse
            (:class:`~pybrdocs.exceptions.InvalidLength` ou
            :class:`~pybrdocs.exceptions.InvalidFormat`).

    Note:
        Complexidade: tempo e espaço O(1) no pior caso. O tamanho da entrada
        é limitado a ``MAX_INPUT_LENGTH`` (64) antes de qualquer
        processamento.

    Examples:
        >>> format("158813998690000")
        '158 8139 9869 0000'
        >>> format("123")
        Traceback (most recent call last):
            ...
        pybrdocs.exceptions.InvalidLength: CNS deve ter 15 dígitos, mas a entrada tem 3.
    """
    digits = _digits(value)
    return f"{digits[:3]} {digits[3:7]} {digits[7:11]} {digits[11:]}"


def generate(masked: bool = False, rng: random.Random | None = None) -> str:
    """Gera um CNS válido para testes (definitivo ou provisório).

    O número é matematicamente válido, mas é aleatório: pode, por acaso,
    coincidir com o de uma pessoa real. Use só em testes e dados fictícios.

    Args:
        masked: Se ``True``, devolve no formato ``000 0000 0000 0000``.
        rng: Gerador ``random.Random`` opcional, para resultados
            reproduzíveis. Se omitido, usa o gerador global do módulo
            ``random``.

    Returns:
        Um CNS válido, com 15 dígitos (ou 18 caracteres, se ``masked``).

    Note:
        Complexidade: tempo esperado e espaço O(1). Cada tentativa faz até 15
        sorteios e um cálculo de 15 dígitos (quantidade fixa). No provisório,
        a tentativa se repete quando o dígito final daria 10 (probabilidade
        1/11 por tentativa; número esperado de tentativas 1,1, distribuição
        geométrica, sem limite superior no pior caso).

    Examples:
        >>> import random
        >>> generate(rng=random.Random(2026))
        '158813998690000'
        >>> is_valid(generate())
        True
    """
    source = rng or random
    while True:
        first = source.choice(_DEFINITIVE_FIRST + _PROVISIONAL_FIRST)
        if first in _DEFINITIVE_FIRST:
            pis = first + "".join(str(source.randint(0, 9)) for _ in range(10))
            number = pis + _definitive_tail(pis)
            break
        body = first + "".join(str(source.randint(0, 9)) for _ in range(13))
        # O último peso é 1: o dígito final completa a soma até um múltiplo de 11.
        last = -_weighted_sum(body) % 11
        if last < 10:
            number = body + str(last)
            break
    return format(number) if masked else number
