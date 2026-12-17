"""Testes do módulo de meses (de/para português e inglês, abreviações)."""

import pytest
from hypothesis import given
from hypothesis import strategies as st

from pybrdocs import meses
from pybrdocs._utils import MAX_INPUT_LENGTH
from pybrdocs.exceptions import InvalidFormat, InvalidLength

# Tabela completa, mês a mês: número, nome pt, nome en, 3 letras pt e en,
# ABNT pt e en (NBR 6023:2025, Anexo A; parte do inglês de memória).
TABLE = [
    (1, "janeiro", "January", "jan", "Jan", "jan.", "Jan."),
    (2, "fevereiro", "February", "fev", "Feb", "fev.", "Feb."),
    (3, "março", "March", "mar", "Mar", "mar.", "Mar."),
    (4, "abril", "April", "abr", "Apr", "abr.", "Apr."),
    (5, "maio", "May", "mai", "May", "maio", "May"),
    (6, "junho", "June", "jun", "Jun", "jun.", "June"),
    (7, "julho", "July", "jul", "Jul", "jul.", "July"),
    (8, "agosto", "August", "ago", "Aug", "ago.", "Aug."),
    (9, "setembro", "September", "set", "Sep", "set.", "Sept."),
    (10, "outubro", "October", "out", "Oct", "out.", "Oct."),
    (11, "novembro", "November", "nov", "Nov", "nov.", "Nov."),
    (12, "dezembro", "December", "dez", "Dec", "dez.", "Dec."),
]
MONTHS = st.integers(min_value=1, max_value=12)


@pytest.mark.parametrize("row", TABLE, ids=lambda r: r[1])
def test_full_table(row):
    num, pt, en, short_pt, short_en, abnt_pt, abnt_en = row
    for given_value in row:  # toda forma da linha leva ao mesmo mês
        assert meses.number(given_value) == num
        assert meses.name(given_value) == pt
        assert meses.name(given_value, lang="en") == en
        assert meses.abbreviation(given_value) == short_pt
        assert meses.abbreviation(given_value, lang="en") == short_en
        assert meses.abbreviation(given_value, abnt=True) == abnt_pt
        assert meses.abbreviation(given_value, lang="en", abnt=True) == abnt_en
        assert meses.is_valid(given_value) is True


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("MARÇO", 3),
        ("marco", 3),  # sem cedilha
        ("Marco", 3),
        (" Sept. ", 9),
        ("sept", 9),
        ("\tago\u00a0", 8),
        ("01", 1),
        ("1", 1),
        (" 12 ", 12),
        ("DEC", 12),
        ("Fev.", 2),
    ],
)
def test_lenient_forms(value, expected):
    assert meses.number(value) == expected


@pytest.mark.parametrize(
    "value",
    [
        "",
        " ",
        "0",
        "00",
        "13",
        "001",
        "mar..",
        ".mar",
        "m",
        "marc",
        "janeiro de 2026",
        "jan/2026",
        "1.5",
        "-1",
        "+1",
        "\u0661",  # dígito árabe
        "\uff11",  # dígito de largura total
        "\u017fet",  # o "s longo" vira "s" com casefold, mas não com lower
        "jan\n",
        "\njan",
        "<b>jan</b>",
        "j​an",  # espaço de largura zero
        "janvier",  # francês: só pt e en
    ],
)
def test_invalid_strings(value):
    assert meses.is_valid(value) is False
    with pytest.raises(InvalidFormat):
        meses.number(value)
    with pytest.raises(ValueError):
        meses.name(value)
    with pytest.raises(ValueError):
        meses.abbreviation(value)


@pytest.mark.parametrize("value", [0, 13, -1, 100])
def test_int_out_of_range(value):
    assert meses.is_valid(value) is False
    with pytest.raises(InvalidFormat, match="entre 1 e 12"):
        meses.number(value)


@pytest.mark.parametrize("value", [None, True, False, 3.0, b"mar", [], object()])
def test_other_types(value):
    assert meses.is_valid(value) is False
    with pytest.raises(TypeError, match="str ou int"):
        meses.number(value)
    with pytest.raises(TypeError):
        meses.name(value)


def test_too_long_is_rejected_before_normalizing():
    value = "a" * (MAX_INPUT_LENGTH + 1)
    assert meses.is_valid(value) is False
    with pytest.raises(InvalidLength, match="longo demais"):
        meses.number(value)
    # No limite exato ainda é processado (e recusado por não ser um mês).
    padded = "jan".center(MAX_INPUT_LENGTH)
    assert meses.number(padded) == 1


@pytest.mark.parametrize("lang", ["PT", "pt-BR", "es", "", None])
def test_invalid_language(lang):
    with pytest.raises(ValueError, match="lang deve ser"):
        meses.name(1, lang=lang)
    with pytest.raises(ValueError, match="lang deve ser"):
        meses.abbreviation(1, lang=lang)


def test_language_is_checked_even_for_valid_month():
    # O erro de lang vem antes do mês: assim o erro de configuração aparece
    # sempre, e não só quando o mês é válido.
    with pytest.raises(ValueError, match="lang deve ser"):
        meses.name("xyz", lang="fr")  # type: ignore[arg-type]


def test_error_messages_never_echo_input():
    typed = "Fulano123"
    with pytest.raises(ValueError) as info:
        meses.number(typed)
    assert typed not in str(info.value)


@given(MONTHS)
def test_round_trip_between_languages(month):
    pt = meses.name(month)
    en = meses.name(month, lang="en")
    assert meses.name(en) == pt
    assert meses.name(pt, lang="en") == en
    assert meses.number(meses.abbreviation(month)) == month
    assert meses.number(meses.abbreviation(month, lang="en", abnt=True)) == month


@given(MONTHS)
def test_case_does_not_matter(month):
    for text in (meses.name(month), meses.name(month, lang="en")):
        assert meses.number(text.upper()) == month
        assert meses.number(text.lower()) == month
        assert meses.number(text.title()) == month


@given(st.text(max_size=MAX_INPUT_LENGTH + 5))
def test_is_valid_never_raises(text):
    assert meses.is_valid(text) in (True, False)


def test_every_public_function_has_docstring_with_example():
    for name in meses.__all__:
        if name == "Language":
            continue
        docstring = getattr(meses, name).__doc__ or ""
        assert "Examples:" in docstring, name
        assert ">>>" in docstring, name
