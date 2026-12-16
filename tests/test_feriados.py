"""Testes do módulo de feriados nacionais (ADR 0020).

A conferência com a biblioteca ``holidays`` (e com ``dateutil.easter``, que
vem com ela) é só de teste: o pacote continua sem dependências (ADR 0002).
"""

from datetime import date, datetime, timedelta

import holidays as reference
import pytest
from dateutil.easter import easter as dateutil_easter
from hypothesis import given
from hypothesis import strategies as st

from brdocs import feriados
from brdocs.feriados import FIRST_YEAR, LAST_YEAR, Holiday, easter, holidays, is_holiday

years = st.integers(min_value=FIRST_YEAR, max_value=LAST_YEAR)

# Páscoas conhecidas, inclusive a mais cedo (22/3) e a mais tarde (25/4)
# possíveis no intervalo.
KNOWN_EASTERS = [
    date(2003, 4, 20),
    date(2024, 3, 31),
    date(2025, 4, 20),
    date(2026, 4, 5),
    date(2027, 3, 28),
    date(2038, 4, 25),
    date(2285, 3, 22),
    date(9999, 3, 28),
]


@pytest.mark.parametrize("expected", KNOWN_EASTERS, ids=str)
def test_known_easter_dates(expected):
    assert easter(expected.year) == expected


def test_easter_matches_dateutil_for_every_supported_year():
    # Laço de 7.000 anos, O(1) cada: menos de 0,1 s.
    for year in range(FIRST_YEAR, LAST_YEAR + 1):
        assert easter(year) == dateutil_easter(year), year


def test_matches_holidays_library():
    # A biblioteca holidays só vai até 2100.
    for year in range(FIRST_YEAR, 2101):
        ours = {h.date for h in holidays(year)}
        theirs = set(reference.Brazil(years=year, categories=("public",)))
        assert ours == theirs, year


def test_2026_has_ten_holidays_with_official_names():
    assert [(h.date.isoformat(), h.name) for h in holidays(2026)] == [
        ("2026-01-01", "Confraternização Universal"),
        ("2026-04-03", "Paixão de Cristo"),
        ("2026-04-21", "Tiradentes"),
        ("2026-05-01", "Dia Mundial do Trabalho"),
        ("2026-09-07", "Independência do Brasil"),
        ("2026-10-12", "Nossa Senhora Aparecida"),
        ("2026-11-02", "Finados"),
        ("2026-11-15", "Proclamação da República"),
        ("2026-11-20", "Dia Nacional de Zumbi e da Consciência Negra"),
        ("2026-12-25", "Natal"),
    ]


def test_consciencia_negra_starts_in_2024():
    assert not is_holiday(date(2023, 11, 20))
    assert is_holiday(date(2024, 11, 20))


def test_good_friday_on_tiradentes_keeps_both():
    # Páscoa em 23/4/2079: a Sexta-feira Santa cai em 21/4.
    same_day = [h for h in holidays(2079) if h.date == date(2079, 4, 21)]
    assert [h.name for h in same_day] == ["Paixão de Cristo", "Tiradentes"]
    assert is_holiday(date(2079, 4, 21))


def test_optional_days_are_not_holidays():
    # Carnaval e Corpus Christi são ponto facultativo, não feriado federal.
    carnival = easter(2026) - timedelta(days=47)
    corpus_christi = easter(2026) + timedelta(days=60)
    assert carnival == date(2026, 2, 17)
    assert corpus_christi == date(2026, 6, 4)
    assert not is_holiday(carnival)
    assert not is_holiday(corpus_christi)


def test_ordinary_day_and_weekend_are_not_holidays():
    assert not is_holiday(date(2026, 12, 16))
    assert not is_holiday(date(2026, 12, 19))  # sábado


def test_is_holiday_accepts_datetime():
    assert is_holiday(datetime(2026, 12, 25, 23, 59))
    assert not is_holiday(datetime(2026, 12, 24, 23, 59))


def test_holiday_is_a_named_tuple():
    holiday = holidays(2026)[0]
    assert holiday == Holiday(date(2026, 1, 1), "Confraternização Universal")
    day, name = holiday
    assert (day, name) == (holiday.date, holiday.name)


@pytest.mark.parametrize(("year", "count"), [(FIRST_YEAR, 9), (LAST_YEAR, 10)])
def test_limits_are_supported(year, count):
    assert len(holidays(year)) == count
    assert is_holiday(date(year, 12, 25))


@pytest.mark.parametrize("year", [FIRST_YEAR - 1, LAST_YEAR + 1, 0, -1])
def test_years_out_of_range_raise(year):
    with pytest.raises(ValueError, match="intervalo suportado"):
        holidays(year)
    with pytest.raises(ValueError, match="intervalo suportado"):
        easter(year)


def test_is_holiday_out_of_range_raises():
    with pytest.raises(ValueError, match="intervalo suportado"):
        is_holiday(date(2002, 1, 1))


@pytest.mark.parametrize("year", ["2026", 2026.0, None, True])
def test_year_must_be_int(year):
    with pytest.raises(TypeError, match=r"^O ano deve ser int\.$"):
        holidays(year)
    with pytest.raises(TypeError, match=r"^O ano deve ser int\.$"):
        easter(year)


@pytest.mark.parametrize("day", ["2026-12-25", 20261225, None])
def test_is_holiday_needs_a_date(day):
    with pytest.raises(TypeError, match=r"^O dia deve ser datetime\.date ou"):
        is_holiday(day)


@given(years)
def test_properties(year):
    days = holidays(year)
    assert days == sorted(days)
    assert all(h.date.year == year for h in days)
    assert len(days) == (9 if year < 2024 else 10)
    sunday = easter(year)
    assert sunday.weekday() == 6
    assert date(year, 3, 22) <= sunday <= date(year, 4, 25)
    good_friday = [h.date for h in days if h.name == "Paixão de Cristo"]
    assert good_friday == [sunday - timedelta(days=2)]
    assert all(is_holiday(h.date) for h in days)


def test_module_docstring_mentions_future_years():
    assert "Anos futuros assumem a legislação de hoje" in (feriados.__doc__ or "")
