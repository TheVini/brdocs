"""Dias úteis: segunda a sexta que não são feriado.

Um dia é **útil** se não cai em sábado nem domingo e não é um dos feriados de
:mod:`pybrdocs.feriados` (nacionais e, com ``uf=``, os da UF). Por padrão,
Carnaval e Corpus Christi são pontos facultativos e **não** contam como
feriado, embora bancos e muitos órgãos não funcionem neles. Com
``optional_days=True`` (só por nome, em todas as funções), a segunda e a terça
de Carnaval e o Corpus Christi também deixam de ser úteis (ADR 0027). A
Quarta-feira de Cinzas continua útil: o ponto facultativo vale só até as 14
horas. Feriados municipais ficam de fora, e a lei de feriados pode mudar (ver
ADR 0020, 0023 e 0027).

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
    >>> dias_uteis.is_business_day(date(2026, 6, 4))  # Corpus Christi
    True
    >>> dias_uteis.is_business_day(date(2026, 6, 4), optional_days=True)
    False
"""

from __future__ import annotations

from datetime import date, datetime, timedelta

from .feriados import easter, holidays, is_holiday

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


def _check_flag(optional_days: object) -> bool:
    # Só bool: um valor "verdadeiro" qualquer (1, "sim") esconderia o engano.
    if not isinstance(optional_days, bool):
        raise TypeError("optional_days deve ser bool.")
    return optional_days


def _is_weekday(day: date) -> bool:
    return day.weekday() < _WEEKEND_FIRST


def _optional_days_of(year: int) -> set[date]:
    # Pontos facultativos por regra, a partir do domingo de Páscoa. Fonte: a
    # Portaria MGI 11.460/2025 (2026) lista a segunda e a terça de Carnaval e
    # Corpus Christi como ponto facultativo; a regra de contar pela Páscoa
    # (48 e 47 dias antes, 60 depois) é a do calendário litúrgico e confere com
    # as datas dessa portaria (16 e 17/2 e 4/6/2026). A Quarta-feira de Cinzas
    # fica de fora porque o ponto facultativo vale só até as 14 horas. Que o
    # mesmo vale em todos os anos é uma suposição (ADR 0027).
    sunday = easter(year)
    return {
        sunday - timedelta(days=48),
        sunday - timedelta(days=47),
        sunday + timedelta(days=60),
    }


def _is_off(day: date, uf: str | None, optional_days: bool) -> bool:
    # Feriado, ou ponto facultativo se pedido. Sempre consulta is_holiday
    # primeiro: ele confere o ano e a UF. O RJ já tem a terça de Carnaval como
    # feriado; a união não conta o dia duas vezes.
    return is_holiday(day, uf=uf) or (
        optional_days and day in _optional_days_of(day.year)
    )


def is_business_day(
    day: date, *, uf: str | None = None, optional_days: bool = False
) -> bool:
    """Diz se o dia é útil: não é sábado, domingo nem feriado.

    Args:
        day: O dia a conferir (``date`` ou ``datetime``; só a data conta).
        uf: Sigla da UF, só por nome, para somar os feriados estaduais.
            ``None`` (padrão) usa só os nacionais.
        optional_days: Só por nome. ``True`` também trata como não úteis a
            segunda e a terça de Carnaval e o Corpus Christi (pontos
            facultativos). ``False`` (padrão) não muda o resultado de antes.

    Returns:
        ``True`` se o dia é de segunda a sexta e não é feriado.

    Raises:
        TypeError: Se ``day`` não for ``date`` nem ``datetime``, ``uf`` não
            for ``str`` ou ``optional_days`` não for ``bool``.
        ValueError: Se o ano estiver fora de 2003 a 9999 ou ``uf`` não tiver
            feriados modelados.

    Note:
        Complexidade: tempo e espaço O(1), a de :func:`pybrdocs.feriados.is_holiday`
        (lista de no máximo uns dez feriados), mais o cálculo da Páscoa, também O(1),
        quando ``optional_days=True``.

    Examples:
        >>> is_business_day(date(2026, 4, 2))
        True
        >>> is_business_day(date(2026, 4, 3)), is_business_day(date(2026, 4, 4))
        (False, False)
        >>> is_business_day(date(2026, 9, 21), uf="RS")
        True
        >>> is_business_day(date(2026, 9, 20), uf="RS")  # domingo e feriado
        False
        >>> is_business_day(date(2026, 2, 16)), is_business_day(
        ...     date(2026, 2, 16), optional_days=True
        ... )  # segunda de Carnaval
        (True, False)
    """
    day = _as_date(day)
    optional_days = _check_flag(optional_days)
    # Confere o ano e a UF mesmo num fim de semana, para que o erro não
    # dependa do dia da semana.
    off = _is_off(day, uf, optional_days)
    return _is_weekday(day) and not off


