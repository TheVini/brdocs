"""Testes do módulo de feriados nacionais (ADR 0020).

A conferência com bibliotecas de terceiros fica em test_feriados_reference.py.
"""

from datetime import date, datetime, timedelta

import pytest
from hypothesis import given
from hypothesis import strategies as st

from pybrdocs import feriados
from pybrdocs.feriados import (
    FIRST_YEAR,
    LAST_YEAR,
    Holiday,
    easter,
    holidays,
    is_holiday,
)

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


# --- Feriados estaduais -------------------------------------------------------


@pytest.mark.parametrize(
    ("uf", "day", "name"),
    [
        ("AM", date(2026, 9, 5), "Elevação do Amazonas à categoria de Província"),
        ("BA", date(2026, 7, 2), "Independência da Bahia"),
        ("CE", date(2026, 3, 25), "Data Magna do Ceará"),
        ("ES", date(2026, 4, 13), "Nossa Senhora da Penha"),
        ("RJ", date(2026, 4, 23), "Dia de São Jorge"),
        ("RJ", date(2026, 11, 20), "Dia Nacional da Consciência Negra"),
        ("RN", date(2026, 10, 3), "Mártires de Cunhaú e Uruaçu"),
        ("RO", date(2026, 1, 4), "Instalação do Estado de Rondônia"),
        ("AC", date(2026, 3, 8), "Dia Internacional da Mulher"),
        ("AC", date(2026, 6, 15), "Aniversário do Acre"),
        ("AC", date(2026, 9, 5), "Dia da Amazônia"),
        ("AC", date(2026, 11, 17), "Tratado de Petrópolis"),
        ("AC", date(2026, 1, 23), "Dia do Evangélico"),
        ("AC", date(2026, 1, 20), "Dia do Católico"),
        ("DF", date(2026, 11, 30), "Dia do Evangélico"),
        ("MS", date(2026, 10, 11), "Criação do Estado de Mato Grosso do Sul"),
        ("MA", date(2026, 7, 28), "Adesão do Maranhão à Independência do Brasil"),
        ("MG", date(2026, 4, 21), "Data Magna de Minas Gerais"),
        ("GO", date(2026, 7, 26), "Fundação da Cidade de Goiás"),
        ("GO", date(2026, 10, 28), "Dia do Servidor Público"),
        ("SC", date(2026, 8, 16), "Data Magna de Santa Catarina"),
        ("PA", date(2026, 8, 15), "Adesão do Grão-Pará à Independência do Brasil"),
        ("PB", date(2026, 8, 5), "Data Magna da Paraíba"),
        ("PE", date(2026, 3, 6), "Data Magna de Pernambuco"),
        ("PI", date(2026, 10, 19), "Dia do Piauí"),
        ("RS", date(2026, 9, 20), "Revolução Farroupilha"),
        ("SE", date(2026, 7, 8), "Independência de Sergipe"),
        ("SP", date(2026, 7, 9), "Revolução Constitucionalista de 1932"),
    ],
)
def test_state_holiday(uf, day, name):
    assert Holiday(day, name) in holidays(2026, uf=uf)
    assert is_holiday(day, uf=uf)
    # AM tem dois feriados estaduais por ano (o 20/11 também) e o AC, seis; os
    # outros, um.
    extra = {"AM": 2, "AC": 6, "RJ": 3, "GO": 2}.get(uf, 1)
    assert len(holidays(2026, uf=uf)) == 10 + extra
    other = "SP" if uf != "SP" else "BA"
    if (uf, day) not in {("MG", date(2026, 4, 21)), ("RJ", date(2026, 11, 20))}:
        # o 21/4 de MG e o 20/11 do RJ também são nacionais
        assert not is_holiday(day)
        assert not is_holiday(day, uf=other)


def test_pernambuco_starts_in_2018():
    # Lei 16.241/2017, art. 49 (e a Lei 16.059, de 8/6/2017): o 6/3 de 2017 já
    # tinha passado, então o primeiro feriado é o de 2018. O 1º domingo de março
    # da Lei 13.386/2007 nunca foi feriado civil.
    assert not is_holiday(date(2017, 3, 6), uf="PE")
    assert not is_holiday(date(2017, 3, 5), uf="PE")
    assert not is_holiday(date(2010, 3, 7), uf="PE")
    assert is_holiday(date(2018, 3, 6), uf="PE")


