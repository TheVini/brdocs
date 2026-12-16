"""CPF (Cadastro de Pessoas Físicas): validação, formatação e geração.

O CPF tem 11 dígitos: 9 de base e 2 dígitos verificadores (DV), calculados
pelo módulo 11.

Fonte: a Receita Federal não publica uma especificação técnica do cálculo
do DV do CPF. O algoritmo abaixo é o de domínio público, usado pelos sistemas
da própria Receita e documentado, por exemplo, em
https://pt.wikipedia.org/wiki/Cadastro_de_Pessoas_F%C3%ADsicas .
Escrito de memória e conferido contra números gerados; sem fonte oficial.

Examples:
    >>> from brdocs import cpf
    >>> cpf.is_valid("158.813.998-03")
    True
    >>> cpf.format("15881399803")
    '158.813.998-03'
"""

from __future__ import annotations

import random

from ._utils import check_input, is_well_formed, only_digits

__all__ = ["format", "generate", "is_valid"]

_LENGTH = 11


def _check_digit(digits: str) -> str:
    # Pesos decrescentes que terminam em 2: 10..2 para o 1º DV (9 dígitos)
    # e 11..2 para o 2º DV (9 dígitos + 1º DV).
    # (soma * 10) % 11 é o mesmo que 11 - (soma % 11), já tratando o caso
    # em que o resultado seria 10 ou 11: nesses casos o DV é 0.
    weights = range(len(digits) + 1, 1, -1)
    total = sum(int(d) * w for d, w in zip(digits, weights, strict=True))
    rest = (total * 10) % 11
    return str(0 if rest == 10 else rest)


def is_valid(value: object) -> bool:
    """Diz se o CPF é válido.

    Aceita o número com ou sem máscara e com espaços. Por segurança, recusa
    entradas com outros caracteres (letras, HTML, quebras de linha) ou com
    mais de 64 caracteres. Nunca lança exceção: qualquer entrada inválida,
    inclusive de outro tipo, retorna ``False``.

    Args:
        value: CPF, por exemplo ``"158.813.998-03"`` ou ``"15881399803"``.

    Returns:
        ``True`` se o CPF tem 11 dígitos e os dígitos verificadores conferem.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso. O tamanho da entrada
        é limitado a ``MAX_INPUT_LENGTH`` (64) antes de qualquer processamento,
        e o cálculo dos dígitos verificadores percorre uma quantidade fixa de
        caracteres.

    Examples:
        >>> is_valid("158.813.998-03")
        True
        >>> is_valid("158 813 998 03")
        True
        >>> is_valid("158.813.998-04")
        False
        >>> is_valid("111.111.111-11")
        False
        >>> is_valid("<b>158.813.998-03</b>")
        False
        >>> is_valid(None)
        False
    """
    if not isinstance(value, str) or not is_well_formed(value):
        return False
    digits = only_digits(value)
    # CPFs com todos os dígitos iguais passam no cálculo do DV, mas não são
    # emitidos pela Receita; os validadores oficiais os rejeitam.
    if len(digits) != _LENGTH or digits == digits[0] * _LENGTH:
        return False
    first = _check_digit(digits[:9])
    second = _check_digit(digits[:9] + first)
    return digits[9:] == first + second


def format(value: str) -> str:  # noqa: A001 - nome escolhido para a API.
    """Formata o CPF como ``000.000.000-00``.

    Só confere a quantidade de dígitos; não confere os dígitos verificadores.
    Use :func:`is_valid` antes se precisar dessa garantia.

    Args:
        value: CPF com ou sem máscara.

    Returns:
        O CPF com a máscara ``000.000.000-00``.

    Raises:
        TypeError: Se ``value`` não for ``str``.
        ValueError: Se a entrada não tiver exatamente 11 dígitos, tiver
            caracteres além de dígitos, espaços, ``.``, ``-`` e ``/``, ou
            mais de 64 caracteres.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso. O tamanho da entrada
        é limitado a ``MAX_INPUT_LENGTH`` (64) antes de qualquer processamento,
        e o cálculo dos dígitos verificadores percorre uma quantidade fixa de
        caracteres.

    Examples:
        >>> format("15881399803")
        '158.813.998-03'
        >>> format("123")
        Traceback (most recent call last):
            ...
        ValueError: CPF deve ter 11 dígitos, mas a entrada tem 3.
    """
    digits = only_digits(check_input(value, "CPF"))
    if len(digits) != _LENGTH:
        # A mensagem não repete o valor recebido para não vazar dados
        # pessoais em logs (LGPD).
        raise ValueError(
            f"CPF deve ter {_LENGTH} dígitos, mas a entrada tem {len(digits)}."
        )
    return f"{digits[:3]}.{digits[3:6]}.{digits[6:9]}-{digits[9:]}"


def generate(masked: bool = False, rng: random.Random | None = None) -> str:
    """Gera um CPF válido para testes.

    O número é matematicamente válido, mas é aleatório: não foi emitido para
    você e pode, por acaso, coincidir com o de uma pessoa real. Use só em
    testes e dados fictícios.

    Args:
        masked: Se ``True``, devolve com a máscara ``000.000.000-00``.
        rng: Gerador ``random.Random`` opcional, para resultados
            reproduzíveis. Se omitido, usa o gerador global do módulo
            ``random``.

    Returns:
        Um CPF válido.

    Note:
        Complexidade: tempo esperado e espaço O(1). Cada tentativa faz 9
        sorteios e 2 cálculos de dígito verificador (quantidade fixa). Só se
        repete quando a base tem os 9 dígitos iguais, o que acontece com
        probabilidade 10^-8; o número esperado de tentativas é praticamente 1
        (distribuição geométrica, sem limite superior no pior caso).

    Examples:
        >>> import random
        >>> generate(rng=random.Random(2026))
        '15881399803'
        >>> is_valid(generate(masked=True))
        True
    """
    source = rng or random
    while True:
        base = "".join(str(source.randint(0, 9)) for _ in range(9))
        if base == base[0] * 9:
            continue
        first = _check_digit(base)
        number = base + first + _check_digit(base + first)
        return format(number) if masked else number