def add_business_days(
    day: date, days: int, *, uf: str | None = None, optional_days: bool = False
) -> date:
    """Anda ``days`` dias úteis a partir de ``day`` (para trás, se negativo).

    O dia de partida não conta, seja ele útil ou não: ``days=1`` dá o primeiro
    dia útil depois de ``day`` e ``days=-1``, o último antes. Com ``days=0``,
    devolve ``day`` sem mudar (mesmo que não seja útil).

    Args:
        day: O dia de partida (``date`` ou ``datetime``; só a data conta).
        days: Quantos dias úteis andar, de -10.000 a 10.000.
        uf: Sigla da UF, só por nome. ``None`` (padrão) usa só os nacionais.
        optional_days: Só por nome. ``True`` também trata como não úteis a
            segunda e a terça de Carnaval e o Corpus Christi (pontos
            facultativos). ``False`` (padrão) não muda o resultado de antes.

    Returns:
        O ``date`` de chegada (um dia útil, se ``days`` não for zero).

    Raises:
        TypeError: Se ``day`` não for ``date`` nem ``datetime``, ``days`` não
            for ``int``, ``uf`` não for ``str`` ou ``optional_days`` não for ``bool``.
        ValueError: Se ``days`` passar de 10.000 em valor absoluto, o ano do
            dia de partida ou do de chegada ficar fora de 2003 a 9999 ou
            ``uf`` não tiver feriados modelados.

    Note:
        Complexidade: tempo O(n) e espaço O(1), com n = ``abs(days)``, limitado
        a 10.000. O laço anda um dia por vez, e cada dia custa O(1) (a consulta
        a :func:`pybrdocs.feriados.is_holiday`, só nos dias de semana, e, com
        ``optional_days=True``, o cálculo da Páscoa do ano, também O(1)). Há
        cerca de 1,4 dia corrido por dia útil.

    Examples:
        >>> add_business_days(date(2026, 4, 2), 1)  # a sexta é a Paixão
        datetime.date(2026, 4, 6)
        >>> add_business_days(date(2026, 4, 6), -1)
        datetime.date(2026, 4, 2)
        >>> add_business_days(date(2026, 4, 4), 0)  # sábado, sem mudar
        datetime.date(2026, 4, 4)
        >>> add_business_days(date(2026, 2, 13), 1, optional_days=True)
        datetime.date(2026, 2, 18)
    """
    start = _as_date(day)
    days = _check_days(days)
    optional_days = _check_flag(optional_days)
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
        if _is_weekday(current) and not _is_off(current, uf, optional_days):
            remaining -= 1
    return current


def next_business_day(
    day: date, *, uf: str | None = None, optional_days: bool = False
) -> date:
    """Devolve o primeiro dia útil depois de ``day``.

    É ``add_business_days(day, 1)``: o próprio ``day`` não conta, mesmo que
    seja útil.

    Args:
        day: O dia de partida (``date`` ou ``datetime``).
        uf: Sigla da UF, só por nome. ``None`` (padrão) usa só os nacionais.
        optional_days: Só por nome. ``True`` também trata como não úteis a
            segunda e a terça de Carnaval e o Corpus Christi (pontos
            facultativos). ``False`` (padrão) não muda o resultado de antes.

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
        >>> next_business_day(date(2026, 6, 3), optional_days=True)  # 4 é Corpus
        datetime.date(2026, 6, 5)
    """
    return add_business_days(day, 1, uf=uf, optional_days=optional_days)


def count_business_days(
    start: date, end: date, *, uf: str | None = None, optional_days: bool = False
) -> int:
    """Conta os dias úteis de ``start`` até ``end``, sem contar ``end``.

    O intervalo é fechado em ``start`` e aberto em ``end``, como ``range``:
    ``count_business_days(d, d)`` é ``0``.

    Args:
        start: Primeiro dia contado (``date`` ou ``datetime``).
        end: Dia em que a contagem para, sem entrar nela.
        uf: Sigla da UF, só por nome. ``None`` (padrão) usa só os nacionais.
        optional_days: Só por nome. ``True`` também trata como não úteis a
            segunda e a terça de Carnaval e o Corpus Christi (pontos
            facultativos). ``False`` (padrão) não muda o resultado de antes.

    Returns:
        Quantos dias do intervalo são úteis.

    Raises:
        TypeError: Se ``start`` ou ``end`` não for ``date`` nem ``datetime``,
            ``uf`` não for ``str`` ou ``optional_days`` não for ``bool``.
        ValueError: Se ``end`` for antes de ``start``, algum ano do intervalo
            ficar fora de 2003 a 9999 ou ``uf`` não tiver feriados modelados.

    Note:
        Complexidade: tempo O(y) e espaço O(1), com y = número de anos do
        intervalo (no máximo 7.997). Os dias de semana saem de aritmética com
        semanas inteiras (sem laço sobre os dias), e os feriados que caem em
        dia de semana saem de uma chamada a :func:`pybrdocs.feriados.holidays`
        por ano, de custo O(1) (com ``optional_days=True``, mais o cálculo da
        Páscoa do ano, também O(1)).

    Examples:
        >>> count_business_days(date(2026, 4, 1), date(2026, 5, 1))
        20
        >>> count_business_days(date(2026, 1, 1), date(2027, 1, 1))
        252
        >>> count_business_days(date(2026, 4, 6), date(2026, 4, 6))
        0
        >>> count_business_days(date(2026, 2, 1), date(2026, 3, 1))
        20
        >>> count_business_days(date(2026, 2, 1), date(2026, 3, 1), optional_days=True)
        18
    """
    first, last = _as_date(start), _as_date(end)
    optional_days = _check_flag(optional_days)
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
        if optional_days:
            days_off |= _optional_days_of(year)
        count -= sum(1 for d in days_off if first <= d < last and _is_weekday(d))
    return count
