"""PIS/PASEP/NIS/NIT: validação, formatação e geração.

PIS, PASEP, NIS e NIT são nomes do mesmo número de 11 dígitos: 10 de base e 1
dígito verificador (DV), calculado pelo módulo 11. Por isso um só módulo,
``pis``, cobre os quatro.

Fonte: não encontrei uma especificação oficial publicada (Caixa, Dataprev,
INSS ou eSocial) com o cálculo do DV. Os pesos e a regra abaixo foram escritos
de memória e conferidos contra duas bibliotecas independentes, o
``validate-docbr`` (``PIS.py``) e o ``brutils`` (``pis.py``), que dão o mesmo
resultado em milhares de números. Sem fonte oficial, como o CPF e o CEP; ver o
``README_DETAILED.md``.

Examples:
    >>> from pybrdocs import pis
    >>> pis.is_valid("158.81399.86-6")
    True
    >>> pis.format("15881399866")
    '158.81399.86-6'
"""

from __future__ import annotations

import random

from ._utils import check_input, is_well_formed, only_digits
from .exceptions import InvalidChecksum, InvalidFormat, InvalidLength

__all__ = ["format", "generate", "is_valid", "validate"]

_LENGTH = 11
_BASE_LENGTH = 10
# Pesos aplicados da esquerda para a direita nos 10 dígitos da base. Escrito
# de memória; igual ao do validate-docbr e ao do brutils.
_WEIGHTS = (3, 2, 9, 8, 7, 6, 5, 4, 3, 2)


def _check_digit(base: str) -> str:
    total = sum(int(d) * w for d, w in zip(base, _WEIGHTS, strict=True))
    rest = total % 11
    # Resto 0 ou 1 daria DV 11 ou 10: nesses casos o DV é 0.
    return str(0 if rest < 2 else 11 - rest)


def _digits(value: str) -> str:
    # Parte comum de format e validate: confere tipo, tamanho e caracteres
    # (ADR 0008) e a quantidade de dígitos.
    digits = only_digits(check_input(value, "PIS"))
    if len(digits) != _LENGTH:
        # A mensagem não repete o valor recebido (LGPD, ADR 0006).
        raise InvalidLength(
            f"PIS deve ter {_LENGTH} dígitos, mas a entrada tem {len(digits)}."
        )
    return digits


def validate(value: str) -> str:
    """Confere o PIS/PASEP/NIS/NIT e diz o motivo se for inválido.

    Faz as mesmas checagens de :func:`is_valid`, mas em vez de ``False``
    lança uma exceção que explica o problema. As mensagens nunca repetem o
    valor recebido.

    Args:
        value: Número com ou sem máscara.

    Returns:
        Os 11 dígitos, sem máscara (a forma que se guarda no banco).

    Raises:
        TypeError: Se ``value`` não for ``str``.
        InvalidFormat: Se tiver caracteres não permitidos, mais de 64
            caracteres ou todos os dígitos iguais.
        InvalidLength: Se não tiver exatamente 11 dígitos.
        InvalidChecksum: Se o dígito verificador não conferir.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso, pelo mesmo motivo de
        :func:`is_valid`: o tamanho é limitado a ``MAX_INPUT_LENGTH`` (64)
        antes de qualquer varredura e o cálculo percorre 10 dígitos.

    Examples:
        >>> validate("158.81399.86-6")
        '15881399866'
        >>> validate("158.81399.86-7")
        Traceback (most recent call last):
            ...
        pybrdocs.exceptions.InvalidChecksum: PIS com dígito verificador incorreto.
    """
    digits = _digits(value)
    if digits == digits[0] * _LENGTH:
        raise InvalidFormat("PIS inválido: todos os dígitos são iguais.")
    if digits[_BASE_LENGTH:] != _check_digit(digits[:_BASE_LENGTH]):
        raise InvalidChecksum("PIS com dígito verificador incorreto.")
    return digits


