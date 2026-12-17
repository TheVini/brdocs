"""CNH (Carteira Nacional de Habilitação): validação, formatação e geração.

Valida o **número de registro** da CNH (o Registro Nacional do condutor, que
o acompanha a vida toda): 11 dígitos, sendo 9 de base e 2 dígitos
verificadores (DV). Não valida o número do espelho nem o do formulário
RENACH, que são outros números.

Fonte oficial: Resolução Contran nº 886/2021, Art. 4º, I e § 1º: o número de
registro é "composto de 9 (nove) caracteres mais 2 (dois) dígitos
verificadores de segurança", o DV "é calculado pelo sistema DSR, utilizando
rotina denominada módulo 11" e "sempre que o resto da divisão for 0 (zero) ou
1 (um), o dígito verificador será 0 (zero)".
https://www.gov.br/transportes/pt-br/assuntos/transito/conteudo-contran/resolucoes/Resolucao8862021F.pdf/@@display-file/file

A resolução não traz os pesos. O cálculo abaixo foi escrito de memória e
conferido contra o ``validate-docbr`` (``CNH.py``). O 1º DV bate com a frase
da resolução (ver ``_first_check_digit``). O "desconto" do 2º DV não tem fonte
oficial: só o ``validate-docbr`` o aplica; o ``brutils`` tenta aplicar, mas a
condição que escreveu nunca é verdadeira. Ver o ``README_DETAILED.md``.

Examples:
    >>> from pybrdocs import cnh
    >>> cnh.is_valid("15881399830")
    True
    >>> cnh.format(" 158 813 998 30 ")
    '15881399830'
"""

from __future__ import annotations

import random

from ._utils import check_input, is_well_formed, only_digits
from .exceptions import InvalidChecksum, InvalidFormat, InvalidLength

__all__ = ["format", "generate", "is_valid", "validate"]

_LENGTH = 11
_BASE_LENGTH = 9
# Pesos aplicados da esquerda para a direita nos 9 dígitos da base. Escritos
# de memória; iguais aos do validate-docbr e do brutils.
_FIRST_WEIGHTS = (9, 8, 7, 6, 5, 4, 3, 2, 1)
_SECOND_WEIGHTS = (1, 2, 3, 4, 5, 6, 7, 8, 9)


def _rest(base: str, weights: tuple[int, ...]) -> int:
    return sum(int(d) * w for d, w in zip(base, weights, strict=True)) % 11


def _first_check_digit(base: str) -> str:
    # O DV é o próprio resto, e 0 quando o resto é 10. Isso é o mesmo que a
    # regra da resolução (DV = 11 - resto, e 0 quando o resto é 0 ou 1) com os
    # pesos complementares 2..10, porque w + (11 - w) = 11 (ver os testes).
    rest = _rest(base, _FIRST_WEIGHTS)
    return str(0 if rest == 10 else rest)


def _second_check_digit(base: str) -> str:
    # Quando o 1º resto dá 10 (e o 1º DV vira 0), o 2º resto perde 2 (o
    # "desconto"). Sem fonte oficial: escolha do Vinicius, seguindo o
    # validate-docbr. O % 11 faz o -2 dar a volta (0 - 2 vira 9).
    discount = 2 if _rest(base, _FIRST_WEIGHTS) == 10 else 0
    rest = (_rest(base, _SECOND_WEIGHTS) - discount) % 11
    return str(0 if rest == 10 else rest)


def _check_digits(base: str) -> str:
    return _first_check_digit(base) + _second_check_digit(base)


def _digits(value: str) -> str:
    # Parte comum de format e validate: confere tipo, tamanho e caracteres
    # (ADR 0008) e a quantidade de dígitos.
    digits = only_digits(check_input(value, "CNH"))
    if len(digits) != _LENGTH:
        # A mensagem não repete o valor recebido (LGPD, ADR 0006).
        raise InvalidLength(
            f"CNH deve ter {_LENGTH} dígitos, mas a entrada tem {len(digits)}."
        )
    return digits


def validate(value: str) -> str:
    """Confere o número de registro da CNH e diz o motivo se for inválido.

    Faz as mesmas checagens de :func:`is_valid`, mas em vez de ``False``
    lança uma exceção que explica o problema. As mensagens nunca repetem o
    valor recebido.

    Args:
        value: Número de registro, com ou sem espaços.

    Returns:
        Os 11 dígitos, sem separadores (a forma que se guarda no banco).

    Raises:
        TypeError: Se ``value`` não for ``str``.
        InvalidFormat: Se tiver caracteres não permitidos, mais de 64
            caracteres ou todos os dígitos iguais.
        InvalidLength: Se não tiver exatamente 11 dígitos.
        InvalidChecksum: Se os dígitos verificadores não conferirem.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso, pelo mesmo motivo de
        :func:`is_valid`: o tamanho é limitado a ``MAX_INPUT_LENGTH`` (64)
        antes de qualquer varredura e o cálculo percorre 9 dígitos três vezes.

    Examples:
        >>> validate("158 813 998 30")
        '15881399830'
        >>> validate("15881399831")
        Traceback (most recent call last):
            ...
        pybrdocs.exceptions.InvalidChecksum: CNH com dígito verificador incorreto.
    """
    digits = _digits(value)
    if digits == digits[0] * _LENGTH:
        raise InvalidFormat("CNH inválida: todos os dígitos são iguais.")
    if digits[_BASE_LENGTH:] != _check_digits(digits[:_BASE_LENGTH]):
        raise InvalidChecksum("CNH com dígito verificador incorreto.")
    return digits


