"""CNPJ (Cadastro Nacional da Pessoa Jurídica), numérico e alfanumérico.

O CNPJ tem 14 caracteres: 8 da raiz, 4 da ordem (filial) e 2 dígitos
verificadores (DV). A partir de julho de 2026, os 12 primeiros podem conter
letras maiúsculas (CNPJ alfanumérico); os 2 DV continuam numéricos. CNPJs
só com números continuam válidos e são calculados pelo mesmo algoritmo.

Fontes oficiais:
    - Receita Federal, Perguntas e Respostas sobre o CNPJ alfanumérico
      (IN RFB 2.119/2022, alterada pela IN RFB 2.229/2024):
      https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/perguntas-e-respostas/cnpj/cnpj-alfanumerico.pdf
    - Serpro, Cálculo do DV do CNPJ alfanumérico:
      https://serpro.gov.br/menu/noticias/videos/calculodvcnpjalfanaumerico.pdf

Examples:
    >>> from pybrdocs import cnpj
    >>> cnpj.is_valid("12.ABC.345/01DE-35")  # exemplo oficial da Receita
    True
    >>> cnpj.is_valid("88.447.294/0557-13")
    True
"""

from __future__ import annotations

import random
import warnings

from ._utils import check_input, is_well_formed, only_alnum
from .exceptions import InvalidChecksum, InvalidFormat, InvalidLength

__all__ = ["format", "generate", "is_valid", "validate"]

_LENGTH = 14
_BASE_LENGTH = 12

# Pesos de 2 a 9, aplicados da direita para a esquerda e reiniciando após o
# 9 (Serpro). Para o 2º DV entra o 1º DV e por isso há um peso a mais (6).
_FIRST_WEIGHTS = (5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2)
_SECOND_WEIGHTS = (6, *_FIRST_WEIGHTS)
_DIGITS = "0123456789"
_ALPHANUMERIC = _DIGITS + "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def _value(char: str) -> int:
    # Regra oficial: valor = código ASCII - 48. Assim '0'..'9' valem 0..9 e
    # 'A'..'Z' valem 17..42. Para CNPJs só numéricos o resultado é idêntico
    # ao cálculo tradicional, o que permite um único algoritmo.
    return ord(char) - 48


def _check_digit(chars: str, weights: tuple[int, ...]) -> str:
    total = sum(_value(c) * w for c, w in zip(chars, weights, strict=True))
    rest = total % 11
    # Serpro: "Se o resto da divisão for igual a 1 ou 0, o dígito será 0".
    return str(0 if rest < 2 else 11 - rest)


def _compact(value: str) -> str:
    # Parte comum de format e validate: confere tipo, tamanho e caracteres
    # (ADR 0008) e a quantidade de caracteres. Devolve em maiúsculas.
    c = only_alnum(check_input(value, "CNPJ", letters=True))
    if len(c) != _LENGTH:
        raise InvalidLength(
            f"CNPJ deve ter {_LENGTH} caracteres, mas a entrada tem {len(c)}."
        )
    return c


def validate(value: str) -> str:
    """Confere o CNPJ, numérico ou alfanumérico, e diz o motivo se for inválido.

    Faz as mesmas checagens de :func:`is_valid`, mas em vez de ``False``
    lança uma exceção que explica o problema, útil para mostrar uma mensagem
    melhor ao usuário. As mensagens nunca repetem o valor recebido.

    Args:
        value: CNPJ com ou sem máscara, com letras maiúsculas ou minúsculas.

    Returns:
        Os 14 caracteres do CNPJ, sem máscara e em maiúsculas (a forma que se
        guarda no banco).

    Raises:
        TypeError: Se ``value`` não for ``str``.
        InvalidFormat: Se tiver caracteres não permitidos, mais de 64
            caracteres, letras nos 2 dígitos verificadores ou todos os
            caracteres iguais.
        InvalidLength: Se não tiver exatamente 14 letras ou dígitos.
        InvalidChecksum: Se os dígitos verificadores não conferirem.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso, pelo mesmo motivo de
        :func:`is_valid`: o tamanho é limitado a ``MAX_INPUT_LENGTH`` (64)
        antes de qualquer varredura e o cálculo dos dígitos percorre uma
        quantidade fixa de caracteres.

    Examples:
        >>> validate("12.abc.345/01de-35")
        '12ABC34501DE35'
        >>> validate("12.ABC.345/01DE-36")
        Traceback (most recent call last):
            ...
        pybrdocs.exceptions.InvalidChecksum: CNPJ com dígito verificador incorreto.
    """
    chars = _compact(value)
    if not chars[_BASE_LENGTH:].isdigit():
        raise InvalidFormat(
            "CNPJ inválido: os 2 últimos caracteres (dígitos verificadores) "
            "devem ser números."
        )
    if chars == chars[0] * _LENGTH:
        raise InvalidFormat("CNPJ inválido: todos os caracteres são iguais.")
    first = _check_digit(chars[:_BASE_LENGTH], _FIRST_WEIGHTS)
    second = _check_digit(chars[:_BASE_LENGTH] + first, _SECOND_WEIGHTS)
    if chars[_BASE_LENGTH:] != first + second:
        raise InvalidChecksum("CNPJ com dígito verificador incorreto.")
    return chars


