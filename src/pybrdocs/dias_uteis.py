"""Dias úteis: segunda a sexta que não são feriado.

Um dia é **útil** se não cai em sábado nem domingo e não é um dos feriados de
:mod:`pybrdocs.feriados` (nacionais e, com ``uf=``, os da UF). A definição é só
essa: Carnaval, Quarta-feira de Cinzas e Corpus Christi são pontos
facultativos e **não** contam como feriado, embora bancos e muitos órgãos não
funcionem neles. Quem precisa deles pode somá-los por fora: o domingo de
Páscoa de :func:`pybrdocs.feriados.easter` menos 47 dias é a terça-feira de
Carnaval, e mais 60 dias é Corpus Christi. Feriados municipais também ficam de
fora, e a lei de feriados pode mudar (ver ADR 0020 e ADR 0023).

Os anos aceitos são os de :mod:`pybrdocs.feriados` (2003 a 9999); fora deles as
funções lançam ``ValueError``, em vez de tratar todo dia útil como feriado ou
o contrário. Uma UF sem feriados estaduais modelados também lança
``ValueError``.

Examples:
    >>> from datetime import date
    >>> from pybrdocs import dias_uteis
    >>> dias_uteis.is_business_day(date(2026, 4, 3))  # Sexta-feira da Paixão
    False
    >>> dias_uteis.next_business_day(date(2026, 4, 2))
    datetime.date(2026, 4, 6)
    >>> dias_uteis.add_business_days(date(2026, 4, 2), 5)
    datetime.date(2026, 4, 10)
    >>> dias_uteis.count_business_days(date(2026, 4, 1), date(2026, 5, 1))
    20
"""

from __future__ import annotations

from datetime import date, datetime, timedelta

from .feriados import holidays, is_holiday

__all__ = [
    "add_business_days",
    "count_business_days",
    "is_business_day",
    "next_business_day",
]

# Limite de add_business_days: o laço anda um dia por vez, então o tempo cresce
# com o número de dias úteis pedido. 10.000 são cerca de 40 anos e custam
# cerca de 50 ms (medido em 2026-12-17); passar disso lança ValueError (ADR 0010).
_MAX_DAYS = 10_000

_WEEKEND_FIRST = 5  # date.weekday(): sábado é 5 e domingo é 6.


def _as_date(day: object) -> date:
    # Recebe object porque a checagem existe para quem passa outro tipo sem
    # type checker (o mesmo motivo de _utils.ensure_str).
    if not isinstance(day, date):
        raise TypeError("O dia deve ser datetime.date ou datetime.datetime.")
    # datetime é subclasse de date; só a data conta.
    return day.date() if isinstance(day, datetime) else day


def _check_days(days: object) -> int:
    # bool é subclasse de int, mas True como quantidade é quase certamente erro.
    if not isinstance(days, int) or isinstance(days, bool):
        raise TypeError("days deve ser int.")
    if abs(days) > _MAX_DAYS:
        raise ValueError(f"days pode ir no máximo até {_MAX_DAYS} dias úteis.")
    return days


def _is_weekday(day: date) -> bool:
    return day.weekday() < _WEEKEND_FIRST


def is_business_day(day: date, *, uf: str | None = None) -> bool:
    """Diz se o dia é útil: não é sábado, domingo nem feriado.

    Args:
        day: O dia a conferir (``date`` ou ``datetime``; só a data conta).
        uf: Sigla da UF, só por nome, para somar os feriados estaduais.
            ``None`` (padrão) usa só os nacionais.

    Returns:
        ``True`` se o dia é de segunda a sexta e não é feriado.

    Raises:
        TypeError: Se ``day`` não for ``date`` nem ``datetime``, ou ``uf``
            não for ``str``.
        ValueError: Se o ano estiver fora de 2003 a 9999 ou ``uf`` não tiver
            feriados modelados.

    Note:
        Complexidade: tempo e espaço O(1), a de :func:`pybrdocs.feriados.is_holiday`
        (lista de no máximo uns dez feriados).

    Examples:
        >>> is_business_day(date(2026, 4, 2))
        True
        >>> is_business_day(date(2026, 4, 3)), is_business_day(date(2026, 4, 4))
        (False, False)
        >>> is_business_day(date(2026, 9, 21), uf="RS")
        True
        >>> is_business_day(date(2026, 9, 20), uf="RS")  # domingo e feriado
        False
    """
    day = _as_date(day)
    # Confere o ano e a UF mesmo num fim de semana, para que o erro não
    # dependa do dia da semana.
    holiday = is_holiday(day, uf=uf)
    return _is_weekday(day) and not holiday