def is_valid(value: object) -> bool:
    """Diz se o número de registro da CNH é válido.

    Aceita o número com ou sem espaços. Por segurança, recusa entradas com
    outros caracteres (letras, HTML, quebras de linha) ou com mais de 64
    caracteres. Nunca lança exceção: qualquer entrada inválida, inclusive de
    outro tipo, retorna ``False``. Não diz se a CNH existe ou está válida
    (dentro do prazo).

    Args:
        value: Número de registro, por exemplo ``"15881399830"``.

    Returns:
        ``True`` se o número tem 11 dígitos, não tem todos os dígitos iguais
        e os dois dígitos verificadores conferem.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso. O tamanho da entrada
        é limitado a ``MAX_INPUT_LENGTH`` (64) antes de qualquer processamento,
        e o cálculo dos dígitos verificadores percorre 9 dígitos três vezes
        (quantidade fixa).

    Examples:
        >>> is_valid("15881399830")
        True
        >>> is_valid("158 813 998 30")
        True
        >>> is_valid("15881399831")
        False
        >>> is_valid("11111111111")
        False
        >>> is_valid(None)
        False
    """
    if not isinstance(value, str) or not is_well_formed(value):
        return False
    digits = only_digits(value)
    # Todos os dígitos iguais podem passar no cálculo (00000000000 dá DV 00),
    # mas não são números emitidos. Sem fonte oficial; o validate-docbr e o
    # brutils também recusam.
    if len(digits) != _LENGTH or digits == digits[0] * _LENGTH:
        return False
    return digits[_BASE_LENGTH:] == _check_digits(digits[:_BASE_LENGTH])


def format(value: str) -> str:  # noqa: A001 - nome escolhido para a API.
    """Devolve os 11 dígitos do número de registro da CNH, sem separadores.

    Não encontrei máscara oficial para o número de registro, então a forma
    padrão são os 11 dígitos juntos. Só confere a quantidade de dígitos; não
    confere os dígitos verificadores. Use :func:`is_valid` antes se precisar
    dessa garantia.

    Args:
        value: Número com ou sem espaços.

    Returns:
        Os 11 dígitos do número.

    Raises:
        TypeError: Se ``value`` não for ``str``.
        ValueError: Se a entrada não tiver exatamente 11 dígitos, tiver
            caracteres além de dígitos, espaços, ``.``, ``-`` e ``/``, ou
            mais de 64 caracteres. Na prática é uma subclasse
            (:class:`~pybrdocs.exceptions.InvalidLength` ou
            :class:`~pybrdocs.exceptions.InvalidFormat`).

    Note:
        Complexidade: tempo e espaço O(1) no pior caso. O tamanho da entrada
        é limitado a ``MAX_INPUT_LENGTH`` (64) antes de qualquer
        processamento.

    Examples:
        >>> format("158 813 998 30")
        '15881399830'
        >>> format("123")
        Traceback (most recent call last):
            ...
        pybrdocs.exceptions.InvalidLength: CNH deve ter 11 dígitos, mas a entrada tem 3.
    """
    return _digits(value)


def generate(masked: bool = False, rng: random.Random | None = None) -> str:
    """Gera um número de registro de CNH válido para testes.

    O número é matematicamente válido, mas é aleatório: pode, por acaso,
    coincidir com o de uma pessoa real. Use só em testes e dados fictícios.

    Args:
        masked: Aceito para seguir o contrato dos outros documentos. Como o
            número de registro não tem máscara oficial, o resultado é o mesmo.
        rng: Gerador ``random.Random`` opcional, para resultados
            reproduzíveis. Se omitido, usa o gerador global do módulo
            ``random``.

    Returns:
        Um número válido, com 11 dígitos.

    Note:
        Complexidade: tempo esperado e espaço O(1). Cada tentativa faz 9
        sorteios e 2 cálculos de dígito verificador (quantidade fixa). Só se
        repete quando a base tem os 9 dígitos iguais, com probabilidade de
        10^-8; o número esperado de tentativas é praticamente 1 (distribuição
        geométrica, sem limite superior no pior caso).

    Examples:
        >>> import random
        >>> generate(rng=random.Random(2026))
        '15881399830'
        >>> is_valid(generate())
        True
    """
    source = rng or random
    while True:
        base = "".join(str(source.randint(0, 9)) for _ in range(_BASE_LENGTH))
        if base == base[0] * _BASE_LENGTH:
            continue
        # Sem máscara oficial, ``masked`` não muda nada: a forma é a mesma.
        return base + _check_digits(base)