def test_goias_dates_are_the_statute_dates_since_2020():
    # Lei 20.756/2020, art. 269, II, "a" e "c". O módulo não modela a
    # transferência por decreto (ex.: 26/7 para 20/7 em 2026): confira o decreto.
    assert not is_holiday(date(2019, 7, 26), uf="GO")
    assert not is_holiday(date(2019, 10, 28), uf="GO")
    assert is_holiday(date(2020, 7, 26), uf="GO")
    assert is_holiday(date(2020, 10, 28), uf="GO")
    # A alínea de 24/10 (Goiânia) não entra: texto vigente não conferido.
    assert not is_holiday(date(2026, 10, 24), uf="GO")
    assert not is_holiday(date(2026, 7, 20), uf="GO")


def test_santa_catarina_data_magna_moves_to_the_following_sunday():
    # Lei 17.335/2017, citada pelo calendário anual do governo: 11/8 vai para o
    # domingo subsequente; se já for domingo, fica. Vale desde 2018.
    assert not is_holiday(date(2017, 8, 13), uf="SC")
    for year in range(2018, 2100):
        origin = date(year, 8, 11)
        expected = origin + timedelta(days=(6 - origin.weekday()) % 7)
        assert expected.weekday() == 6
        assert Holiday(expected, "Data Magna de Santa Catarina") in holidays(
            year, uf="SC"
        )
        if origin != expected:
            assert not is_holiday(origin, uf="SC")
    assert is_holiday(date(2019, 8, 11), uf="SC")  # 11/8/2019 foi domingo
    assert is_holiday(date(2020, 8, 16), uf="SC")
    # O 25/11 não entra (sem lei achada).
    assert not is_holiday(date(2026, 11, 29), uf="SC")


def test_paraiba_starts_in_2016():
    # Lei 10.601/2015, publicada em 17/12/2015: o primeiro 5 de agosto é o de 2016.
    assert not is_holiday(date(2015, 8, 5), uf="PB")
    assert is_holiday(date(2016, 8, 5), uf="PB")


def test_amazonas_november_20_is_state_before_2024_and_both_after():
    # Lei 84/2010 (estadual); a Lei 14.759/2023 torna nacional a partir de 2024.
    assert not is_holiday(date(2009, 11, 20), uf="AM")
    assert is_holiday(date(2010, 11, 20), uf="AM")
    assert not is_holiday(date(2023, 11, 20))
    assert is_holiday(date(2023, 11, 20), uf="AM")
    names = [h.name for h in holidays(2026, uf="AM") if h.date == date(2026, 11, 20)]
    assert names == [
        "Dia Nacional da Consciência Negra",
        "Dia Nacional de Zumbi e da Consciência Negra",
    ]


def test_ceara_starts_in_2012():
    # Emenda Constitucional 73, de 1º/12/2011 (DOE de 6/12/2011).
    assert not is_holiday(date(2011, 3, 25), uf="CE")
    assert is_holiday(date(2012, 3, 25), uf="CE")
    # O 19/3 (São José) é ponto facultativo (Decreto 31.168/2013): não entra.
    assert not is_holiday(date(2026, 3, 19), uf="CE")


def test_espirito_santo_penha_is_the_monday_eight_days_after_easter():
    # Lei 11.010, de 3/7/2019: "segunda-feira, oitavo dia posterior ao
    # domingo de Páscoa". A lei saiu depois da Páscoa de 2019.
    assert not is_holiday(date(2019, 4, 29), uf="ES")
    for year in range(2020, 2100):
        day = easter(year) + timedelta(days=8)
        assert day.weekday() == 0
        penha = Holiday(day, "Nossa Senhora da Penha")
        assert penha in holidays(year, uf="ES")
        assert penha not in holidays(year)
    assert is_holiday(date(2026, 4, 13), uf="ES")


def test_minas_gerais_lists_both_names_on_april_21():
    names = [h.name for h in holidays(2026, uf="MG") if h.date == date(2026, 4, 21)]
    assert names == ["Data Magna de Minas Gerais", "Tiradentes"]