def is_valid(value: object, *, alphanumeric: bool = True) -> bool:
    """Diz se o CNPJ, numérico ou alfanumérico, é válido.

    Aceita o número com ou sem máscara, com espaços e com letras minúsculas.
    Por segurança, recusa outros caracteres (HTML, quebras de linha, letras
    acentuadas) e entradas com mais de 64 caracteres. Nunca lança exceção:
    qualquer entrada inválida, inclusive de outro tipo, retorna ``False``.

    Args:
        value: CNPJ, por exemplo ``"12.ABC.345/01DE-35"`` ou
            ``"88447294055713"``.
        alphanumeric: Se ``False``, recusa CNPJs com letras e aceita só o
            formato numérico. Útil enquanto algum sistema seu ainda guarda o
            CNPJ como número (colunas inteiras, máscaras só de dígitos). O
            padrão ``True`` aceita os dois formatos, como sempre.

    Returns:
        ``True`` se o CNPJ tem 14 caracteres, os 2 últimos são dígitos e os
        dígitos verificadores conferem.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso. O tamanho da entrada
        é limitado a ``MAX_INPUT_LENGTH`` (64) antes de qualquer processamento,
        e o cálculo dos dígitos verificadores percorre uma quantidade fixa de
        caracteres.

    Examples:
        >>> is_valid("12.ABC.345/01DE-35")
        True
        >>> is_valid("12abc34501de35")
        True
        >>> is_valid("12.ABC.345/01DE-36")
        False
        >>> is_valid("00.000.000/0000-00")
        False
        >>> is_valid(88447294055713)  # int, não str
        False
        >>> is_valid("12.ABC.345/01DE-35", alphanumeric=False)  # tem letras
        False
        >>> is_valid("88.447.294/0557-13", alphanumeric=False)
        True
    """
    # Com alphanumeric=False a checagem de entrada nem aceita letras, então um
    # CNPJ com letra é recusado antes de qualquer cálculo (mesmo custo O(1)).
    if not isinstance(value, str) or not is_well_formed(value, letters=alphanumeric):
        return False
    chars = only_alnum(value)
    if len(chars) != _LENGTH or not chars[_BASE_LENGTH:].isdigit():
        return False
    # Sequências repetidas (ex.: 00000000000000) passam no cálculo, mas não
    # são CNPJs emitidos.
    if chars == chars[0] * _LENGTH:
        return False
    first = _check_digit(chars[:_BASE_LENGTH], _FIRST_WEIGHTS)
    second = _check_digit(chars[:_BASE_LENGTH] + first, _SECOND_WEIGHTS)
    return chars[_BASE_LENGTH:] == first + second


