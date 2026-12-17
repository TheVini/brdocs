"""Testes do módulo de dados de referência ``pybrdocs.uf`` (ADR 0017).

Os valores esperados vêm do IBGE (API de localidades e malha territorial,
conferidas em 2026-12-16); ver o docstring de ``pybrdocs.uf``.
"""

import pytest
from hypothesis import given
from hypothesis import strategies as st

from pybrdocs import uf

# Laços sobre 27 UFs: custo desprezível.


def test_there_are_27_ufs_sorted():
    assert len(uf.ABBREVIATIONS) == 27
    assert list(uf.ABBREVIATIONS) == sorted(uf.ABBREVIATIONS)


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("SP", uf.UF("SP", "São Paulo", 35, "Sudeste")),
        ("df", uf.UF("DF", "Distrito Federal", 53, "Centro-Oeste")),
        (" am ", uf.UF("AM", "Amazonas", 13, "Norte")),
        ("Paraíba", uf.UF("PB", "Paraíba", 25, "Nordeste")),
        ("PARAIBA", uf.UF("PB", "Paraíba", 25, "Nordeste")),
        ("rio  grande   do sul", uf.UF("RS", "Rio Grande do Sul", 43, "Sul")),
        (11, uf.UF("RO", "Rondônia", 11, "Norte")),
        ("17", uf.UF("TO", "Tocantins", 17, "Norte")),
    ],
)
def test_get(value, expected):
    assert uf.get(value) == expected


def test_lookup_keys_do_not_collide():
    # Sigla, nome e código de cada UF: 27 * 3 chaves distintas.
    assert len(uf._INDEX) == 81


@pytest.mark.parametrize("abbreviation", uf.ABBREVIATIONS)
def test_get_by_name_and_code_agree(abbreviation):
    item = uf.get(abbreviation)
    assert uf.get(item.name) == item
    assert uf.get(item.ibge_code) == item
    assert uf.get(str(item.ibge_code)) == item


@pytest.mark.parametrize(
    "value",
    [
        "",
        "XX",
        "São",
        "Mato",
        "00",
        "99",
        "035",
        "S P",
        "SP\n",
        "São\nPaulo",
        "SP\x00",
        "<b>SP</b>",
        0,
        99,
        -35,
    ],
)
def test_get_unknown_raises_value_error(value):
    # A mensagem é fixa: não repete o valor recebido (ADR 0006).
    with pytest.raises(ValueError, match=r"^UF não encontrada; use a sigla"):
        uf.get(value)


def test_get_huge_int_is_not_converted_to_text():
    # str() de um int com mais de 4300 dígitos lança ValueError no Python 3.11+
    # e custa caro; a busca por código é direta no dicionário.
    with pytest.raises(ValueError, match=r"^UF não encontrada"):
        uf.get(10**5000)


@pytest.mark.parametrize("value", [None, 3.5, b"SP", ["SP"], True, False])
def test_get_wrong_type_raises_type_error(value):
    with pytest.raises(TypeError):
        uf.get(value)
    with pytest.raises(TypeError):
        uf.neighbors(value)


def test_get_refuses_huge_input_without_normalizing(monkeypatch):
    def boom(_text: str) -> str:
        raise AssertionError("a entrada grande foi normalizada")

    monkeypatch.setattr(uf, "_normalize", boom)
    with pytest.raises(ValueError):
        uf.get("S" * 65)


@pytest.mark.parametrize("value", ["SP", "sp", " Rj ", "to"])
def test_is_valid_accepts_abbreviations(value):
    assert uf.is_valid(value) is True


@pytest.mark.parametrize(
    "value",
    [
        "São Paulo",
        "35",
        35,
        "XX",
        "",
        "S",
        "SPP",
        None,
        b"SP",
        "SP" + " " * 63,
        "SP\n",
        "\tSP",
        "<b>SP</b>",
    ],
)
def test_is_valid_refuses_the_rest(value):
    assert uf.is_valid(value) is False


# Sem st.from_type(object): ele sorteia fusos horários, que exigem o pacote
# tzdata no Windows, e objetos como os.environ, que poluem o log do CI.
@given(
    st.one_of(
        st.none(),
        st.booleans(),
        st.integers(),
        st.floats(),
        st.binary(max_size=8),
        st.text(max_size=80),
        st.lists(st.text(max_size=4), max_size=3),
    )
)
def test_is_valid_never_raises(value):
    assert isinstance(uf.is_valid(value), bool)


@given(st.text(max_size=80))
def test_get_raises_only_value_error_for_text(value):
    try:
        found = uf.get(value)
    except ValueError:
        return
    assert found in [uf.get(a) for a in uf.ABBREVIATIONS]


# Vizinhos conferidos na malha do IBGE: casos que o pedido destacou.
@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("DF", ("GO", "MG")),
        ("AP", ("PA",)),
        ("RS", ("SC",)),
        ("RR", ("AM", "PA")),
        ("AC", ("AM", "RO")),
        ("AM", ("AC", "MT", "PA", "RO", "RR")),
        ("SP", ("MG", "MS", "PR", "RJ")),
        ("BA", ("AL", "ES", "GO", "MG", "PE", "PI", "SE", "TO")),
        ("Goiás", ("BA", "DF", "MG", "MS", "MT", "TO")),
    ],
)
def test_neighbors(value, expected):
    assert uf.neighbors(value) == expected


def test_neighbors_table_covers_every_uf():
    assert sorted(uf._NEIGHBORS) == list(uf.ABBREVIATIONS)


@pytest.mark.parametrize("abbreviation", uf.ABBREVIATIONS)
def test_neighbors_are_symmetric_sorted_and_not_self(abbreviation):
    found = uf.neighbors(abbreviation)
    assert found, "toda UF tem pelo menos um vizinho"
    assert list(found) == sorted(set(found))
    assert abbreviation not in found
    for other in found:
        assert abbreviation in uf.neighbors(other)


def test_neighbors_unknown_raises():
    with pytest.raises(ValueError):
        uf.neighbors("XX")


def test_region_names_are_the_five_ibge_regions():
    regions = {uf.get(a).region for a in uf.ABBREVIATIONS}
    assert regions == {"Norte", "Nordeste", "Centro-Oeste", "Sudeste", "Sul"}


def test_uf_is_immutable_and_unpackable():
    abbreviation, name, code, region = uf.get("MG")
    assert (abbreviation, name, code, region) == ("MG", "Minas Gerais", 31, "Sudeste")
    with pytest.raises(AttributeError):
        uf.get("MG").name = "x"  # type: ignore[misc]


def test_input_limit_is_inclusive():
    # 64 caracteres ainda são aceitos (ADR 0008); 65 não.
    assert uf.is_valid("SP" + " " * 62) is True
    assert uf.get("SP" + " " * 62).abbreviation == "SP"
    assert uf.is_valid("SP" + " " * 63) is False


@pytest.mark.parametrize("value", ["XSP", "SPX", "xsp"])
def test_is_valid_strips_only_spaces(value):
    assert uf.is_valid(value) is False


def test_type_error_names_the_received_type():
    with pytest.raises(TypeError, match="não float"):
        uf.get(3.5)  # type: ignore[arg-type]
