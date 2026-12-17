"""Meses do ano: de/para entre português e inglês, número e abreviação.

Não é um documento, e sim um dado de referência (ver o ADR 0017, que ampliou
o escopo do ``pybrdocs`` para dados de referência brasileiros). Por isso o
módulo não segue o protocolo :class:`~pybrdocs.types.Document`: não há
``format`` nem ``generate``, só a consulta.

Toda função aceita o mês como número (``3`` ou ``"03"``), nome completo
(``"março"``, ``"marco"``, ``"March"``) ou abreviação (``"mar"``, ``"Mar."``,
``"Sept"``), em português ou inglês, sem diferenciar maiúsculas e com ou sem
acento.

Fontes:

- Grafia dos meses em minúsculas em português: Acordo Ortográfico de 1990,
  Base XIX (escrito de memória, sem link oficial conferido).
- Abreviações da ABNT: NBR 6023:2025 (Referências), Anexo A, "Abreviatura
  dos meses". A norma é paga; o português foi conferido numa cópia publicada
  pela UFES (fevereiro e julho por dedução: a cópia veio cortada) e, do
  inglês, só "Feb.", "Mar.", "Apr.", "Aug.", "Sept." e "Nov." puderam ser
  conferidos. O resto ("Jan.", "May", "June", "July", "Oct.", "Dec.") foi
  escrito de memória.
- Abreviações de três letras: uso comum (``%b`` do ``strftime`` em inglês e
  o equivalente em português), sem norma oficial.

Examples:
    >>> from pybrdocs import meses
    >>> meses.name("March")
    'março'
    >>> meses.name("marco", lang="en")
    'March'
    >>> meses.abbreviation(9, lang="en")
    'Sep'
    >>> meses.number("dez.")
    12
"""

from __future__ import annotations

from typing import Literal

from ._utils import MAX_INPUT_LENGTH
from .exceptions import InvalidFormat, InvalidLength

__all__ = ["Language", "abbreviation", "is_valid", "name", "number"]

Language = Literal["pt", "en"]
"""Idioma da saída: ``"pt"`` (português) ou ``"en"`` (inglês)."""

# Índice 0 = janeiro. Em português os meses são nomes comuns e se escrevem com
# minúscula (Acordo Ortográfico de 1990, Base XIX); em inglês, com maiúscula.
_NAMES: dict[str, tuple[str, ...]] = {
    "pt": (
        "janeiro",
        "fevereiro",
        "março",
        "abril",
        "maio",
        "junho",
        "julho",
        "agosto",
        "setembro",
        "outubro",
        "novembro",
        "dezembro",
    ),
    "en": (
        "January",
        "February",
        "March",
        "April",
        "May",
        "June",
        "July",
        "August",
        "September",
        "October",
        "November",
        "December",
    ),
}

# Três letras, sem ponto: o formato de datas como "15/mar/2026" e do %b.
_SHORT: dict[str, tuple[str, ...]] = {
    "pt": (
        "jan",
        "fev",
        "mar",
        "abr",
        "mai",
        "jun",
        "jul",
        "ago",
        "set",
        "out",
        "nov",
        "dez",
    ),
    "en": (
        "Jan",
        "Feb",
        "Mar",
        "Apr",
        "May",
        "Jun",
        "Jul",
        "Aug",
        "Sep",
        "Oct",
        "Nov",
        "Dec",
    ),
}

# ABNT NBR 6023:2025, Anexo A (ver o docstring do módulo para o que foi
# conferido e o que foi escrito de memória). Nomes curtos não se abreviam
# ("maio", "May", "June", "July") e setembro em inglês vira "Sept.".
_ABNT: dict[str, tuple[str, ...]] = {
    "pt": (
        "jan.",
        "fev.",
        "mar.",
        "abr.",
        "maio",
        "jun.",
        "jul.",
        "ago.",
        "set.",
        "out.",
        "nov.",
        "dez.",
    ),
    "en": (
        "Jan.",
        "Feb.",
        "Mar.",
        "Apr.",
        "May",
        "June",
        "July",
        "Aug.",
        "Sept.",
        "Oct.",
        "Nov.",
        "Dec.",
    ),
}


def _build_lookup() -> dict[str, int]:
    # Tabela única de tudo que é aceito como entrada, já em minúsculas e sem o
    # ponto final. Montada uma vez, na importação: 12 meses x poucas formas.
    lookup: dict[str, int] = {}
    for table in (_NAMES, _SHORT, _ABNT):
        for words in table.values():
            for index, word in enumerate(words, start=1):
                lookup[word.lower().rstrip(".")] = index
    lookup["marco"] = 3  # "março" sem cedilha, comum em sistemas sem acento.
    for index in range(1, 13):
        lookup[str(index)] = index
        lookup[f"{index:02d}"] = index
    return lookup


_LOOKUP = _build_lookup()

_UNKNOWN = (
    "Mês não reconhecido: use o número (1 a 12), o nome ou a abreviação, "
    "em português ou inglês."
)


def _check_language(lang: object) -> str:
    if lang not in _NAMES:
        raise ValueError("lang deve ser 'pt' ou 'en'.")
    return str(lang)


