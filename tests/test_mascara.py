"""Testes de pybrdocs.mascara (ADR 0033). Só números gerados com semente fixa."""

import random

import pytest
from hypothesis import given
from hypothesis import strategies as st

from pybrdocs import cnpj, cpf, mascara
from pybrdocs._utils import MAX_INPUT_LENGTH
from pybrdocs.exceptions import InvalidFormat, InvalidLength

# Exemplo oficial da Receita (CNPJ alfanumérico) e CPF gerado com Random(2026).
CNPJ_ALNUM = "12.ABC.345/01DE-35"
CPF = "158.813.998-03"


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (CPF, "***.813.998-**"),
        ("15881399803", "***.813.998-**"),
        ("158 813 998 03", "***.813.998-**"),
        ("158.813.998-04", "***.813.998-**"),  # DV errado: mascara do mesmo jeito
        (CNPJ_ALNUM, "**.***.345/01DE-**"),
        ("12ABC34501DE35", "**.***.345/01DE-**"),
        ("12abc34501de35", "**.***.345/01DE-**"),
        ("88.447.294/0557-13", "**.***.294/0557-**"),
    ],
)
def test_mask_valid_inputs(value, expected):
    assert mascara.mask(value) == expected


def test_mask_hides_exactly_the_documented_positions():
    # CPF: 6 dígitos visíveis (posições 4 a 9); CNPJ: 7 caracteres (6 a 12).
    out = mascara.mask("12345678909")
    assert out == "***.456.789-**"
    assert out.count("*") == 5
    out = mascara.mask("12345678000195")
    assert out == "**.***.678/0001-**"
    assert out.count("*") == 7


def test_mask_never_shows_check_digits_or_the_first_digits():
    rng = random.Random(2026)
    for _ in range(50):
        number = cpf.generate(masked=True, rng=rng)
        masked = mascara.mask(number)
        assert masked[:3] == "***" and masked[-2:] == "**"
        assert masked[4:-3] == number[4:-3]


def test_mask_error_for_wrong_length_has_no_value():
    with pytest.raises(InvalidLength) as error:
        mascara.mask("123")
    assert str(error.value) == (
        "Para mascarar, a entrada deve ter 11 dígitos (CPF) ou 14 "
        "caracteres (CNPJ), mas tem 3."
    )


@pytest.mark.parametrize("value", ["", "1234567890", "123456789012", "1" * 15])
def test_mask_wrong_length(value):
    with pytest.raises(InvalidLength):
        mascara.mask(value)


def test_mask_letters_with_eleven_chars_is_not_a_cpf():
    with pytest.raises(InvalidFormat) as error:
        mascara.mask("1588139980A")
    assert str(error.value) == "CPF deve ter só dígitos."
    assert "1588139980" not in str(error.value)


@pytest.mark.parametrize(
    "value",
    [
        "***.813.998-**",  # já mascarado: recusa, não repete
        "<b>158.813.998-03</b>",
        "158.813.998-03\n",
        "CPF: 158.813.998-03",
        "158.813.998-03\x00",
        "\uff11" * 11,  # dígitos de largura total
    ],
)
def test_mask_rejects_unexpected_characters(value):
    with pytest.raises(InvalidFormat) as error:
        mascara.mask(value)
    assert "158" not in str(error.value)


def test_mask_rejects_long_input_before_scanning():
    with pytest.raises(InvalidLength):
        mascara.mask("1" * (MAX_INPUT_LENGTH + 1))
    mascara.mask("1" * 11 + " " * (MAX_INPUT_LENGTH - 11))  # no limite: passa


@pytest.mark.parametrize("value", [None, 15881399803, b"15881399803", ["1"]])
def test_mask_non_str_raises_type_error(value):
    with pytest.raises(TypeError, match="deve ser informado como str"):
        mascara.mask(value)  # type: ignore[arg-type]


@given(st.integers(min_value=0, max_value=2**32))
def test_property_generated_cpf_masks_to_fixed_shape(seed):
    number = cpf.generate(masked=True, rng=random.Random(seed))
    masked = mascara.mask(number)
    assert len(masked) == 14
    assert masked == mascara.mask(number.replace(".", "").replace("-", ""))
    assert masked.replace("*", "") != number  # nunca devolve o número inteiro


@given(st.integers(min_value=0, max_value=2**32), st.booleans())
def test_property_generated_cnpj_masks_to_fixed_shape(seed, alphanumeric):
    number = cnpj.generate(
        alphanumeric=alphanumeric, masked=True, rng=random.Random(seed)
    )
    masked = mascara.mask(number)
    assert len(masked) == 18
    assert masked[:6] == "**.***" and masked[-2:] == "**"
    assert masked[6:-3] == number[6:-3]


def test_mask_error_messages_name_the_document():
    # Mata os mutantes do nome usado em check_input (TypeError e InvalidFormat/Length).
    with pytest.raises(TypeError) as type_error:
        mascara.mask(None)  # type: ignore[arg-type]
    assert (
        str(type_error.value) == "Documento deve ser informado como str, não NoneType"
    )
    with pytest.raises(InvalidFormat) as format_error:
        mascara.mask("CPF: 1")
    assert str(format_error.value) == (
        "Documento contém caracteres não permitidos; use só letras, dígitos, "
        "espaços, '.', '-' e '/'."
    )
    with pytest.raises(InvalidLength) as length_error:
        mascara.mask("1" * 65)
    assert str(length_error.value) == (
        "Documento longo demais: a entrada pode ter no máximo 64 caracteres."
    )