def add_business_days(day: date, days: int, *, uf: str | None = None) -> date:
    """Anda ``days`` dias úteis a partir de ``day`` (para trás, se negativo).

    O dia de partida não conta, seja ele útil ou não: ``days=1`` dá o primeiro
    dia útil depois de ``day`` e ``days=-1``, o último antes. Com ``days=0``,
    devolve ``day`` sem mudar (mesmo que não seja útil).

    Args:
        day: O dia de partida (``date`` ou ``datetime``; só a data conta).
        days: Quantos dias úteis andar, de -10.000 a 10.000.
        uf: Sigla da UF, só por nome. ``None`` (padrão) usa só os nacionais.

    Returns:
        O ``date`` de chegada (um dia útil, se ``days`` não for zero).

    Raises:
        TypeError: Se ``day`` não for ``date`` nem ``datetime``, ``days`` não
            for ``int`` ou ``uf`` não for ``str``.
        ValueError: Se ``days`` passar de 10.000 em valor absoluto, o ano do
            dia de partida ou do de chegada ficar fora de 2003 a 9999 ou
            ``uf`` não tiver feriados modelados.

    Note:
        Complexidade: tempo O(n) e espaço O(1), com n = ``abs(days)``, limitado
        a 10.000. O laço anda um dia por vez, e cada dia custa O(1) (a consulta
        a :func:`pybrdocs.feriados.is_holiday`, só nos dias de semana). Há cerca
        de 1,4 dia corrido por dia útil.

    Examples:
        >>> add_business_days(date(2026, 4, 2), 1)  # a sexta é a Paixão
        datetime.date(2026, 4, 6)
        >>> add_business_days(date(2026, 4, 6), -1)
        datetime.date(2026, 4, 2)
        >>> add_business_days(date(2026, 4, 4), 0)  # sábado, sem mudar
        datetime.date(2026, 4, 4)
    """
    start = _as_date(day)
    days = _check_days(days)
    # Valida o dia de partida (ano e UF) mesmo com days == 0.
    is_holiday(start, uf=uf)
    step = timedelta(days=1 if days > 0 else -1)
    remaining = abs(days)
    current = start
    while remaining:
        try:
            current += step
        except OverflowError:
            raise ValueError(
                "O resultado sai do intervalo de datas suportado."
            ) from None
        if _is_weekday(current) and not is_holiday(current, uf=uf):
            remaining -= 1
    return current


def next_business_day(day: date, *, uf: str | None = None) -> date:
    """Devolve o primeiro dia útil depois de ``day``.

    É ``add_business_days(day, 1)``: o próprio ``day`` não conta, mesmo que
    seja útil.

    Args:
        day: O dia de partida (``date`` ou ``datetime``).
        uf: Sigla da UF, só por nome. ``None`` (padrão) usa só os nacionais.

    Returns:
        O primeiro dia útil estritamente depois de ``day``.

    Raises:
        TypeError: Como :func:`add_business_days`.
        ValueError: Como :func:`add_business_days`.

    Note:
        Complexidade: tempo e espaço O(1). O laço de
        :func:`add_business_days` com ``days=1`` passa por, no máximo, uns
        dez dias seguidos (um feriado que emenda com o fim de semana).

    Examples:
        >>> next_business_day(date(2026, 4, 2))
        datetime.date(2026, 4, 6)
        >>> next_business_day(date(2026, 12, 24))  # 25 é feriado, 26 é sábado
        datetime.date(2026, 12, 28)
    """
    return add_business_days(day, 1, uf=uf)


def count_business_days(start: date, end: date, *, uf: str | None = None) -> int:
    """Conta os dias úteis de ``start`` até ``end``, sem contar ``end``.

    O intervalo é fechado em ``start`` e aberto em ``end``, como ``range``:
    ``count_business_days(d, d)`` é ``0``.

    Args:
        start: Primeiro dia contado (``date`` ou ``datetime``).
        end: Dia em que a contagem para, sem entrar nela.
        uf: Sigla da UF, só por nome. ``None`` (padrão) usa só os nacionais.

    Returns:
        Quantos dias do intervalo são úteis.

    Raises:
        TypeError: Se ``start`` ou ``end`` não for ``date`` nem ``datetime``,
            ou ``uf`` não for ``str``.
        ValueError: Se ``end`` for antes de ``start``, algum ano do intervalo
            ficar fora de 2003 a 9999 ou ``uf`` não tiver feriados modelados.

    Note:
        Complexidade: tempo O(y) e espaço O(1), com y = número de anos do
        intervalo (no máximo 7.997). Os dias de semana saem de aritmética com
        semanas inteiras (sem laço sobre os dias), e os feriados que caem em
        dia de semana saem de uma chamada a :func:`pybrdocs.feriados.holidays`
        por ano, de custo O(1).

    Examples:
        >>> count_business_days(date(2026, 4, 1), date(2026, 5, 1))
        20
        >>> count_business_days(date(2026, 1, 1), date(2027, 1, 1))
        252
        >>> count_business_days(date(2026, 4, 6), date(2026, 4, 6))
        0
    """
    first, last = _as_date(start), _as_date(end)
    if last < first:
        raise ValueError("end não pode ser antes de start.")
    total = (last - first).days
    # Segunda a sexta: 5 por semana inteira, mais os dias da sobra (até 6).
    weeks, extra = divmod(total, 7)
    count = weeks * 5 + sum(
        _is_weekday(first + timedelta(days=offset)) for offset in range(extra)
    )
    # Tira os feriados que caem em dia de semana dentro do intervalo. Um
    # conjunto porque o mesmo dia pode ter feriado nacional e estadual.
    for year in range(first.year, last.year + 1):
        days_off = {holiday.date for holiday in holidays(year, uf=uf)}
        count -= sum(1 for d in days_off if first <= d < last and _is_weekday(d))
    return count
