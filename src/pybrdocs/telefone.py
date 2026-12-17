"""Telefone brasileiro: validação de formato, formatação e geração.

Confere o telefone no formato nacional (DDD de 2 dígitos mais o número) e
aceita o código do país ``+55``. O que vale, em resumo:

- **Celular:** DDD mais 9 dígitos, o primeiro sendo ``9``
  (``(11) 99999-9999``).
- **Fixo:** DDD mais 8 dígitos, o primeiro de ``2`` a ``6``
  (``(11) 3333-4444``).
- **DDD:** um dos 67 códigos de :mod:`pybrdocs.ddd`.

Fica de fora, de propósito: telefones de outros países (só ``+55``), o zero de
discagem e a operadora (``0 15 11 ...``), números não geográficos (``0800``,
``0300``, ``4004``...) e códigos curtos (``190``, ``192``). Também não diz se a
linha existe ou está ativa, e não confere o 2º dígito do celular nem a faixa de
cada operadora.

Entrada: este módulo é o único que aceita ``(``, ``)`` e ``+`` além do que o
ADR 0008 permite (ADR 0022). O ``+`` só pode ser o primeiro caractere (depois
de espaços), e os parênteses, no máximo um par em volta do DDD.

Fontes: o Regulamento de Numeração da Anatel (Resolução 749/2022,
https://informacoes.anatel.gov.br/legislacao/resolucoes/2022/1641-resolucao-749).
O art. 11 destina os números de 8 dígitos que começam de 2 a 6 ao fixo (STFC e
SCM); o art. 12 destina os de 9 dígitos que começam em 7, 8 e 9 ao celular
(SMP). Este módulo aceita **só o 9** no celular de propósito: 7 e 8 estão
reservados na norma, mas não são emitidos, e aceitá-los deixaria passar número
que não existe. O texto lido é o da versão compilada no site da Anatel; o que
mudou depois não foi conferido. A tabela de DDDs é a de :mod:`pybrdocs.ddd`
(conferida com o PGCN da mesma resolução). Ver ``docs/algoritmos/telefone.md``.

Examples:
    >>> from pybrdocs import telefone
    >>> telefone.is_valid("(11) 99999-9999")
    True
    >>> telefone.format("+55 11 3333 4444")
    '(11) 3333-4444'
    >>> telefone.to_e164("(11) 99999-9999")
    '+5511999999999'
"""

from __future__ import annotations

import random
import re

from ._utils import MAX_INPUT_LENGTH, ensure_str, only_digits
from .ddd import is_valid as _ddd_is_valid
from .exceptions import InvalidFormat, InvalidLength, ValidationError

__all__ = ["format", "generate", "is_valid", "to_e164", "validate"]

_COUNTRY_CODE = "55"
_LANDLINE_LENGTH = 8
_MOBILE_LENGTH = 9
_LANDLINE_FIRST = "23456"
_MOBILE_FIRST = "9"

# DDDs usados no Brasil, em ordem, para o sorteio de generate. A tabela é a de
# pybrdocs.ddd (fonte única); 89 consultas O(1) na importação.
_DDD_CODES = tuple(f"{n}" for n in range(11, 100) if _ddd_is_valid(f"{n}"))

# Só caracteres de máscara de telefone (ADR 0008 mais "(", ")" e "+", ADR
# 0022): uma classe simples, sem grupos aninhados, então sem ReDoS.
_PHONE_INPUT = re.compile(r"[0-9 .\-/\t\u00a0()+]*")