def format(value: str) -> str:  # noqa: A001 - nome escolhido para a API.
    """Formata o CNPJ como ``XX.XXX.XXX/XXXX-DD``.

    Letras viram maiúsculas. Só confere a quantidade de caracteres; não
    confere os dígitos verificadores. Use :func:`is_valid` antes se precisar
    dessa garantia.

    Descontinuado desde a 0.3.0: se os 2 últimos caracteres (os dígitos
    verificadores) não forem números, a função emite ``DeprecationWarning``,
    porque o resultado nunca pode ser um CNPJ. A partir da 0.4.0 ela lançará
    ``ValueError`` nesse caso.

    Args:
        value: CNPJ numérico ou alfanumérico, com ou sem máscara.

    Returns:
        O CNPJ com a máscara ``XX.XXX.XXX/XXXX-DD``.

    Raises:
        TypeError: Se ``value`` não for ``str``.
        ValueError: Se a entrada não tiver exatamente 14 letras ou dígitos,
            tiver outros caracteres além de espaços, ``.``, ``-`` e ``/``, ou
            mais de 64 caracteres. Na prática é uma subclasse
            (:class:`~pybrdocs.exceptions.InvalidLength` ou
            :class:`~pybrdocs.exceptions.InvalidFormat`).

    Note:
        Complexidade: tempo e espaço O(1) no pior caso. O tamanho da entrada
        é limitado a ``MAX_INPUT_LENGTH`` (64) antes de qualquer processamento,
        e o cálculo dos dígitos verificadores percorre uma quantidade fixa de
        caracteres.

    Examples:
        >>> format("12abc34501de35")
        '12.ABC.345/01DE-35'
        >>> format("123")
        Traceback (most recent call last):
            ...
        pybrdocs.exceptions.InvalidLength: CNPJ deve ter 14 caracteres, mas a entrada tem 3.
    """  # noqa: E501 - a saída do doctest precisa ficar numa linha.
    c = _compact(value)
    # Receita e Serpro: os 2 dígitos verificadores são sempre numéricos. Com
    # letra neles, o texto formatado pareceria um CNPJ, mas nunca é um.
    # Descontinuação antes de lançar erro, como manda o VERSIONAMENTO.md.
    # Inspirado no validate-docbr #37/#69 (máscara que devolve lixo).
    if not c[_BASE_LENGTH:].isdigit():
        warnings.warn(
            "format() com letras nos 2 últimos caracteres (dígitos "
            "verificadores) está descontinuado desde a 0.3.0 e passará a "
            "lançar ValueError na 0.4.0. Use is_valid() antes de formatar.",
            DeprecationWarning,
            stacklevel=2,
        )
    return f"{c[:2]}.{c[2:5]}.{c[5:8]}/{c[8:12]}-{c[12:]}"


def generate(
    alphanumeric: bool = False,
    masked: bool = False,
    rng: random.Random | None = None,
) -> str:
    """Gera um CNPJ válido para testes.

    O número é matematicamente válido, mas aleatório: pode, por acaso,
    coincidir com o de uma empresa real. Use só em testes e dados fictícios.

    Args:
        alphanumeric: Se ``True``, os 12 primeiros caracteres podem ter
            letras (novo formato). Os 2 DV são sempre dígitos.
        masked: Se ``True``, devolve com a máscara ``XX.XXX.XXX/XXXX-DD``.
        rng: Gerador ``random.Random`` opcional, para resultados
            reproduzíveis. Se omitido, usa o gerador global do módulo
            ``random``.

    Returns:
        Um CNPJ válido.

    Note:
        Complexidade: tempo esperado e espaço O(1). Cada tentativa faz 12
        sorteios e 2 cálculos de dígito verificador (quantidade fixa). Só se
        repete quando a base tem os 12 caracteres iguais, com probabilidade de
        cerca de 10^-11 (numérico) ou 10^-17 (alfanumérico); o número esperado
        de tentativas é praticamente 1 (distribuição geométrica, sem limite
        superior no pior caso).

    Examples:
        >>> import random
        >>> generate(masked=True, rng=random.Random(7))
        '52.601.815/9083-69'
        >>> is_valid(generate(alphanumeric=True))
        True
    """
    source = rng or random
    alphabet = _ALPHANUMERIC if alphanumeric else _DIGITS
    while True:
        base = "".join(source.choice(alphabet) for _ in range(_BASE_LENGTH))
        if base == base[0] * _BASE_LENGTH:
            continue
        first = _check_digit(base, _FIRST_WEIGHTS)
        number = base + first + _check_digit(base + first, _SECOND_WEIGHTS)
        return format(number) if masked else number
