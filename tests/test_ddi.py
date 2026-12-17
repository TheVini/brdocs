"""Testes do DDI (código de país): tabela de consulta, não documento.

O módulo não cumpre o protocolo ``Document`` (não tem ``format``), então não
entra nas listas genéricas de ``test_documents.py``. Ver ADR 0017.
"""

import pytest
from hypothesis import given
from hypothesis import strategies as st

from pybrdocs import ddi
from pybrdocs._utils import MAX_INPUT_LENGTH
from pybrdocs.exceptions import InvalidFormat, InvalidLength

# Códigos de serviços globais da lista da UIT (sem país): recusados.
GLOBAL_SERVICES = ["800", "808", "870", "878", "881", "882", "883", "888", "979"]
# Reservados ou vagos na lista da UIT de 2016 (T-SP-E.164D).
SPARE = ["0", "28", "42", "210", "214", "259", "280", "384", "422", "969", "999"]
NOT_STRINGS = [None, 55, 1.5, b"55", ["55"]]


def test_table_size():
    assert len(ddi._COUNTRIES_BY_CODE) == 206


@pytest.mark.parametrize(
    ("code", "expected"),
    [
        ("55", ("Brasil",)),
        ("351", ("Portugal",)),
        ("54", ("Argentina",)),
        ("244", ("Angola",)),
        ("86", ("China",)),
        ("7", ("Rússia", "Cazaquistão")),
        ("39", ("Itália", "Cidade do Vaticano")),
        ("44", ("Reino Unido", "Guernsey", "Ilha de Man", "Jersey")),
        ("212", ("Marrocos", "Saara Ocidental")),
        ("290", ("Santa Helena", "Tristão da Cunha")),
        ("383", ("Kosovo",)),
    ],
)
def test_countries(code, expected):
    assert ddi.countries(code) == expected
    assert ddi.is_valid(code)
    assert ddi.validate(code) == code


def test_north_american_numbering_plan():
    result = ddi.countries("1")
    assert result[0] == "Estados Unidos"
    assert {"Canadá", "Bahamas", "Jamaica", "Porto Rico"} <= set(result)
    assert len(result) == 25


def test_entries_are_well_formed():
    # Laço sobre os 206 códigos: custo desprezível.
    for code, names in ddi._COUNTRIES_BY_CODE.items():
        assert code.isascii() and code.isdigit() and 1 <= len(code) <= 3
        assert not code.startswith("0")
        assert names and len(set(names)) == len(names)
        assert all(isinstance(name, str) and name for name in names)


@pytest.mark.parametrize("code", GLOBAL_SERVICES + SPARE)
def test_codes_without_country_are_invalid(code):
    assert not ddi.is_valid(code)
    with pytest.raises(InvalidFormat, match="não é código de um país"):
        ddi.validate(code)
    with pytest.raises(ValueError):
        ddi.countries(code)


@pytest.mark.parametrize("value", [" 55 ", "5 5", "5-5", "5.5", "\t351"])
def test_mask_characters_are_accepted(value):
    assert ddi.is_valid(value)


# "\u0665" é o dígito arábico-índico 5: \d casaria, [0-9] não.
OTHER = ["+55", "(55)", "DDI 55", "55\n", "\u0665\u0665"]


@pytest.mark.parametrize("value", OTHER)
def test_other_characters_are_rejected(value):
    assert not ddi.is_valid(value)
    with pytest.raises(InvalidFormat):
        ddi.validate(value)


@pytest.mark.parametrize("value", ["", " ", "0055", "1234"])
def test_wrong_length(value):
    assert not ddi.is_valid(value)
    with pytest.raises(InvalidLength, match="de 1 a 3 dígitos"):
        ddi.validate(value)


@pytest.mark.parametrize("value", NOT_STRINGS)
def test_non_strings(value):
    assert ddi.is_valid(value) is False
    with pytest.raises(TypeError):
        ddi.validate(value)
    with pytest.raises(TypeError):
        ddi.countries(value)


def test_error_messages():
    with pytest.raises(InvalidFormat) as info:
        ddi.validate("800")
    assert str(info.value) == "DDI inválido: não é código de um país."
    with pytest.raises(InvalidLength) as info:
        ddi.validate("1234")
    assert str(info.value) == "DDI deve ter de 1 a 3 dígitos, mas a entrada tem 4."
    with pytest.raises(InvalidFormat) as info:
        ddi.validate("+55")
    assert str(info.value).startswith("DDI contém caracteres não permitidos")
    with pytest.raises(TypeError, match=r"^DDI deve ser informado como str"):
        ddi.validate(55)  # type: ignore[arg-type]


def test_error_messages_do_not_repeat_the_input():
    # LGPD (ADR 0006): a mensagem nunca repete o valor recebido.
    for value in ["800", "9999", "+55"]:
        with pytest.raises(ValueError) as info:
            ddi.validate(value)
        assert value not in str(info.value)


@given(st.text(max_size=80))
def test_validate_raises_iff_is_valid_is_false(value):
    if ddi.is_valid(value):
        assert ddi.validate(value) in ddi._COUNTRIES_BY_CODE
    else:
        with pytest.raises(ValueError):
            ddi.validate(value)


@pytest.mark.parametrize("size", [MAX_INPUT_LENGTH + 1, 10_000_000])
def test_oversized_input_is_rejected_without_scanning(size, monkeypatch):
    # Complexidade O(1) (ADR 0010): a entrada grande é recusada pelo tamanho,
    # antes de qualquer varredura linear.
    def boom(*_args: object) -> str:
        raise AssertionError("a entrada grande foi varrida antes de ser recusada")

    monkeypatch.setattr(ddi, "only_digits", boom)
    value = "5" * size
    assert ddi.is_valid(value) is False
    with pytest.raises(InvalidLength, match="longo demais"):
        ddi.validate(value)


# Atribuídos pela UIT em 2016, mas que não são país com uso: Vaticano (+379,
# atendido pelo +39), grupo de países (+388) e teste (+991).
@pytest.mark.parametrize("code", ["379", "388", "991"])
def test_itu_assigned_codes_without_a_country_in_use_are_invalid(code):
    assert not ddi.is_valid(code)


def test_palestine_uses_970_reserved_by_the_itu():
    assert ddi.countries("970") == ("Territórios palestinos",)
