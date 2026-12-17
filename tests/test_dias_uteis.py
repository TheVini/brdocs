"""Testes dos dias úteis (ADR 0023)."""

from datetime import date, datetime, timedelta

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from pybrdocs import dias_uteis, feriados
from pybrdocs.dias_uteis import (
    add_business_days,
    count_business_days,
    is_business_day,
    next_business_day,
)

UFS = [None, "SP", "RS", "MG"]
days_2026_2040 = st.dates(min_value=date(2026, 1, 1), max_value=date(2040, 12, 31))
ufs = st.sampled_from(UFS)


def naive_is_business_day(day: date, uf: str | None) -> bool:
    # Referência lenta e óbvia: dia de semana e fora da lista de feriados.
    return day.weekday() < 5 and day not in {
        h.date for h in feriados.holidays(day.year, uf=uf)
    }


@pytest.mark.parametrize(
    ("day", "expected"),
    [
        (date(2026, 4, 2), True),  # quinta
        (date(2026, 4, 3), False),  # Sexta-feira da Paixão
        (date(2026, 4, 4), False),  # sábado
        (date(2026, 4, 5), False),  # domingo
        (date(2026, 4, 6), True),  # segunda
        (date(2026, 12, 25), False),  # Natal, sexta
        (date(2026, 11, 20), False),  # Consciência Negra, sexta
        (date(2023, 11, 20), True),  # antes da Lei 14.759/2023
        (datetime(2026, 4, 2, 23, 59), True),
    ],
)
def test_is_business_day(day, expected):
    assert is_business_day(day) is expected


def test_state_holidays_count_only_with_uf():
    assert is_business_day(date(2026, 7, 9)) is True  # quinta
    assert is_business_day(date(2026, 7, 9), uf="SP") is False
    assert is_business_day(date(2026, 7, 9), uf="rs") is True


def test_next_business_day():
    assert next_business_day(date(2026, 4, 2)) == date(2026, 4, 6)
    assert next_business_day(date(2026, 4, 3)) == date(2026, 4, 6)
    assert next_business_day(date(2026, 4, 6)) == date(2026, 4, 7)
    # Natal na sexta, sábado e domingo: o próximo é a segunda.
    assert next_business_day(date(2026, 12, 24)) == date(2026, 12, 28)
    assert next_business_day(datetime(2026, 4, 2, 10)) == date(2026, 4, 6)


def test_add_business_days():
    assert add_business_days(date(2026, 4, 2), 5) == date(2026, 4, 10)
    assert add_business_days(date(2026, 4, 6), -1) == date(2026, 4, 2)
    assert add_business_days(date(2026, 4, 2), 0) == date(2026, 4, 2)
    assert add_business_days(date(2026, 4, 4), 0) == date(2026, 4, 4)  # sábado
    assert add_business_days(date(2026, 4, 4), 1) == date(2026, 4, 6)
    assert add_business_days(date(2026, 4, 4), -1) == date(2026, 4, 2)
    assert add_business_days(date(2026, 7, 8), 1, uf="SP") == date(2026, 7, 10)
    assert add_business_days(date(2026, 7, 8), 1) == date(2026, 7, 9)


def test_count_business_days():
    assert count_business_days(date(2026, 4, 1), date(2026, 5, 1)) == 20
    assert count_business_days(date(2026, 1, 1), date(2027, 1, 1)) == 252
    assert count_business_days(date(2026, 4, 6), date(2026, 4, 6)) == 0
    # O fim não entra: de segunda a sexta são 4 dias úteis, e a sexta fica fora.
    assert count_business_days(date(2026, 4, 6), date(2026, 4, 10)) == 4
    assert count_business_days(date(2026, 4, 6), date(2026, 4, 11)) == 5
    assert count_business_days(datetime(2026, 4, 6, 9), datetime(2026, 4, 8, 9)) == 2
    # 20 de setembro de 2027 é segunda; o 7 de setembro é terça.
    assert count_business_days(date(2027, 9, 1), date(2027, 10, 1), uf="RS") == 20
    assert count_business_days(date(2027, 9, 1), date(2027, 10, 1)) == 21


def test_count_the_whole_supported_range_is_fast_and_exact():
    # 7.997 anos sem laço sobre os dias. 2003-01-01 a 9999-12-31.
    total = count_business_days(date(2003, 1, 1), date(9999, 12, 31))
    assert total == naive_total(
        date(2003, 1, 1), date(2030, 1, 1)
    ) + count_business_days(date(2030, 1, 1), date(9999, 12, 31))