def is_valid(value: object) -> bool:
    """Diz se o PIS/PASEP/NIS/NIT é válido.

    Aceita o número com ou sem máscara e com espaços. Por segurança, recusa
    entradas com outros caracteres (letras, HTML, quebras de linha) ou com
    mais de 64 caracteres. Nunca lança exceção: qualquer entrada inválida,
    inclusive de outro tipo, retorna ``False``.

    Args:
        value: Número, por exemplo ``"158.81399.86-6"`` ou ``"15881399866"``.

    Returns:
        ``True`` se o número tem 11 dígitos, não tem todos os dígitos iguais e
        o dígito verificador confere.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso. O tamanho da entrada
        é limitado a ``MAX_INPUT_LENGTH`` (64) antes de qualquer processamento,
        e o cálculo do dígito verificador percorre 10 dígitos (quantidade
        fixa).

    Examples:
        >>> is_valid("158.81399.86-6")
        True
        >>> is_valid("158 81399 86 6")
        True
        >>> is_valid("158.81399.86-7")
        False
        >>> is_valid("111.11111.11-1")
        False
        >>> is_valid(None)
        False
    """
    if not isinstance(value, str) or not is_well_formed(value):
        return False
    digits = only_digits(value)
    # Todos os dígitos iguais passam no cálculo (000.00000.00-0 dá DV 0), mas
    # não são números emitidos. Decisão minha, sem fonte oficial; o
    # validate-docbr também recusa, o brutils aceita.
    if len(digits) != _LENGTH or digits == digits[0] * _LENGTH:
        return False
    return digits[_BASE_LENGTH:] == _check_digit(digits[:_BASE_LENGTH])


def format(value: str) -> str:  # noqa: A001 - nome escolhido para a API.
    """Formata o número como ``000.00000.00-0``.

    Só confere a quantidade de dígitos; não confere o dígito verificador. Use
    :func:`is_valid` antes se precisar dessa garantia.

    Args:
        value: Número com ou sem máscara.

    Returns:
        O número com a máscara ``000.00000.00-0``.

    Raises:
        TypeError: Se ``value`` não for ``str``.
        ValueError: Se a entrada não tiver exatamente 11 dígitos, tiver
            caracteres além de dígitos, espaços, ``.``, ``-`` e ``/``, ou
            mais de 64 caracteres.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso. O tamanho da entrada
        é limitado a ``MAX_INPUT_LENGTH`` (64) antes de qualquer
        processamento.

    Examples:
        >>> format("15881399866")
        '158.81399.86-6'
        >>> format("123")
        Traceback (most recent call last):
            ...
        pybrdocs.exceptions.InvalidLength: PIS deve ter 11 dígitos, mas a entrada tem 3.
    """
    digits = _digits(value)
    return f"{digits[:3]}.{digits[3:8]}.{digits[8:10]}-{digits[10:]}"


def generate(masked: bool = False, rng: random.Random | None = None) -> str:
    """Gera um PIS/PASEP/NIS/NIT válido para testes.

    O número é matematicamente válido, mas é aleatório: não foi emitido para
    você e pode, por acaso, coincidir com o de uma pessoa real. Use só em
    testes e dados fictícios.

    Args:
        masked: Se ``True``, devolve com a máscara ``000.00000.00-0``.
        rng: Gerador ``random.Random`` opcional, para resultados
            reproduzíveis. Se omitido, usa o gerador global do módulo
            ``random``.

    Returns:
        Um número válido.

    Note:
        Complexidade: tempo esperado e espaço O(1). Cada tentativa faz 10
        sorteios e 1 cálculo de dígito verificador (quantidade fixa). Só se
        repete quando a base tem os 10 dígitos iguais, com probabilidade de
        10^-9; o número esperado de tentativas é praticamente 1 (distribuição
        geométrica, sem limite superior no pior caso).

    Examples:
        >>> import random
        >>> generate(rng=random.Random(2026))
        '15881399866'
        >>> is_valid(generate(masked=True))
        True
    """
    source = rng or random
    while True:
        base = "".join(str(source.randint(0, 9)) for _ in range(_BASE_LENGTH))
        if base == base[0] * _BASE_LENGTH:
            continue
        number = base + _check_digit(base)
        return format(number) if masked else number
