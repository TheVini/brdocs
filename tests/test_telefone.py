"""Testes do telefone (ADR 0022).

As regras de numeração foram escritas de memória (ver docstring do módulo),
então os vetores aqui são os do próprio formato: celular de 9 dígitos
começando em 9 e fixo de 8 dígitos começando de 2 a 6.
"""

import random

import pytest
from hypothesis import given
from hypothesis import strategies as st

from pybrdocs import ddd, telefone
from pybrdocs._utils import MAX_INPUT_LENGTH
from pybrdocs.exceptions import InvalidFormat, InvalidLength

MOBILE = "11999999999"
LANDLINE = "1133334444"
NOT_STRINGS = [None, 11, 1.5, b"11999999999", ["11999999999"]]


@pytest.mark.parametrize(
    "value",
    [
        MOBILE,
        LANDLINE,
        "(11) 99999-9999",
        "(11)99999-9999",
        "11 99999-9999",
        "11.99999.9999",
        "(11) 3333-4444",
        "+55 11 99999-9999",
        "+5511999999999",
        "+55 (11) 99999-9999",
        "  +55 11 3333 4444  ",
        "5511999999999",  # sem "+", mas com 13 dígitos: só pode ser DDI
        "551133334444",
        "(55) 2333-4444",  # DDD 55 (RS), 10 dígitos: não é o código do país
        "55 2333 4444",
        "11\u00a099999-9999",
        "(11) 2333-4444",
        "(11) 5333-4444",
        "(11) 6333-4444",  # fixo vai até 6 (Res. 749, art. 11)
    ],
)
def test_valid(value):
    assert telefone.is_valid(value)
    telefone.validate(value)


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("(11) 99999-9999", "11999999999"),
        ("+55 11 3333-4444", "1133334444"),
        ("(55) 2333-4444", "5523334444"),  # o 55 do DDD fica
        ("55 55 99999-9999", "55999999999"),  # 55 de país e 55 de DDD
    ],
)
def test_validate_returns_national_digits(value, expected):
    assert telefone.validate(value) == expected


@pytest.mark.parametrize(
    "value",
    [
        "",
        "1",
        "1199999999",  # 10 dígitos, mas o 1º é 9: celular sem o 9 do meio
        "119999999999",  # 12 dígitos sem ser DDI
        "11 7333-4444",  # fixo só vai até 6 (Res. 749, art. 11)
        "11 8333-4444",
        "11 1333-4444",
        "11 89999-9999",  # 9 dígitos que não começam em 9
        "11 09999-9999",
        "(20) 99999-9999",  # DDD que não existe
        "(00) 99999-9999",
        "+1 11 99999-9999",  # outro país
        "+351 11 99999-9999",
        "+44 20 7946 0958",
        "011 99999-9999",  # zero de discagem fora do escopo
        "0800 123 4567",
        "190",
        "(11 99999-9999",  # parênteses mal fechados
        "11) 99999-9999",
        ")11( 99999-9999",
        "((11)) 99999-9999",
        "(1) 199999-9999",  # parênteses que não cobrem o DDD
        "(99) 11 99999-9999",  # parênteses com DDD diferente do número
        "11 +99999-9999",  # "+" no meio
        "++55 11 99999-9999",
        "55+ 11 99999-9999",
        "+55",
        "+",
    ],
)
def test_invalid(value):
    assert telefone.is_valid(value) is False
    with pytest.raises(ValueError):
        telefone.validate(value)
    with pytest.raises(ValueError):
        telefone.format(value)


@pytest.mark.parametrize(
    ("value", "error"),
    [
        ("1199999", InvalidLength),
        ("1" * 14, InvalidLength),
        ("+55 11 9999", InvalidLength),
        ("1" * (MAX_INPUT_LENGTH + 1), InvalidLength),
        ("(11) 99999-9999 ramal 2", InvalidFormat),
        ("<b>11999999999</b>", InvalidFormat),
        ("11999999999\n", InvalidFormat),
        ("(20) 99999-9999", InvalidFormat),
        ("+1 11 99999-9999", InvalidFormat),
        ("11 7333-4444", InvalidFormat),
        ("11 89999-9999", InvalidFormat),
        ("(11 99999-9999", InvalidFormat),
        ("11 +99999-9999", InvalidFormat),
    ],
)
def test_error_types(value, error):
    with pytest.raises(error):
        telefone.validate(value)


@pytest.mark.parametrize("value", [MOBILE, LANDLINE, "+55 (11) 99999-9999"])
def test_error_messages_do_not_repeat_the_input(value):
    # Troca um dígito para ficar inválido e confere que a mensagem não o cita.
    bad = value.replace("1", "0", 1) + "9999"
    with pytest.raises(ValueError) as exc:
        telefone.validate(bad)
    assert bad not in str(exc.value)
    assert bad.strip() not in str(exc.value)


@pytest.mark.parametrize("value", NOT_STRINGS)
def test_non_strings(value):
    assert telefone.is_valid(value) is False
    for function in (telefone.validate, telefone.format, telefone.to_e164):
        with pytest.raises(TypeError):
            function(value)


@pytest.mark.parametrize(
    ("value", "masked", "e164"),
    [
        (MOBILE, "(11) 99999-9999", "+5511999999999"),
        (LANDLINE, "(11) 3333-4444", "+551133334444"),
        ("+55 (21) 2333 4444", "(21) 2333-4444", "+552123334444"),
        ("(55) 99999-9999", "(55) 99999-9999", "+5555999999999"),
    ],
)
def test_format_and_e164(value, masked, e164):
    assert telefone.format(value) == masked
    assert telefone.to_e164(value) == e164
    assert telefone.format(masked) == masked
    assert telefone.to_e164(e164) == e164


