"""Certidão (matrícula de 32 dígitos): validação, formatação e geração.

Desde 2010 toda certidão do Registro Civil das Pessoas Naturais (nascimento,
casamento, óbito e as demais) traz uma **matrícula** de 32 dígitos, que
identifica o registro. Por isso o módulo vale para todas as certidões, não só
para a de nascimento.

Estrutura (Provimento CNJ 149/2023, Art. 473, na redação do Provimento CNJ
182/2024): código nacional da serventia (6 dígitos), código do acervo (2), código
``55`` do registro civil (2), ano do registro (4), tipo do livro (1: de 1 a 7),
número do livro (5), da folha (3) e do termo (7), e 2 dígitos verificadores (DV).
https://www.legjur.com/legislacao/art/out_2026020900001492023-473

**Sem fonte oficial:** o CNJ e a Arpen só publicam um programa que calcula o DV,
não o algoritmo. O cálculo abaixo (módulo 11 com pesos cíclicos de 0 a 10; resto
maior que 9 vira 1) foi escrito a partir do ``validate-docbr`` (``Certidao.py``),
a única implementação aberta que encontrei, e **não foi conferido** com uma
certidão real nem com uma segunda biblioteca. A máscara
``000000.00.00.0000.0.00000.000.0000000-00`` só separa os campos oficiais. Ver o
``README_DETAILED.md``.

Examples:
    >>> from pybrdocs import certidao
    >>> certidao.is_valid("10453901552013100012021000012321")
    True
    >>> certidao.format("10453901552013100012021000012321")
    '104539.01.55.2013.1.00012.021.0000123-21'
"""

from __future__ import annotations

import random

from ._utils import check_input, is_well_formed, only_digits
from .exceptions import InvalidChecksum, InvalidFormat, InvalidLength

__all__ = ["format", "generate", "is_valid", "validate"]

_LENGTH = 32
_BASE_LENGTH = 30
_SERVICE_CODE = "55"
_SERVICE_START = 8
_BOOK_TYPE_INDEX = 14
_MAX_BOOK_TYPE = 7
# Anos usados por generate: a matrícula de 32 dígitos existe desde 2010.
_FIRST_YEAR = 2010
_LAST_YEAR = 2026


def _weights(size: int) -> tuple[int, ...]:
    # O 1º peso é 32 - size e sobe de 1 em 1 até 10, depois volta a 0:
    # (32 - size + i) % 11 faz exatamente isso. Para 30 dígitos a lista é
    # 2, 3, ..., 10, 0, 1, 2, ...; para 31, 1, 2, ..., 10, 0, 1, ...
    start = _LENGTH - size
    return tuple((start + i) % 11 for i in range(size))


_FIRST_WEIGHTS = _weights(_BASE_LENGTH)
_SECOND_WEIGHTS = _weights(_BASE_LENGTH + 1)


def _digit(digits: str, weights: tuple[int, ...]) -> str:
    rest = sum(int(d) * w for d, w in zip(digits, weights, strict=True)) % 11
    # Resto 10 (o único acima de 9) vira 1, como no validate-docbr. Sem fonte
    # oficial.
    return str(1 if rest > 9 else rest)


def _check_digits(base: str) -> str:
    first = _digit(base, _FIRST_WEIGHTS)
    return first + _digit(base + first, _SECOND_WEIGHTS)


def _digits(value: str) -> str:
    # Parte comum de format e validate: confere tipo, tamanho e caracteres
    # (ADR 0008) e a quantidade de dígitos.
    digits = only_digits(check_input(value, "Certidão"))
    if len(digits) != _LENGTH:
        # A mensagem não repete o valor recebido (LGPD, ADR 0006).
        raise InvalidLength(
            f"Certidão deve ter {_LENGTH} dígitos, mas a entrada tem {len(digits)}."
        )
    return digits


def _service_ok(digits: str) -> bool:
    return digits[_SERVICE_START : _SERVICE_START + 2] == _SERVICE_CODE


def _book_type_ok(digits: str) -> bool:
    return 1 <= int(digits[_BOOK_TYPE_INDEX]) <= _MAX_BOOK_TYPE


def validate(value: str) -> str:
    """Confere a matrícula da certidão e diz o motivo se for inválida.

    Faz as mesmas checagens de :func:`is_valid`, mas em vez de ``False``
    lança uma exceção que explica o problema. As mensagens nunca repetem o
    valor recebido.

    Args:
        value: Matrícula, com ou sem pontos, hífen e espaços.

    Returns:
        Os 32 dígitos, sem separadores (a forma que se guarda no banco).

    Raises:
        TypeError: Se ``value`` não for ``str``.
        InvalidFormat: Se tiver caracteres não permitidos, mais de 64
            caracteres, o código do serviço diferente de 55 ou o tipo do
            livro fora de 1 a 7.
        InvalidLength: Se não tiver exatamente 32 dígitos.
        InvalidChecksum: Se os dígitos verificadores não conferirem.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso, pelo mesmo motivo de
        :func:`is_valid`: o tamanho é limitado a ``MAX_INPUT_LENGTH`` (64)
        antes de qualquer varredura e o cálculo percorre 30 e 31 dígitos.

    Examples:
        >>> validate("104539.01.55.2013.1.00012.021.0000123-21")
        '10453901552013100012021000012321'
        >>> validate("10453901552013100012021000012322")
        Traceback (most recent call last):
            ...
        pybrdocs.exceptions.InvalidChecksum: Certidão com dígito verificador incorreto.
    """
    digits = _digits(value)
    if not _service_ok(digits):
        raise InvalidFormat("Certidão inválida: o código do serviço deve ser 55.")
    if not _book_type_ok(digits):
        raise InvalidFormat("Certidão inválida: o tipo do livro deve ir de 1 a 7.")
    if digits[_BASE_LENGTH:] != _check_digits(digits[:_BASE_LENGTH]):
        raise InvalidChecksum("Certidão com dígito verificador incorreto.")
    return digits