def _national_parts(value: object) -> tuple[str, str]:
    # Parte comum de format, to_e164 e validate: confere tipo, tamanho,
    # caracteres e estrutura, e devolve (DDD, número do assinante).
    text = ensure_str(value, "Telefone")
    if len(text) > MAX_INPUT_LENGTH:
        raise InvalidLength(
            f"Telefone longo demais: a entrada pode ter no máximo "
            f"{MAX_INPUT_LENGTH} caracteres."
        )
    if _PHONE_INPUT.fullmatch(text) is None:
        raise InvalidFormat(
            "Telefone contém caracteres não permitidos; use só dígitos, "
            "espaços, '.', '-', '/', '(', ')' e '+'."
        )
    has_plus = "+" in text
    if has_plus and (text.count("+") != 1 or not text.lstrip().startswith("+")):
        raise InvalidFormat("Telefone com '+' em posição inválida: ele vem no início.")
    opening, closing = text.find("("), text.find(")")
    if text.count("(") != text.count(")") or text.count("(") > 1:
        raise InvalidFormat("Telefone com parênteses inválidos: use um par no DDD.")
    if opening > closing:
        raise InvalidFormat("Telefone com parênteses inválidos: use um par no DDD.")

    digits = only_digits(text)
    if has_plus:
        if not digits.startswith(_COUNTRY_CODE):
            raise InvalidFormat("Só há suporte a telefones do Brasil (+55).")
        digits = digits[len(_COUNTRY_CODE) :]
    elif len(digits) in (12, 13) and digits.startswith(_COUNTRY_CODE):
        # Sem "+", o 55 só é código de país com 12 ou 13 dígitos: o número
        # nacional tem 10 ou 11, então não há ambiguidade com o DDD 55 (RS).
        digits = digits[len(_COUNTRY_CODE) :]

    if len(digits) not in (10, 11):
        raise InvalidLength(
            f"Telefone deve ter 10 ou 11 dígitos com DDD (sem o +55), mas a "
            f"entrada tem {len(digits)}."
        )
    code, number = digits[:2], digits[2:]
    if opening != -1 and only_digits(text[opening + 1 : closing]) != code:
        raise InvalidFormat("Telefone com parênteses inválidos: use um par no DDD.")
    if not _ddd_is_valid(code):
        raise InvalidFormat("Telefone com DDD que não é usado no Brasil.")
    if len(number) == _MOBILE_LENGTH:
        if number[0] != _MOBILE_FIRST:
            raise InvalidFormat("Celular com 9 dígitos deve começar com 9.")
    elif number[0] not in _LANDLINE_FIRST:
        raise InvalidFormat(
            "Número de 8 dígitos deve ser de telefone fixo (começar com 2 a 6)."
        )
    return code, number


def validate(value: str) -> str:
    """Confere o telefone e diz o motivo se for inválido.

    Faz as mesmas checagens de :func:`is_valid`, mas em vez de ``False``
    lança uma exceção que explica o problema. As mensagens nunca repetem o
    valor recebido.

    Args:
        value: Telefone com ou sem máscara e com ou sem ``+55``, por exemplo
            ``"(11) 99999-9999"`` ou ``"+55 11 3333-4444"``.

    Returns:
        O número nacional só com dígitos (10 ou 11), sem o ``55``.

    Raises:
        TypeError: Se ``value`` não for ``str``.
        InvalidFormat: Se tiver caracteres ou parênteses ou ``+`` mal
            colocados, DDD inexistente, código de país diferente de ``55`` ou
            número que não começa como celular (9) nem como fixo (2 a 6).
        InvalidLength: Se tiver mais de 64 caracteres ou não tiver 10 ou 11
            dígitos (sem o ``55``).

    Note:
        Complexidade: tempo e espaço O(1) no pior caso. O tamanho é limitado
        a ``MAX_INPUT_LENGTH`` (64) antes de qualquer varredura; as buscas são
        numa string de 5 caracteres e num dicionário de 67 entradas.

    Examples:
        >>> validate("+55 (11) 99999-9999")
        '11999999999'
        >>> validate("(11) 7333-4444")
        Traceback (most recent call last):
            ...
        pybrdocs.exceptions.InvalidFormat: Número de 8 dígitos deve ser de telefone fixo (começar com 2 a 6).
    """  # noqa: E501 - a saída do doctest precisa ficar numa linha.
    code, number = _national_parts(value)
    return code + number