def naive_total(start: date, end: date) -> int:
    return sum(
        naive_is_business_day(start + timedelta(days=n), None)
        for n in range((end - start).days)
    )


@given(days_2026_2040, st.integers(0, 800), ufs)
@settings(max_examples=150)
def test_count_matches_naive_loop(start, length, uf):
    end = start + timedelta(days=length)
    expected = sum(
        naive_is_business_day(start + timedelta(days=n), uf) for n in range(length)
    )
    assert count_business_days(start, end, uf=uf) == expected


@given(days_2026_2040, st.integers(-400, 400), ufs)
@settings(max_examples=150)
def test_add_lands_on_a_business_day_and_matches_count(day, days, uf):
    result = add_business_days(day, days, uf=uf)
    if days == 0:
        assert result == day
        return
    assert is_business_day(result, uf=uf)
    if days > 0:
        # Os dias úteis de day+1 até result, inclusive, são exatamente `days`.
        assert (
            count_business_days(
                day + timedelta(days=1), result + timedelta(days=1), uf=uf
            )
            == days
        )
    else:
        # Simétrico, de result até day, sem contar day.
        assert count_business_days(result, day, uf=uf) == -days


@given(days_2026_2040, ufs)
def test_next_is_after_and_nothing_in_between(day, uf):
    following = next_business_day(day, uf=uf)
    assert following > day
    assert is_business_day(following, uf=uf)
    assert count_business_days(day + timedelta(days=1), following, uf=uf) == 0


def test_errors():
    with pytest.raises(TypeError):
        is_business_day("2026-04-02")  # type: ignore[arg-type]  # pyright: ignore[reportArgumentType]
    with pytest.raises(TypeError):
        next_business_day(None)  # type: ignore[arg-type]  # pyright: ignore[reportArgumentType]
    with pytest.raises(TypeError):
        count_business_days(date(2026, 1, 1), "x")  # type: ignore[arg-type]  # pyright: ignore[reportArgumentType]
    for bad in ("1", 1.5, None, True):
        with pytest.raises(TypeError):
            add_business_days(date(2026, 4, 2), bad)  # type: ignore[arg-type]  # pyright: ignore[reportArgumentType]
    with pytest.raises(TypeError):
        is_business_day(date(2026, 4, 2), uf=1)  # type: ignore[arg-type]  # pyright: ignore[reportArgumentType]
    with pytest.raises(ValueError, match="UFs suportadas"):
        is_business_day(date(2026, 4, 2), uf="ZZ")
    with pytest.raises(ValueError, match="UFs suportadas"):
        add_business_days(date(2026, 4, 2), 0, uf="ZZ")
    with pytest.raises(ValueError, match="end"):
        count_business_days(date(2026, 4, 2), date(2026, 4, 1))
    # days acima do limite
    with pytest.raises(ValueError, match="10000"):
        add_business_days(date(2026, 4, 2), 10_001)
    with pytest.raises(ValueError, match="10000"):
        add_business_days(date(2026, 4, 2), -10_001)


@pytest.mark.parametrize(
    "call",
    [
        lambda: is_business_day(date(2002, 12, 31)),
        lambda: is_business_day(date(2002, 12, 28)),  # sábado também erra
        lambda: add_business_days(date(2002, 12, 31), 0),
        lambda: add_business_days(date(2003, 1, 2), -1),
        lambda: count_business_days(date(2002, 12, 31), date(2003, 1, 5)),
        lambda: next_business_day(date(9999, 12, 31)),
        lambda: add_business_days(date(9999, 12, 20), 10),
    ],
)
def test_outside_supported_years_raises(call):
    with pytest.raises(ValueError):
        call()


def test_limits_are_accepted():
    # 10.000 dias úteis são cerca de 40 anos.
    assert add_business_days(date(2026, 4, 2), 10_000) > date(2060, 1, 1)
    assert add_business_days(date(2060, 4, 2), -10_000) < date(2026, 1, 1)


def test_module_does_not_change_feriados():
    # ADR 0020: feriados segue só com feriados.
    assert "is_business_day" not in feriados.__all__
    assert dias_uteis.__all__ == [
        "add_business_days",
        "count_business_days",
        "is_business_day",
        "next_business_day",
    ]