def test_only_the_phone_module_accepts_parentheses_and_plus():
    # ADR 0022: os outros módulos seguem a regra estrita do ADR 0008.
    assert ddd.is_valid("(11)") is False
    assert ddd.is_valid("+11") is False
    assert telefone.is_valid("(11) 99999-9999")


@pytest.mark.parametrize("mobile", [True, False])
def test_generate_is_valid_and_reproducible(mobile):
    first = telefone.generate(rng=random.Random(7), mobile=mobile)
    assert first == telefone.generate(rng=random.Random(7), mobile=mobile)
    assert telefone.is_valid(first)
    assert len(first) == (11 if mobile else 10)
    assert first[2] == "9" if mobile else first[2] in "2345"
    masked = telefone.generate(masked=True, rng=random.Random(7), mobile=mobile)
    assert telefone.validate(masked) == first
    assert masked.startswith(f"({first[:2]}) ")


def test_generate_without_rng_is_valid():
    assert telefone.is_valid(telefone.generate())


def test_generate_mobile_is_keyword_only():
    with pytest.raises(TypeError):
        telefone.generate(False, None, False)  # type: ignore[misc]  # pyright: ignore[reportCallIssue]


@given(st.integers(0, 2**32), st.booleans(), st.booleans())
def test_generated_numbers_are_valid(seed, masked, mobile):
    value = telefone.generate(masked=masked, rng=random.Random(seed), mobile=mobile)
    assert telefone.is_valid(value)
    assert telefone.is_valid(telefone.to_e164(value))
    assert telefone.format(telefone.to_e164(value)) == telefone.format(value)


@given(st.text(max_size=80))
def test_is_valid_never_raises(text):
    assert telefone.is_valid(text) in (True, False)


@given(st.text(alphabet="0123456789 ()+-./\t", max_size=80))
def test_valid_implies_validate_and_format_work(text):
    if telefone.is_valid(text):
        digits = telefone.validate(text)
        assert len(digits) in (10, 11)
        assert ddd.is_valid(digits[:2])
        assert telefone.is_valid(telefone.format(text))
    else:
        with pytest.raises(ValueError):
            telefone.validate(text)


# Mensagens de erro (mutação: ninguém conferia o texto, só o tipo). Compara a
# mensagem inteira, porque um trecho também casaria com texto acrescentado.
_PLUS = "Telefone com '+' em posição inválida: ele vem no início."
_PARENS = "Telefone com parênteses inválidos: use um par no DDD."
_LENGTH = (
    "Telefone deve ter 10 ou 11 dígitos com DDD (sem o +55), mas a entrada tem {}."
)


@pytest.mark.parametrize(
    ("value", "error", "message"),
    [
        (
            "1" * 65,
            InvalidLength,
            "Telefone longo demais: a entrada pode ter no máximo 64 caracteres.",
        ),
        (
            "11 99999-9999 x",
            InvalidFormat,
            "Telefone contém caracteres não permitidos; use só dígitos, "
            "espaços, '.', '-', '/', '(', ')' e '+'.",
        ),
        ("11 +99999-9999", InvalidFormat, _PLUS),
        ("++55 11 99999-9999", InvalidFormat, _PLUS),
        ("(11 99999-9999", InvalidFormat, _PARENS),
        ("((11)) 99999-9999", InvalidFormat, _PARENS),
        (")11( 99999-9999", InvalidFormat, _PARENS),
        ("(1) 199999-9999", InvalidFormat, _PARENS),
        (
            "+44 20 7946 0958",
            InvalidFormat,
            "Só há suporte a telefones do Brasil (+55).",
        ),
        ("1199999", InvalidLength, _LENGTH.format(7)),
        ("20 99999-9999", InvalidFormat, "Telefone com DDD que não é usado no Brasil."),
        (
            "11 89999-9999",
            InvalidFormat,
            "Celular com 9 dígitos deve começar com 9.",
        ),
        (
            "11 7333-4444",
            InvalidFormat,
            "Número de 8 dígitos deve ser de telefone fixo (começar com 2 a 6).",
        ),
    ],
)
def test_error_messages_say_what_is_wrong(value, error, message):
    with pytest.raises(error) as info:
        telefone.validate(value)
    assert str(info.value) == message


def test_non_string_message_names_the_document():
    with pytest.raises(TypeError) as info:
        telefone.format(11)  # type: ignore[arg-type]  # pyright: ignore[reportArgumentType]
    assert str(info.value) == "Telefone deve ser informado como str, não int"


class _LowestRng(random.Random):
    # Sorteio sempre no menor valor, para provar que o 0 pode sair em
    # qualquer posição do número (só o primeiro dígito tem regra).
    def randint(self, a: int, b: int) -> int:
        return a


@pytest.mark.parametrize("mobile", [True, False])
def test_generate_can_draw_zeros_after_the_first_digit(mobile):
    number = telefone.generate(rng=_LowestRng(), mobile=mobile)
    assert telefone.is_valid(number)
    assert number.endswith("0000000")


def test_generate_is_mobile_by_default():
    assert len(telefone.validate(telefone.generate(rng=random.Random(1)))) == 11
