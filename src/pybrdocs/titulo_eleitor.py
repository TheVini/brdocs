"""Título de eleitor (número de inscrição eleitoral): validação, formatação e geração.

O número de inscrição tem 12 dígitos: 8 sequenciais, 2 da unidade da
Federação de origem (de 01 a 28) e 2 dígitos verificadores (DV), calculados
pelo módulo 11.

Fonte oficial da estrutura: Resolução TSE nº 23.659/2021, Art. 36, parágrafo
único: o número "será composto por até 12 algarismos", sendo "os oito
primeiros algarismos sequenciados", "os dois algarismos seguintes
representativos da unidade da Federação de origem da inscrição" (01 a 27 para
os estados e o Distrito Federal, 28 para o exterior, ``ZZ``) e "os dois últimos
algarismos [...] dígitos verificadores, determinados com base no Módulo 11".
https://www.tse.jus.br/legislacao/compilada/res/2021/resolucao-no-23-659-de-26-de-outubro-de-2021

A resolução **não traz os pesos nem o tratamento dos restos 0 e 10**. Essa
parte foi escrita de memória e conferida contra o ``brutils``
(``voter_id.py``) e o ``validate-docbr`` (``TituloEleitoral.py``). As duas
bibliotecas divergem num ponto: o ``brutils`` (e a Wikipédia, que cita uma
página pessoal) faz uma exceção para São Paulo e Minas Gerais, em que resto 0
dá DV 1; o ``validate-docbr`` segue só a resolução e dá DV 0. Aqui vale a
exceção, mas ela **não tem fonte oficial**. Ver o ``README_DETAILED.md``.

Examples:
    >>> from pybrdocs import titulo_eleitor
    >>> titulo_eleitor.is_valid("6908 4709 2828")
    True
    >>> titulo_eleitor.format("690847092828")
    '6908 4709 2828'
"""

from __future__ import annotations

import random

from ._utils import check_input, is_well_formed, only_digits
from .exceptions import InvalidChecksum, InvalidFormat, InvalidLength

__all__ = ["format", "generate", "is_valid", "validate"]

_LENGTH = 12
_SEQUENCE_LENGTH = 8
_UF_END = 10
# Códigos de UF da resolução: 01 (São Paulo) a 27 (Tocantins) e 28 (exterior).
_MIN_UF = 1
_MAX_UF = 28
# São Paulo (01) e Minas Gerais (02): resto 0 dá DV 1. Sem fonte oficial.
_SP_MG = ("01", "02")
# Pesos escritos de memória; iguais aos do brutils e do validate-docbr.
_FIRST_WEIGHTS = (2, 3, 4, 5, 6, 7, 8, 9)
_SECOND_WEIGHTS = (7, 8, 9)


def _digit_from(total: int, uf: str) -> int:
    rest = total % 11
    if rest == 10:
        return 0
    if rest == 0 and uf in _SP_MG:
        return 1
    return rest


def _check_digits(base: str) -> str:
    # base: os 10 primeiros dígitos (8 sequenciais + 2 da UF).
    uf = base[_SEQUENCE_LENGTH:_UF_END]
    first = _digit_from(
        sum(
            int(d) * w
            for d, w in zip(base[:_SEQUENCE_LENGTH], _FIRST_WEIGHTS, strict=True)
        ),
        uf,
    )
    # O 2º DV usa os 2 dígitos da UF e o 1º DV.
    second = _digit_from(
        sum(int(d) * w for d, w in zip(uf + str(first), _SECOND_WEIGHTS, strict=True)),
        uf,
    )
    return f"{first}{second}"


def _digits(value: str) -> str:
    # Parte comum de format e validate: confere tipo, tamanho e caracteres
    # (ADR 0008) e a quantidade de dígitos.
    digits = only_digits(check_input(value, "Título de eleitor"))
    if len(digits) != _LENGTH:
        # A mensagem não repete o valor recebido (LGPD, ADR 0006).
        raise InvalidLength(
            f"Título de eleitor deve ter {_LENGTH} dígitos, "
            f"mas a entrada tem {len(digits)}."
        )
    return digits


def _uf_is_known(digits: str) -> bool:
    return _MIN_UF <= int(digits[_SEQUENCE_LENGTH:_UF_END]) <= _MAX_UF


def validate(value: str) -> str:
    """Confere o título de eleitor e diz o motivo se for inválido.

    Faz as mesmas checagens de :func:`is_valid`, mas em vez de ``False``
    lança uma exceção que explica o problema. As mensagens nunca repetem o
    valor recebido.

    Args:
        value: Número de inscrição, com ou sem espaços.

    Returns:
        Os 12 dígitos, sem separadores (a forma que se guarda no banco).

    Raises:
        TypeError: Se ``value`` não for ``str``.
        InvalidFormat: Se tiver caracteres não permitidos, mais de 64
            caracteres ou um código de UF fora de 01 a 28.
        InvalidLength: Se não tiver exatamente 12 dígitos.
        InvalidChecksum: Se os dígitos verificadores não conferirem.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso, pelo mesmo motivo de
        :func:`is_valid`: o tamanho é limitado a ``MAX_INPUT_LENGTH`` (64)
        antes de qualquer varredura e o cálculo percorre 10 dígitos.

    Examples:
        >>> validate("6908 4709 2828")
        '690847092828'
        >>> validate("690847092829")
        Traceback (most recent call last):
            ...
        pybrdocs.exceptions.InvalidChecksum: Título de eleitor com dígito verificador incorreto.
    """  # noqa: E501 - a saída do doctest precisa ficar numa linha.
    digits = _digits(value)
    if not _uf_is_known(digits):
        raise InvalidFormat(
            "Título de eleitor inválido: o código da UF deve ir de 01 a 28."
        )
    if digits[_UF_END:] != _check_digits(digits[:_UF_END]):
        raise InvalidChecksum("Título de eleitor com dígito verificador incorreto.")
    return digits