def number(value: str | int) -> int:
    """Devolve o número do mês (1 a 12).

    Args:
        value: Número (``3`` ou ``"03"``), nome ou abreviação do mês, em
            português ou inglês. Maiúsculas, acento, espaços nas pontas e
            ponto final são ignorados.

    Returns:
        O número do mês, de 1 (janeiro) a 12 (dezembro).

    Raises:
        TypeError: Se ``value`` não for ``str`` nem ``int``.
        InvalidLength: Se ``value`` tiver mais de 64 caracteres (é um
            ``ValueError``).
        InvalidFormat: Se o mês não for reconhecido ou o número estiver fora
            de 1 a 12 (é um ``ValueError``). A mensagem não repete o valor.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso. O tamanho é checado
        antes de qualquer cópia (``MAX_INPUT_LENGTH``, 64), e a busca é num
        dicionário de tamanho fixo (cerca de 70 chaves).

    Examples:
        >>> number("Março")
        3
        >>> number("SEPT.")
        9
        >>> number(13)
        Traceback (most recent call last):
            ...
        pybrdocs.exceptions.InvalidFormat: Mês deve estar entre 1 e 12.
    """
    # bool é subclasse de int, mas True como "janeiro" seria um erro escondido.
    if isinstance(value, int) and not isinstance(value, bool):
        if 1 <= value <= 12:
            return value
        raise InvalidFormat("Mês deve estar entre 1 e 12.")
    if not isinstance(value, str):
        raise TypeError(f"Mês deve ser str ou int, não {type(value).__name__}")
    if len(value) > MAX_INPUT_LENGTH:
        raise InvalidLength(
            f"Mês longo demais: a entrada pode ter no máximo "
            f"{MAX_INPUT_LENGTH} caracteres."
        )
    # lower() e não casefold(): casefold transforma letras não ASCII em ASCII
    # (o "s longo", U+017F, vira "s"), e "set" com s longo passaria por
    # setembro. Só espaços e tabulação nas pontas (como em _utils): quebra de
    # linha torna a entrada inválida.
    # Só um ponto final é tirado: "mar." vale, "mar.." não.
    key = value.strip(" \t\u00a0").lower().removesuffix(".")
    month = _LOOKUP.get(key)
    if month is None:
        raise InvalidFormat(_UNKNOWN)
    return month


def is_valid(value: object) -> bool:
    """Diz se o valor é um mês reconhecido.

    Nunca lança exceção: qualquer entrada que :func:`number` recusaria,
    inclusive de outro tipo, retorna ``False``.

    Args:
        value: Número, nome ou abreviação do mês, em português ou inglês.

    Returns:
        ``True`` se :func:`number` aceitaria o valor.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso, como :func:`number`.

    Examples:
        >>> is_valid("fev")
        True
        >>> is_valid("Feb")
        True
        >>> is_valid("fevereiro de 2026")
        False
    """
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        return False
    try:
        number(value)
    except ValueError:
        return False
    return True


def name(value: str | int, *, lang: Language = "pt") -> str:
    """Devolve o nome completo do mês no idioma pedido.

    É o de/para entre inglês e português: ``name("March")`` dá ``"março"``
    e ``name("março", lang="en")`` dá ``"March"``.

    Args:
        value: Número, nome ou abreviação do mês, em português ou inglês.
        lang: Idioma da saída, ``"pt"`` (padrão) ou ``"en"``.

    Returns:
        O nome do mês: em minúsculas em português (``"março"``), com inicial
        maiúscula em inglês (``"March"``).

    Raises:
        TypeError: Se ``value`` não for ``str`` nem ``int``.
        ValueError: Se o mês não for reconhecido (na prática
            :class:`~pybrdocs.exceptions.InvalidFormat` ou
            :class:`~pybrdocs.exceptions.InvalidLength`) ou se ``lang`` não for
            ``"pt"`` nem ``"en"``.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso, como :func:`number`
        mais um acesso a uma tupla de 12 nomes.

    Examples:
        >>> name("Aug")
        'agosto'
        >>> name(8, lang="en")
        'August'
        >>> name("set", lang="en")
        'September'
    """
    language = _check_language(lang)
    return _NAMES[language][number(value) - 1]


def abbreviation(value: str | int, *, lang: Language = "pt", abnt: bool = False) -> str:
    """Devolve a abreviação do mês no idioma pedido.

    Por padrão, três letras sem ponto (``"jan"``, ``"Sep"``), o formato de
    datas como ``15/jan/2026``. Com ``abnt=True``, a abreviatura da ABNT
    NBR 6023, com ponto e sem abreviar os nomes curtos (``"jan."``,
    ``"maio"``, ``"Sept."``, ``"June"``).

    Args:
        value: Número, nome ou abreviação do mês, em português ou inglês.
        lang: Idioma da saída, ``"pt"`` (padrão) ou ``"en"``.
        abnt: Se ``True``, usa a abreviatura da NBR 6023.

    Returns:
        A abreviação: em minúsculas em português e com inicial maiúscula em
        inglês.

    Raises:
        TypeError: Se ``value`` não for ``str`` nem ``int``.
        ValueError: Se o mês não for reconhecido (na prática
            :class:`~pybrdocs.exceptions.InvalidFormat` ou
            :class:`~pybrdocs.exceptions.InvalidLength`) ou se ``lang`` não for
            ``"pt"`` nem ``"en"``.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso, como :func:`number`
        mais um acesso a uma tupla de 12 abreviações.

    Examples:
        >>> abbreviation("fevereiro")
        'fev'
        >>> abbreviation("May", abnt=True)
        'maio'
        >>> abbreviation("setembro", lang="en", abnt=True)
        'Sept.'
    """
    language = _check_language(lang)
    table = _ABNT if abnt else _SHORT
    return table[language][number(value) - 1]
