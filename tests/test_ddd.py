"""Testes do DDD (Código Nacional): tabela de consulta, não documento.

O módulo não cumpre o protocolo ``Document`` (não tem ``format``), então não
entra nas listas genéricas de ``test_documents.py``. Ver ADR 0017.
"""

import pytest
from hypothesis import given
from hypothesis import strategies as st

from pybrdocs import ddd, uf
from pybrdocs._utils import MAX_INPUT_LENGTH
from pybrdocs.exceptions import InvalidFormat, InvalidLength

# Os 67 DDDs do plano da Anatel (ver docstring de pybrdocs.ddd).
ALL_CODES = [
    *(str(n) for n in range(11, 20)),  # SP
    "21", "22", "24", "27", "28",
    "31", "32", "33", "34", "35", "37", "38",
    "41", "42", "43", "44", "45", "46", "47", "48", "49",
    "51", "53", "54", "55",
    "61", "62", "63", "64", "65", "66", "67", "68", "69",
    "71", "73", "74", "75", "77", "79",
    "81", "82", "83", "84", "85", "86", "87", "88", "89",
    "91", "92", "93", "94", "95", "96", "97", "98", "99",
]  # fmt: skip
UNUSED = [f"{n:02d}" for n in range(100) if f"{n:02d}" not in ALL_CODES]
UFS = set(uf.ABBREVIATIONS)  # fonte única das siglas (ADR 0017)
NOT_STRINGS = [None, 11, 1.5, b"11", ["11"]]


def test_there_are_67_codes():
    assert len(ALL_CODES) == 67
    assert all(ddd.is_valid(code) for code in ALL_CODES)


@pytest.mark.parametrize("code", UNUSED)
def test_unused_codes_are_invalid(code):
    assert not ddd.is_valid(code)
    with pytest.raises(InvalidFormat, match="não é usado"):
        ddd.validate(code)
    with pytest.raises(ValueError):
        ddd.ufs(code)


@pytest.mark.parametrize(
    ("code", "expected"),
    [
        ("11", ("SP",)),
        ("19", ("SP",)),
        ("21", ("RJ",)),
        ("27", ("ES",)),
        ("31", ("MG",)),
        ("41", ("PR",)),
        ("48", ("SC",)),
        ("51", ("RS",)),
        ("61", ("DF", "GO")),
        ("62", ("GO",)),
        ("63", ("TO",)),
        # Municípios de fronteira que usam o DDD da UF vizinha (PGCN, Res. 749).
        ("42", ("PR", "SC")),
        ("47", ("PR", "SC")),
        ("49", ("PR", "SC")),
        ("65", ("MT",)),
        ("67", ("MS",)),
        ("68", ("AC",)),
        ("69", ("RO",)),
        ("71", ("BA",)),
        ("79", ("SE",)),
        ("81", ("PE",)),
        ("82", ("AL",)),
        ("83", ("PB",)),
        ("84", ("RN",)),
        ("85", ("CE",)),
        ("86", ("PI",)),
        ("91", ("PA",)),
        ("92", ("AM",)),
        ("95", ("RR",)),
        ("96", ("AP",)),
        ("98", ("MA",)),
    ],
)
def test_ufs(code, expected):
    assert ddd.ufs(code) == expected


def test_every_uf_has_a_code_and_tuples_are_sorted():
    # Laço sobre os 67 códigos: custo desprezível.
    seen = set()
    for code in ALL_CODES:
        result = ddd.ufs(code)
        assert list(result) == sorted(set(result))
        seen.update(result)
    # Toda sigla devolvida existe em pybrdocs.uf, e toda UF tem ao menos um DDD.
    assert seen == UFS


@pytest.mark.parametrize("value", [" 11 ", "11 ", "\t11", "1 1", "1-1", "1.1"])
def test_mask_characters_are_accepted(value):
    assert ddd.is_valid(value)
    assert ddd.validate(value) == "11"
    assert ddd.ufs(value) == ("SP",)


# "\u0661" é o dígito arábico-índico 1: \d casaria, [0-9] não.
OTHER = ["(11)", "+11", "011x", "DDD 11", "11\n", "\u0661\u0661"]


@pytest.mark.parametrize("value", OTHER)
def test_other_characters_are_rejected(value):
    assert not ddd.is_valid(value)
    with pytest.raises(InvalidFormat):
        ddd.validate(value)


@pytest.mark.parametrize("value", ["", "1", "011", "0011", "111"])
def test_wrong_length(value):
    assert not ddd.is_valid(value)
    with pytest.raises(InvalidLength, match="2 dígitos"):
        ddd.validate(value)


def test_huge_input_is_rejected():
    value = "1" * (MAX_INPUT_LENGTH + 1)
    assert not ddd.is_valid(value)
    with pytest.raises(InvalidLength):
        ddd.validate(value)


@pytest.mark.parametrize("value", NOT_STRINGS)
def test_non_strings(value):
    assert ddd.is_valid(value) is False
    with pytest.raises(TypeError):
        ddd.validate(value)
    with pytest.raises(TypeError):
        ddd.ufs(value)


def test_error_messages_do_not_repeat_the_input():
    # LGPD (ADR 0006): a mensagem nunca repete o valor recebido.
    for value in ["20", "123", "(11)"]:
        with pytest.raises(ValueError) as info:
            ddd.validate(value)
        assert value not in str(info.value)


@given(st.text(max_size=80))
def test_validate_raises_iff_is_valid_is_false(value):
    if ddd.is_valid(value):
        assert ddd.validate(value) in ALL_CODES
    else:
        with pytest.raises(ValueError):
            ddd.validate(value)


@pytest.mark.parametrize("size", [MAX_INPUT_LENGTH + 1, 10_000_000])
def test_oversized_input_is_rejected_without_scanning(size, monkeypatch):
    # Complexidade O(1) (ADR 0010): a entrada grande é recusada pelo tamanho,
    # antes de qualquer varredura linear.
    def boom(*_args: object) -> str:
        raise AssertionError("a entrada grande foi varrida antes de ser recusada")

    monkeypatch.setattr(ddd, "only_digits", boom)
    value = "1" * size
    assert ddd.is_valid(value) is False
    with pytest.raises(InvalidLength, match="longo demais"):
        ddd.validate(value)


def test_error_messages():
    with pytest.raises(InvalidFormat) as info:
        ddd.validate("20")
    assert str(info.value) == "DDD inválido: o código não é usado no Brasil."
    with pytest.raises(InvalidFormat) as info:
        ddd.validate("(11)")
    assert str(info.value).startswith("DDD contém caracteres não permitidos")
    with pytest.raises(TypeError, match=r"^DDD deve ser informado como str"):
        ddd.validate(11)  # type: ignore[arg-type]