def is_valid(value: object) -> bool:
    """Diz se a matrícula da certidão é válida.

    Aceita a matrícula com ou sem pontos, hífen e espaços. Por segurança,
    recusa entradas com outros caracteres (letras, HTML, quebras de linha) ou
    com mais de 64 caracteres. Nunca lança exceção: qualquer entrada inválida,
    inclusive de outro tipo, retorna ``False``. Não diz se o registro existe.

    Args:
        value: Matrícula de 32 dígitos.

    Returns:
        ``True`` se a matrícula tem 32 dígitos, o código do serviço é 55, o
        tipo do livro vai de 1 a 7 e os dois dígitos verificadores conferem.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso. O tamanho da entrada
        é limitado a ``MAX_INPUT_LENGTH`` (64) antes de qualquer processamento,
        e o cálculo percorre 30 e 31 dígitos (quantidade fixa).

    Examples:
        >>> is_valid("10453901552013100012021000012321")
        True
        >>> is_valid("10453901552013100012021000012322")
        False
        >>> is_valid(None)
        False
    """
    if not isinstance(value, str) or not is_well_formed(value):
        return False
    digits = only_digits(value)
    if len(digits) != _LENGTH or not _service_ok(digits) or not _book_type_ok(digits):
        return False
    return digits[_BASE_LENGTH:] == _check_digits(digits[:_BASE_LENGTH])


def format(value: str) -> str:  # noqa: A001 - nome escolhido para a API.
    """Formata a matrícula em campos separados por pontos e hífen.

    O formato é ``000000.00.00.0000.0.00000.000.0000000-00`` (serventia,
    acervo, serviço, ano, tipo do livro, livro, folha, termo e DV). Só confere
    a quantidade de dígitos; não confere o código do serviço, o tipo do livro
    nem os dígitos verificadores. Use :func:`is_valid` antes se precisar dessa
    garantia. Não encontrei máscara oficial: esta só separa os campos oficiais.

    Args:
        value: Matrícula com ou sem separadores.

    Returns:
        A matrícula no formato ``000000.00.00.0000.0.00000.000.0000000-00``.

    Raises:
        TypeError: Se ``value`` não for ``str``.
        ValueError: Se a entrada não tiver exatamente 32 dígitos, tiver
            caracteres além de dígitos, espaços, ``.``, ``-`` e ``/``, ou
            mais de 64 caracteres. Na prática é uma subclasse
            (:class:`~pybrdocs.exceptions.InvalidLength` ou
            :class:`~pybrdocs.exceptions.InvalidFormat`).

    Note:
        Complexidade: tempo e espaço O(1) no pior caso. O tamanho da entrada
        é limitado a ``MAX_INPUT_LENGTH`` (64) antes de qualquer
        processamento.

    Examples:
        >>> format("10453901552013100012021000012321")
        '104539.01.55.2013.1.00012.021.0000123-21'
        >>> format("123")
        Traceback (most recent call last):
            ...
        pybrdocs.exceptions.InvalidLength: Certidão deve ter 32 dígitos, mas a entrada tem 3.
    """  # noqa: E501 - a saída do doctest precisa ficar numa linha.
    d = _digits(value)
    return (
        f"{d[:6]}.{d[6:8]}.{d[8:10]}.{d[10:14]}.{d[14]}."
        f"{d[15:20]}.{d[20:23]}.{d[23:30]}-{d[30:]}"
    )


def generate(masked: bool = False, rng: random.Random | None = None) -> str:
    """Gera uma matrícula de certidão válida para testes.

    A matrícula é matematicamente válida, mas é aleatória: pode, por acaso,
    coincidir com a de um registro real. Use só em testes e dados fictícios.
    O ano vai de 2010 a 2026 e o tipo do livro, de 1 a 7.

    Args:
        masked: Se ``True``, devolve no formato
            ``000000.00.00.0000.0.00000.000.0000000-00``.
        rng: Gerador ``random.Random`` opcional, para resultados
            reproduzíveis. Se omitido, usa o gerador global do módulo
            ``random``.

    Returns:
        Uma matrícula válida, com 32 dígitos (ou 40 caracteres, se ``masked``).

    Note:
        Complexidade: tempo e espaço O(1), sem nova tentativa: qualquer
        sorteio de serventia, ano, livro, folha e termo forma uma base
        válida, e o cálculo percorre 30 e 31 dígitos (quantidade fixa).

    Examples:
        >>> import random
        >>> generate(rng=random.Random(2026))
        '12490641552026584829880172196025'
        >>> is_valid(generate())
        True
    """
    source = rng or random
    base = (
        f"{source.randint(0, 999_999):06d}"  # serventia
        f"{source.randint(1, 99):02d}"  # acervo (01 é o acervo próprio)
        f"{_SERVICE_CODE}"
        f"{source.randint(_FIRST_YEAR, _LAST_YEAR):04d}"
        f"{source.randint(1, _MAX_BOOK_TYPE)}"
        f"{source.randint(0, 99_999):05d}"  # livro
        f"{source.randint(0, 999):03d}"  # folha
        f"{source.randint(0, 9_999_999):07d}"  # termo
    )
    number = base + _check_digits(base)
    return format(number) if masked else number