# Antecipações de 2020: Decreto 19.723/2020 (BA) e Lei 17.264/2020 (SP).
MOVED_2020 = {
    "BA": (date(2020, 7, 2), date(2020, 5, 25)),
    "SP": (date(2020, 7, 9), date(2020, 5, 25)),
    "SE": (date(2020, 7, 8), date(2020, 5, 22)),
    "PI": (date(2020, 10, 19), date(2020, 5, 15)),
}


@pytest.mark.parametrize("uf", sorted(MOVED_2020))
def test_2020_moves(uf):
    usual, moved = MOVED_2020[uf]
    assert is_holiday(moved, uf=uf)
    assert not is_holiday(usual, uf=uf)
    assert is_holiday(usual.replace(year=2021), uf=uf)
    assert not is_holiday(moved.replace(year=2021), uf=uf)


def test_2020_moves_ma():
    # Lei 11.262/2020 (MA): 28/7 antecipado para 15/5 só em 2020.
    assert is_holiday(date(2020, 5, 15), uf="MA")
    assert not is_holiday(date(2020, 7, 28), uf="MA")


def test_2021_moves_ma():
    # Lei 11.431/2021 (MA): 28/7 antecipado para 26/3 só em 2021.
    assert is_holiday(date(2021, 3, 26), uf="MA")
    assert not is_holiday(date(2021, 7, 28), uf="MA")
    assert is_holiday(date(2022, 7, 28), uf="MA")


@pytest.mark.parametrize("uf", ["sp", " Sp ", "SP"])
def test_uf_is_normalized(uf):
    assert is_holiday(date(2026, 7, 9), uf=uf)


@pytest.mark.parametrize("uf", ["XX", "", "São Paulo", "PR"])
def test_unsupported_uf_raises(uf):
    with pytest.raises(
        ValueError,
        match=(
            "UFs suportadas são AC, AM, BA, CE, DF, ES, GO, MA, MG, MS, PA, PB, "
            "PE, PI, RJ, RN, RO, RS, SC, SE, SP"
        ),
    ):
        holidays(2026, uf=uf)
    with pytest.raises(ValueError, match="UF sem feriados"):
        is_holiday(date(2026, 1, 1), uf=uf)


@pytest.mark.parametrize("uf", [35, b"SP", ["SP"]])
def test_uf_must_be_str(uf):
    with pytest.raises(
        TypeError, match=r"^uf deve ser str ou None, não (int|bytes|list)\.$"
    ):
        holidays(2026, uf=uf)


def test_uf_is_keyword_only():
    with pytest.raises(TypeError):
        holidays(2026, "SP")  # type: ignore[misc]


def test_acre_first_years():
    # Datas fixas por lei; o adiamento da Lei 2.126/2009 não é modelado.
    assert not is_holiday(date(2016, 1, 20), uf="AC")
    assert is_holiday(date(2017, 1, 20), uf="AC")
    assert not is_holiday(date(2004, 1, 23), uf="AC")
    assert is_holiday(date(2005, 1, 23), uf="AC")
    assert not is_holiday(date(2003, 9, 5), uf="AC")
    assert is_holiday(date(2004, 9, 5), uf="AC")


def test_rio_carnival_is_tuesday_before_lent():
    # Lei 5.243/2008 (RJ): terça de Carnaval, 47 dias antes da Páscoa.
    assert Holiday(date(2026, 2, 17), "Carnaval") in holidays(2026, uf="RJ")
    assert Holiday(date(2009, 2, 24), "Carnaval") in holidays(2009, uf="RJ")
    assert all(h.name != "Carnaval" for h in holidays(2008, uf="RJ"))
    assert all(h.name != "Carnaval" for h in holidays(2026, uf="SP"))


def test_supported_ufs_is_sorted_tuple():
    assert feriados.SUPPORTED_UFS == (
        "AC",
        "AM",
        "BA",
        "CE",
        "DF",
        "ES",
        "GO",
        "MA",
        "MG",
        "MS",
        "PA",
        "PB",
        "PE",
        "PI",
        "RJ",
        "RN",
        "RO",
        "RS",
        "SC",
        "SE",
        "SP",
    )