def is_valid(value: object) -> bool:
    """Diz se o telefone tem formato válido.

    Aceita com ou sem máscara, com ou sem ``+55``. Não confirma se a linha
    existe. Nunca lança exceção: qualquer entrada inválida, inclusive de outro
    tipo, retorna ``False``.

    Args:
        value: Telefone, por exemplo ``"(11) 99999-9999"``.

    Returns:
        ``True`` se for um celular (DDD mais 9 dígitos, começando em 9) ou um
        fixo (DDD mais 8 dígitos, começando de 2 a 6) de um DDD existente.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso, pelo mesmo motivo de
        :func:`validate`.

    Examples:
        >>> is_valid("(11) 99999-9999")
        True
        >>> is_valid("11 3333-4444")
        True
        >>> is_valid("(20) 99999-9999")
        False
    """
    try:
        _national_parts(value)
    except (TypeError, ValidationError):
        return False
    return True


def format(value: str) -> str:  # noqa: A001 - nome escolhido para a API.
    """Formata o telefone como ``(11) 99999-9999`` ou ``(11) 3333-4444``.

    Args:
        value: Telefone com ou sem máscara e com ou sem ``+55``.

    Returns:
        O telefone com a máscara nacional.

    Raises:
        TypeError: Se ``value`` não for ``str``.
        ValueError: Se o telefone for inválido (na prática,
            :class:`~pybrdocs.exceptions.InvalidFormat` ou
            :class:`~pybrdocs.exceptions.InvalidLength`).

    Note:
        Complexidade: tempo e espaço O(1) no pior caso, como :func:`validate`.

    Examples:
        >>> format("11999999999")
        '(11) 99999-9999'
        >>> format("+55 11 3333 4444")
        '(11) 3333-4444'
    """
    code, number = _national_parts(value)
    return f"({code}) {number[:-4]}-{number[-4:]}"


def to_e164(value: str) -> str:
    """Devolve o telefone no formato internacional E.164, ``+5511999999999``.

    Args:
        value: Telefone com ou sem máscara e com ou sem ``+55``.

    Returns:
        ``+55`` seguido do DDD e do número, sem separadores.

    Raises:
        TypeError: Se ``value`` não for ``str``.
        ValueError: Se o telefone for inválido.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso, como :func:`validate`.

    Examples:
        >>> to_e164("(11) 3333-4444")
        '+551133334444'
    """
    code, number = _national_parts(value)
    return f"+{_COUNTRY_CODE}{code}{number}"


def generate(
    masked: bool = False,
    rng: random.Random | None = None,
    *,
    mobile: bool = True,
) -> str:
    """Gera um telefone válido para testes (celular, ou fixo com ``mobile=False``).

    O número tem formato válido, mas é aleatório: pode, por acaso, ser o de uma
    pessoa real. Use só em testes e dados fictícios.

    Args:
        masked: Se ``True``, devolve no formato ``(11) 99999-9999``.
        rng: Gerador ``random.Random`` opcional, para resultados
            reproduzíveis. Se omitido, usa o gerador global do módulo
            ``random``.
        mobile: ``True`` (padrão) gera celular de 9 dígitos; ``False``, fixo
            de 8 (só por nome).

    Returns:
        Um telefone com 11 dígitos (celular) ou 10 (fixo), ou mascarado.

    Note:
        Complexidade: tempo e espaço O(1). Um sorteio de DDD e de 8 a 9 de
        dígitos, sem nova tentativa: toda combinação sorteada é válida.

    Examples:
        >>> import random
        >>> generate(rng=random.Random(2026))
        '32958813998'
        >>> is_valid(generate(masked=True, mobile=False))
        True
    """
    source = rng or random
    code = source.choice(_DDD_CODES)
    if mobile:
        number = _MOBILE_FIRST + "".join(str(source.randint(0, 9)) for _ in range(8))
    else:
        first = source.choice(_LANDLINE_FIRST)
        number = first + "".join(str(source.randint(0, 9)) for _ in range(7))
    phone = code + number
    return f"({code}) {number[:-4]}-{number[-4:]}" if masked else phone