# Mutação: o uf do next_business_day tem que chegar ao add_business_days e as
# mensagens de erro precisam dizer o que está errado.
def test_next_business_day_passes_uf_on():
    # 9/7/2026 (quinta) é feriado só em SP.
    assert next_business_day(date(2026, 7, 8)) == date(2026, 7, 9)
    assert next_business_day(date(2026, 7, 8), uf="SP") == date(2026, 7, 10)


def test_error_messages_say_what_is_wrong():
    with pytest.raises(TypeError) as info:
        is_business_day("2026-04-02")  # type: ignore[arg-type]  # pyright: ignore[reportArgumentType]
    assert str(info.value) == "O dia deve ser datetime.date ou datetime.datetime."
    with pytest.raises(TypeError) as info:
        add_business_days(date(2026, 4, 2), 1.5)  # type: ignore[arg-type]  # pyright: ignore[reportArgumentType]
    assert str(info.value) == "days deve ser int."
    with pytest.raises(ValueError) as info2:
        count_business_days(date(2026, 4, 2), date(2026, 4, 1))
    assert str(info2.value) == "end não pode ser antes de start."


def test_overflow_message():
    with pytest.raises(ValueError) as info:
        add_business_days(date(9999, 12, 30), 5)
    assert str(info.value) == "O resultado sai do intervalo de datas suportado."


# --- optional_days: pontos facultativos (ADR 0027) ---------------------------

# (segunda de Carnaval, terça de Carnaval, Corpus Christi), conferidos com a
# Páscoa de cada ano (2026 é o da Portaria MGI 11.460/2025; 9999 conferido com
# python-dateutil).
OPTIONAL = [
    (2003, date(2003, 3, 3), date(2003, 3, 4), date(2003, 6, 19)),
    (2024, date(2024, 2, 12), date(2024, 2, 13), date(2024, 5, 30)),
    (2025, date(2025, 3, 3), date(2025, 3, 4), date(2025, 6, 19)),
    (2026, date(2026, 2, 16), date(2026, 2, 17), date(2026, 6, 4)),
    (2027, date(2027, 2, 8), date(2027, 2, 9), date(2027, 5, 27)),
    (9999, date(9999, 2, 8), date(9999, 2, 9), date(9999, 5, 27)),
]


@pytest.mark.parametrize(("year", "monday", "tuesday", "corpus"), OPTIONAL)
def test_optional_days_by_year(year, monday, tuesday, corpus):
    assert easter_minus(year, 48) == monday
    assert easter_minus(year, 47) == tuesday
    assert easter_minus(year, -60) == corpus
    for day in (monday, tuesday, corpus):
        assert is_business_day(day)  # padrão: continuam úteis
        assert not is_business_day(day, optional_days=True)
        assert is_business_day(day, optional_days=False)
    # A quarta-feira de Cinzas e a quinta-feira antes do Carnaval seguem úteis.
    ash = tuesday + timedelta(days=1)
    assert is_business_day(ash, optional_days=True)
    assert is_business_day(monday - timedelta(days=3), optional_days=True)


def easter_minus(year: int, days: int) -> date:
    return feriados.easter(year) - timedelta(days=days)


def test_default_is_unchanged():
    day = date(2026, 6, 4)
    assert is_business_day(day) == is_business_day(day, optional_days=False)
    assert next_business_day(date(2026, 2, 13)) == date(2026, 2, 16)
    assert add_business_days(date(2026, 6, 3), 1) == date(2026, 6, 4)
    assert count_business_days(date(2026, 2, 1), date(2026, 3, 1)) == 20


def test_optional_days_next_add_and_count():
    assert next_business_day(date(2026, 2, 13), optional_days=True) == date(2026, 2, 18)
    assert next_business_day(date(2026, 6, 3), optional_days=True) == date(2026, 6, 5)
    assert add_business_days(date(2026, 2, 18), -1, optional_days=True) == date(
        2026, 2, 13
    )
    assert add_business_days(date(2026, 6, 5), -1, optional_days=True) == date(
        2026, 6, 3
    )
    assert add_business_days(date(2026, 2, 13), 0, optional_days=True) == date(
        2026, 2, 13
    )
    assert (
        count_business_days(date(2026, 2, 1), date(2026, 3, 1), optional_days=True)
        == 18
    )
    assert (
        count_business_days(date(2026, 6, 1), date(2026, 7, 1), optional_days=True)
        == 21
    )
    assert count_business_days(date(2026, 6, 1), date(2026, 7, 1)) == 22


