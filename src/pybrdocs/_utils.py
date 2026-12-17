"""Funções auxiliares internas (não fazem parte da API pública)."""

from __future__ import annotations

import re

from .exceptions import InvalidFormat, InvalidLength

# Usamos classes explícitas [0-9] e [A-Za-z] em vez de \d e \w porque, em
# Python, \d também casa dígitos Unicode de outros alfabetos (ex.: "٣").
# Documentos brasileiros só usam dígitos e letras ASCII.
_NOT_DIGIT = re.compile(r"[^0-9]")
_NOT_ALNUM = re.compile(r"[^0-9A-Za-z]")

# Segurança: só aceitamos os caracteres de uma máscara de verdade. Sem isso,
# "<b>158.813.998-03</b>" seria um CPF válido, e quem guardasse o texto
# original (em vez de format()) guardaria HTML arbitrário. Quebras de linha e
# caracteres de controle também ficam de fora (evita injeção em logs).
_DIGIT_INPUT = re.compile(r"[0-9 .\-/\t\u00a0]*")
_ALNUM_INPUT = re.compile(r"[0-9A-Za-z .\-/\t\u00a0]*")

# Segurança: o maior documento mascarado tem 18 caracteres (CNPJ). O limite
# deixa folga para espaços e impede que uma entrada gigante (megabytes vindos
# de um formulário) seja copiada e percorrida várias vezes.
MAX_INPUT_LENGTH = 64


def only_digits(value: str) -> str:
    """Remove tudo que não for dígito ASCII (0-9).

    Args:
        value: Texto de entrada, com ou sem pontuação.

    Returns:
        Somente os dígitos, na ordem original.

    Note:
        Complexidade: tempo e espaço O(n), com n = ``len(value)``: uma passagem
        da expressão regular (sem retrocesso) e a string nova. Os chamadores só
        a usam depois da checagem de tamanho, então n <= 64 e o custo real é
        O(1).

    Examples:
        >>> only_digits(" 123.456-78 ")
        '12345678'
    """
    return _NOT_DIGIT.sub("", value)


def only_alnum(value: str) -> str:
    """Remove tudo que não for letra ou dígito ASCII e põe em maiúsculas.

    Args:
        value: Texto de entrada, com ou sem pontuação.

    Returns:
        Somente letras (em maiúsculas) e dígitos, na ordem original.

    Note:
        Complexidade: tempo e espaço O(n), com n = ``len(value)``: uma passagem
        da expressão regular (sem retrocesso), mais ``upper()``, que também é
        linear. Os chamadores só a usam depois da checagem de tamanho, então
        n <= 64 e o custo real é O(1).

    Examples:
        >>> only_alnum("12.abc.345/01de-35")
        '12ABC34501DE35'
    """
    return _NOT_ALNUM.sub("", value).upper()


def is_well_formed(value: str, *, letters: bool = False) -> bool:
    """Diz se a entrada tem tamanho razoável e só caracteres de máscara.

    Args:
        value: Texto de entrada.
        letters: Se ``True``, aceita também letras ASCII (CNPJ alfanumérico).

    Returns:
        ``True`` se ``value`` tem no máximo ``MAX_INPUT_LENGTH`` caracteres e
        só contém dígitos (e letras, se ``letters``), espaços, ``.``, ``-`` e
        ``/``.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso. ``len`` é O(1) e recusa
        entradas acima de ``MAX_INPUT_LENGTH`` sem olhar os caracteres; só então
        a expressão regular (uma classe de caracteres simples, sem retrocesso)
        percorre no máximo 64 caracteres.

    Examples:
        >>> is_well_formed("158.813.998-03")
        True
        >>> is_well_formed("<b>158.813.998-03</b>")
        False
        >>> is_well_formed("12.ABC.345/01DE-35", letters=True)
        True
    """
    if len(value) > MAX_INPUT_LENGTH:
        return False
    pattern = _ALNUM_INPUT if letters else _DIGIT_INPUT
    return pattern.fullmatch(value) is not None


def check_input(value: object, name: str, *, letters: bool = False) -> str:
    """Valida tipo, tamanho e caracteres da entrada de ``format``.

    Args:
        value: Valor recebido pelo usuário.
        name: Nome do documento, usado nas mensagens de erro.
        letters: Se ``True``, aceita também letras ASCII.

    Returns:
        O próprio valor, se for uma ``str`` bem formada.

    Raises:
        TypeError: Se ``value`` não for ``str``.
        InvalidLength: Se for longo demais (é um ``ValueError``).
        InvalidFormat: Se tiver caracteres não permitidos (é um ``ValueError``).

    Note:
        Complexidade: tempo e espaço O(1) no pior caso, pelo mesmo motivo de
        ``is_well_formed``: o tamanho é checado antes de qualquer varredura.

    Examples:
        >>> check_input("158.813.998-03", "CPF")
        '158.813.998-03'
        >>> check_input("CPF: 158.813.998-03", "CPF")
        Traceback (most recent call last):
            ...
        pybrdocs.exceptions.InvalidFormat: CPF contém caracteres não permitidos; use só dígitos, espaços, '.', '-' e '/'.
    """  # noqa: E501 - a saída do doctest precisa ficar numa linha.
    text = ensure_str(value, name)
    if len(text) > MAX_INPUT_LENGTH:
        raise InvalidLength(
            f"{name} longo demais: a entrada pode ter no máximo "
            f"{MAX_INPUT_LENGTH} caracteres."
        )
    if not is_well_formed(text, letters=letters):
        allowed = "letras, dígitos" if letters else "dígitos"
        raise InvalidFormat(
            f"{name} contém caracteres não permitidos; use só {allowed}, "
            "espaços, '.', '-' e '/'."
        )
    return text


def ensure_str(value: object, name: str) -> str:
    """Garante que a entrada é ``str`` antes de formatar.

    Args:
        value: Valor recebido pelo usuário.
        name: Nome do documento, usado na mensagem de erro.

    Returns:
        O próprio valor, se for ``str``.

    Raises:
        TypeError: Se ``value`` não for ``str``.

    Note:
        Complexidade: tempo e espaço O(1) (uma checagem de tipo).

    Examples:
        >>> ensure_str("123", "CPF")
        '123'
    """
    if not isinstance(value, str):
        raise TypeError(
            f"{name} deve ser informado como str, não {type(value).__name__}"
        )
    return value