def is_valid(value: object) -> bool:
    """Diz se o número de inscrição do título de eleitor é válido.

    Aceita o número com ou sem espaços. Por segurança, recusa entradas com
    outros caracteres (letras, HTML, quebras de linha) ou com mais de 64
    caracteres. Nunca lança exceção: qualquer entrada inválida, inclusive de
    outro tipo, retorna ``False``. Não diz se o título existe ou está ativo.

    Args:
        value: Número de inscrição, por exemplo ``"6908 4709 2828"``.

    Returns:
        ``True`` se o número tem 12 dígitos, o código da UF vai de 01 a 28 e
        os dois dígitos verificadores conferem.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso. O tamanho da entrada
        é limitado a ``MAX_INPUT_LENGTH`` (64) antes de qualquer processamento,
        e o cálculo dos dígitos verificadores percorre 10 dígitos (quantidade
        fixa).

    Examples:
        >>> is_valid("690847092828")
        True
        >>> is_valid("6908 4709 2828")
        True
        >>> is_valid("690847092829")
        False
        >>> is_valid("690847090028")
        False
        >>> is_valid(None)
        False
    """
    if not isinstance(value, str) or not is_well_formed(value):
        return False
    digits = only_digits(value)
    if len(digits) != _LENGTH or not _uf_is_known(digits):
        return False
    return digits[_UF_END:] == _check_digits(digits[:_UF_END])


def format(value: str) -> str:  # noqa: A001 - nome escolhido para a API.
    """Formata o número de inscrição em três grupos de quatro dígitos.

    Só confere a quantidade de dígitos; não confere o código da UF nem os
    dígitos verificadores. Use :func:`is_valid` antes se precisar dessa
    garantia. Não encontrei máscara oficial: os três grupos de quatro são o
    uso mais comum, e o ``brutils`` agrupa em 4, 4, 2 e 2.

    Args:
        value: Número com ou sem espaços.

    Returns:
        O número no formato ``0000 0000 0000``.

    Raises:
        TypeError: Se ``value`` não for ``str``.
        ValueError: Se a entrada não tiver exatamente 12 dígitos, tiver
            caracteres além de dígitos, espaços, ``.``, ``-`` e ``/``, ou
            mais de 64 caracteres. Na prática é uma subclasse
            (:class:`~pybrdocs.exceptions.InvalidLength` ou
            :class:`~pybrdocs.exceptions.InvalidFormat`).

    Note:
        Complexidade: tempo e espaço O(1) no pior caso. O tamanho da entrada
        é limitado a ``MAX_INPUT_LENGTH`` (64) antes de qualquer
        processamento.

    Examples:
        >>> format("690847092828")
        '6908 4709 2828'
        >>> format("123")
        Traceback (most recent call last):
            ...
        pybrdocs.exceptions.InvalidLength: Título de eleitor deve ter 12 dígitos, mas a entrada tem 3.
    """  # noqa: E501 - a saída do doctest precisa ficar numa linha.
    digits = _digits(value)
    return f"{digits[:4]} {digits[4:8]} {digits[8:]}"


def generate(masked: bool = False, rng: random.Random | None = None) -> str:
    """Gera um número de título de eleitor válido para testes.

    O número é matematicamente válido, mas é aleatório: pode, por acaso,
    coincidir com o de uma pessoa real. Use só em testes e dados fictícios.

    Args:
        masked: Se ``True``, devolve no formato ``0000 0000 0000``.
        rng: Gerador ``random.Random`` opcional, para resultados
            reproduzíveis. Se omitido, usa o gerador global do módulo
            ``random``.

    Returns:
        Um número válido, com 12 dígitos (ou 14 caracteres, se ``masked``).

    Note:
        Complexidade: tempo e espaço O(1), sem nova tentativa: o sequencial
        (de 1 a 99999999, porque a emissão despreza os zeros à esquerda) e a
        UF (de 01 a 28) já formam uma base válida, e o cálculo dos dígitos
        verificadores percorre 10 dígitos (quantidade fixa).

    Examples:
        >>> import random
        >>> generate(rng=random.Random(2026))
        '159880011171'
        >>> is_valid(generate())
        True
    """
    source = rng or random
    base = f"{source.randint(1, 99_999_999):08d}{source.randint(_MIN_UF, _MAX_UF):02d}"
    number = base + _check_digits(base)
    return format(number) if masked else number