def test_optional_days_with_uf_does_not_double_count():
    # RJ já tem a terça de Carnaval como feriado (Lei 5.243/2008): a união não
    # tira o mesmo dia duas vezes.
    assert not is_business_day(date(2026, 2, 17), uf="RJ")
    assert not is_business_day(date(2026, 2, 17), uf="RJ", optional_days=True)
    assert count_business_days(date(2026, 2, 1), date(2026, 3, 1), uf="RJ") == 19
    assert (
        count_business_days(
            date(2026, 2, 1), date(2026, 3, 1), uf="RJ", optional_days=True
        )
        == 18
    )
    # A segunda de Carnaval e o Corpus Christi só saem com a opção.
    assert is_business_day(date(2026, 2, 16), uf="RJ")
    assert not is_business_day(date(2026, 2, 16), uf="RJ", optional_days=True)
    # Com SP, os pontos facultativos somam aos feriados estaduais (9 de julho).
    assert (
        count_business_days(
            date(2026, 6, 1), date(2026, 8, 1), uf="SP", optional_days=True
        )
        == count_business_days(date(2026, 6, 1), date(2026, 8, 1), uf="SP") - 1
    )
    assert next_business_day(date(2026, 2, 13), uf="RJ", optional_days=True) == date(
        2026, 2, 18
    )


@settings(max_examples=60, deadline=None)
@given(
    start=days_2026_2040,
    length=st.integers(min_value=0, max_value=800),
    uf=ufs,
)
def test_optional_count_matches_naive_loop(start, length, uf):
    end = start + timedelta(days=length)

    def naive(day):
        return naive_is_business_day(day, uf) and day not in optional_dates(day.year)

    expected = sum(naive(start + timedelta(days=i)) for i in range(length))
    assert count_business_days(start, end, uf=uf, optional_days=True) == expected
    assert is_business_day(start, uf=uf, optional_days=True) == naive(start)


def optional_dates(year: int) -> set[date]:
    return {
        easter_minus(year, 48),
        easter_minus(year, 47),
        easter_minus(year, -60),
    }


@settings(max_examples=60, deadline=None)
@given(day=days_2026_2040, days=st.integers(min_value=1, max_value=300), uf=ufs)
def test_optional_add_lands_on_a_business_day_and_matches_count(day, days, uf):
    result = add_business_days(day, days, uf=uf, optional_days=True)
    assert is_business_day(result, uf=uf, optional_days=True)
    # Contar de depois da partida até o dia de chegada, incluído, dá `days`.
    counted = count_business_days(
        day + timedelta(days=1),
        result + timedelta(days=1),
        uf=uf,
        optional_days=True,
    )
    assert counted == days


def test_optional_days_must_be_bool():
    day = date(2026, 4, 2)
    for bad in (1, 0, "sim", None):
        with pytest.raises(TypeError, match="optional_days"):
            is_business_day(day, optional_days=bad)  # type: ignore[arg-type]
        with pytest.raises(TypeError, match="optional_days"):
            next_business_day(day, optional_days=bad)  # type: ignore[arg-type]
        with pytest.raises(TypeError, match="optional_days"):
            add_business_days(day, 1, optional_days=bad)  # type: ignore[arg-type]
        with pytest.raises(TypeError, match="optional_days"):
            count_business_days(day, day, optional_days=bad)  # type: ignore[arg-type]


def test_optional_days_is_keyword_only():
    with pytest.raises(TypeError):
        is_business_day(date(2026, 4, 2), None, True)  # type: ignore[misc]


def test_optional_days_keep_range_and_uf_errors():
    with pytest.raises(ValueError, match="2003"):
        is_business_day(date(2002, 3, 4), optional_days=True)
    with pytest.raises(ValueError, match="UF"):
        is_business_day(date(2026, 2, 16), uf="PR", optional_days=True)
    with pytest.raises(ValueError):
        count_business_days(date(2002, 12, 1), date(2003, 2, 1), optional_days=True)


def test_pernambuco_data_magna_is_not_a_business_day():
    # 6/3/2026 é sexta-feira e feriado estadual de PE (Lei 16.241/2017, art. 49).
    assert is_business_day(date(2026, 3, 6)) is True
    assert is_business_day(date(2026, 3, 6), uf="PE") is False
    assert next_business_day(date(2026, 3, 5), uf="PE") == date(2026, 3, 9)
