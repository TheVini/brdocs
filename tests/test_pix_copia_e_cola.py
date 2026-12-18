"""Testes de pybrdocs.pix_copia_e_cola (ADR 0037).

Só dados fictícios: os exemplos do manual do Pix e códigos montados aqui com
a chave aleatória gerada com semente fixa. O CRC dos testes vem de
``binascii.crc_hqx``, que é o CRC-16/CCITT-FALSE da biblioteca padrão e não
compartilha código com o módulo.
"""

import binascii
import random
import re

import pytest
from hypothesis import given
from hypothesis import strategies as st

from pybrdocs import pix_aleatoria, pix_copia_e_cola
from pybrdocs.exceptions import InvalidChecksum, InvalidFormat, InvalidLength
from pybrdocs.pix_copia_e_cola import MAX_PAYLOAD_LENGTH, is_valid, validate

KEY = pix_aleatoria.generate(masked=True, rng=random.Random(2026))


def tlv(field_id: str, value: str) -> str:
    return f"{field_id}{len(value):02d}{value}"


def crc(text: str) -> str:
    return f"{binascii.crc_hqx(text.encode(), 0xFFFF):04X}"


def build(*, drop: str = "", **override: str) -> str:
    """Monta um código estático válido; ``override`` troca o valor de ``fNN``."""
    fields = {
        "00": "01",
        "26": tlv("00", "br.gov.bcb.pix") + tlv("01", KEY),
        "52": "0000",
        "53": "986",
        "58": "BR",
        "59": "Fulano de Tal",
        "60": "BRASILIA",
        "62": tlv("05", "***"),
    }
    fields.update({k[1:]: v for k, v in override.items()})
    for field_id in drop.split(","):
        fields.pop(field_id, None)
    body = "".join(tlv(i, v) for i, v in fields.items()) + "6304"
    return body + crc(body)


# Exemplos do Manual de Padrões para Iniciação do Pix 2.10.0 (BCB), seções 2.6.3
# (estático, CRC 1D3D) e 2.7 (dinâmico, CRC 64E4).
STATIC = (
    "00020126580014br.gov.bcb.pix0136123e4567-e12b-12d1-a456-426655440000"
    "5204000053039865802BR5913Fulano de Tal6008BRASILIA62070503***63041D3D"
)
DYNAMIC = (
    "00020101021226700014br.gov.bcb.pix2548pix.example.com/"
    "8b3da2f39a4140d1a91abd93113bd4415204000053039865802BR5913Fulano de Tal"
    "6008BRASILIA62070503***630464E4"
)


@pytest.mark.parametrize("code", [STATIC, DYNAMIC, build()])
def test_valid_codes(code):
    assert is_valid(code)
    assert validate(code) == code


def test_crc_function_matches_standard_library():
    assert pix_copia_e_cola._crc16("123456789") == "29B1"
    assert crc(STATIC[:-4]) == "1D3D"


def test_surrounding_whitespace_is_ignored_and_removed():
    assert validate(f"  {STATIC}\r\n") == STATIC


def test_lowercase_crc_is_accepted():
    assert is_valid(STATIC[:-4] + "1d3d")


def test_gui_is_case_insensitive():
    code = build(f26=tlv("00", "BR.GOV.BCB.PIX") + tlv("01", KEY))
    assert is_valid(code)


def test_optional_fields():
    assert is_valid(build(f54="123.45"))
    assert is_valid(build(f54="10"))
    assert is_valid(build(f01="11"))
    assert is_valid(build(f62=tlv("05", "ABC123")))


def test_other_arrangement_next_to_pix():
    other = tlv("00", "br.com.exemplo") + tlv("01", "x")
    assert is_valid(build(f27=other))


def test_wrong_crc_raises_checksum_error():
    with pytest.raises(InvalidChecksum) as error:
        validate(STATIC[:-4] + "0000")
    assert "1D3D" not in str(error.value)
    assert not is_valid(STATIC[:-1] + "E")


def test_changing_any_character_breaks_it():
    # Trocar um caractere do corpo sem refazer o CRC sempre invalida.
    for i in range(0, len(STATIC) - 4, 7):
        other = "9" if STATIC[i] != "9" else "8"
        assert not is_valid(STATIC[:i] + other + STATIC[i + 1 :])


@pytest.mark.parametrize(
    ("code", "message"),
    [
        (build(f00="02"), "000201"),
        (build(f01="13"), "campo 01"),
        (build(drop="26"), "GUI"),
        (build(f26=tlv("00", "br.gov.bcb.pix")), "chave (01) ou a URL (25)"),
        (
            build(f26=tlv("00", "br.gov.bcb.pix") + tlv("01", "a") + tlv("25", "b")),
            "só um",
        ),
        (build(f26=tlv("00", "br.gov.bcb.pix") + tlv("01", "")), "vazia"),
        (build(f52="12"), "campo 52"),
        (build(drop="52"), "campo 52"),
        (build(f53="840"), "986"),
        (build(f54="1,50"), "campo 54"),
        (build(f54="1.234"), "campo 54"),
        (build(f54="1" * 14), "campo 54"),
        (build(f58="US"), "BR"),
        (build(f59=""), "campo 59"),
        (build(f59="a" * 26), "campo 59"),
        (build(f60=""), "campo 60"),
        (build(f60="a" * 16), "campo 60"),
        (build(drop="62"), "campo 62"),
        (build(f62=tlv("05", "a b")), "txid"),
        (build(f62=tlv("05", "a" * 26)), "txid"),
        (build(f62=tlv("06", "x")), "txid"),
        (build(f62="0501"), "tamanho"),
    ],
)
def test_structure_errors(code, message):
    assert not is_valid(code)
    with pytest.raises(InvalidFormat, match=re.escape(message)):
        validate(code)


@pytest.mark.parametrize(
    "code",
    [
        "",
        "0002",
        "00020163040000",  # sem os campos obrigatórios
        STATIC[:-1],  # CRC com 3 dígitos: tamanho do campo 63 passa do fim
        STATIC + "00",  # sobra depois do CRC
        "ab" + STATIC,
        STATIC.replace("5204", "52xx"),
        STATIC[:20] + "9999" + STATIC[24:],  # tamanho maior que o resto
    ],
)
def test_malformed_codes(code):
    assert not is_valid(code)
    with pytest.raises(InvalidFormat):
        validate(code)


def test_crc_must_be_the_last_field():
    # Campo 63 no meio e outro campo depois: o CRC não é o último.
    body = build(drop="62")[:-8]
    code = body + "6304ABCD" + tlv("62", tlv("05", "***"))
    assert not is_valid(code)
    with pytest.raises(InvalidFormat, match="último"):
        validate(code)


def test_crc_with_non_hex_digits():
    code = STATIC[:-4] + "ZZZZ"
    with pytest.raises(InvalidFormat, match="hexadecimais"):
        validate(code)


def test_duplicate_field():
    body = build(drop="")[:-8] + tlv("58", "BR")
    code = body + "6304" + crc(body + "6304")
    with pytest.raises(InvalidFormat, match="repetido"):
        validate(code)


def test_duplicate_field_inside_pix_template():
    inner = tlv("00", "br.gov.bcb.pix") + tlv("01", KEY) + tlv("01", KEY)
    with pytest.raises(InvalidFormat, match="repetido"):
        validate(build(f26=inner))


@pytest.mark.parametrize("char", ["\n", "\x00", "é", "<", "\u0663"])
def test_non_printable_or_non_ascii(char):
    code = build(f59=f"Fulano{char}")
    if char == "<":
        assert is_valid(code)  # ASCII imprimível: o formato aceita
    else:
        assert not is_valid(code)
        with pytest.raises(InvalidFormat, match="ASCII"):
            validate(code)


def test_length_limit():

    # Preenche com campos de outros arranjos (até 99 caracteres cada) até
    # chegar a exatamente 512 caracteres: passa; com 513, é recusado.
    def with_size(size: int) -> str:
        fillers = {}
        missing = size - len(build())
        for field_id in range(27, 40):
            chunk = min(99, max(0, missing - 4))
            if missing < 5:
                break
            fillers[f"f{field_id}"] = "x" * chunk
            missing -= 4 + chunk
        return build(**fillers)

    exact = with_size(MAX_PAYLOAD_LENGTH)
    assert len(exact) == MAX_PAYLOAD_LENGTH
    assert is_valid(exact)
    over = with_size(MAX_PAYLOAD_LENGTH + 1)
    assert len(over) == MAX_PAYLOAD_LENGTH + 1
    with pytest.raises(InvalidLength):
        validate(over)
    with pytest.raises(InvalidLength):
        validate("0" * 10_000_000)


@pytest.mark.parametrize("value", [None, 123, b"0002", ["0002"], 1.5])
def test_non_str(value):
    assert is_valid(value) is False
    with pytest.raises(TypeError):
        validate(value)  # type: ignore[arg-type]


def test_messages_never_repeat_the_input():
    marker = "SEGREDO-UNICO-123"
    for code in (build(f59=marker * 2), build(f59=marker)[:-4] + "0000", marker * 40):
        with pytest.raises(ValueError) as error:
            validate(code)
        assert marker not in str(error.value)
        assert KEY not in str(error.value)


@given(
    name=st.text(
        alphabet=st.characters(min_codepoint=32, max_codepoint=126),
        min_size=1,
        max_size=25,
    ),
    city=st.text(
        alphabet=st.characters(min_codepoint=32, max_codepoint=126),
        min_size=1,
        max_size=15,
    ),
    cents=st.integers(min_value=0, max_value=10**9),
)
def test_built_codes_are_valid_and_a_wrong_crc_is_not(name, city, cents):
    amount = f"{cents // 100}.{cents % 100:02d}"
    code = build(f59=name, f60=city, f54=amount)
    assert is_valid(code)
    wrong = code[:-1] + ("0" if code[-1] != "0" else "1")
    assert not is_valid(wrong)


@given(st.text(max_size=600))
def test_never_raises_on_arbitrary_text(text):
    assert isinstance(is_valid(text), bool)


# --- Rodada de mutação (mutmut) em pix_copia_e_cola -------------------------

PIX_ACCOUNT = tlv("00", "br.gov.bcb.pix") + tlv("01", KEY)


def test_pix_account_range_is_26_to_51_inclusive():
    # 26 e 51 são as pontas da faixa; 25 e 80 ficam de fora.
    assert is_valid(build(f26=PIX_ACCOUNT))
    assert is_valid(build(drop="26", f51=PIX_ACCOUNT))
    for outside in ("f25", "f80"):
        code = build(drop="26", **{outside: PIX_ACCOUNT})
        with pytest.raises(InvalidFormat, match="GUI"):
            validate(code)


def test_boundary_values_are_accepted():
    assert is_valid(build(f54="1234567890.12"))  # 13 caracteres
    assert is_valid(build(f59="a" * 25))
    assert is_valid(build(f60="a" * 15))
    assert is_valid(build(f62=tlv("05", "a" * 25)))


def test_field_00_must_come_first():
    # Campo 00 com valor 01, mas depois dos outros: o código não começa com
    # 000201 e deve ser recusado, mesmo com o CRC certo.
    body = build()[6:-8] + "000201" + "6304"
    code = body + crc(body)
    assert not is_valid(code)
    with pytest.raises(InvalidFormat, match="000201"):
        validate(code)


def test_outer_length_check_allows_64_extra_whitespace_characters():
    padded = STATIC + " " * (MAX_PAYLOAD_LENGTH + 64 - len(STATIC))
    assert len(padded) == MAX_PAYLOAD_LENGTH + 64
    assert validate(padded) == STATIC
    with pytest.raises(InvalidLength):
        validate(padded + " ")


@pytest.mark.parametrize("suffix", ["\x0b", "\x0c", "\x85", "\u00a0"])
def test_only_space_tab_cr_lf_are_stripped(suffix):
    assert not is_valid(STATIC + suffix)
    assert not is_valid(suffix + STATIC)


def test_only_whitespace_is_stripped_not_other_characters():
    assert not is_valid("X" + STATIC)
    assert not is_valid(STATIC + "X")


def test_type_error_message_names_the_type():
    with pytest.raises(TypeError) as error:
        validate(123)  # type: ignore[arg-type]
    assert str(error.value) == "Pix copia e cola deve ser str, mas recebeu int."
    with pytest.raises(TypeError) as error:
        validate(None)  # type: ignore[arg-type]
    assert str(error.value) == "Pix copia e cola deve ser str, mas recebeu NoneType."


_PREFIX = "Pix copia e cola inválido: "
_PIX_ONLY_URL_AND_KEY = tlv("00", "br.gov.bcb.pix") + tlv("01", "a") + tlv("25", "b")


@pytest.mark.parametrize(
    ("code", "message"),
    [
        ("ab" + STATIC, _PREFIX + "campo mal formado em código."),
        (
            build(f26="0014br.gov.bcb.pixzz"),
            _PREFIX + "campo mal formado em campo 26.",
        ),
        (build(f62="zz"), _PREFIX + "campo mal formado em campo 62."),
        (STATIC.replace("5204", "52xx"), _PREFIX + "campo mal formado em código."),
        (
            "00990",
            _PREFIX + "tamanho do campo 00 (código) passa do fim do código.",
        ),
        (
            build(f62=tlv("05", "***") + tlv("05", "***")),
            _PREFIX + "campo 05 repetido (campo 62).",
        ),
        ("a\nb", _PREFIX + "só caracteres ASCII imprimíveis."),
        (build(f00="02"), _PREFIX + "o código deve começar com 000201."),
        (build(f01="13"), _PREFIX + "o campo 01 deve ser 11 ou 12."),
        (
            build(drop="26"),
            _PREFIX + "falta o campo 26 a 51 com o GUI br.gov.bcb.pix.",
        ),
        (
            build(f26=tlv("00", "br.gov.bcb.pix")),
            _PREFIX + "o campo do Pix deve ter a chave (01) ou a URL (25), e só um "
            "deles.",
        ),
        (
            build(f26=_PIX_ONLY_URL_AND_KEY),
            _PREFIX + "o campo do Pix deve ter a chave (01) ou a URL (25), e só um "
            "deles.",
        ),
        (
            build(f26=tlv("00", "br.gov.bcb.pix") + tlv("01", "")),
            _PREFIX + "chave ou URL vazia.",
        ),
        (
            build(f26=tlv("00", "br.gov.bcb.pix") + tlv("25", "")),
            _PREFIX + "chave ou URL vazia.",
        ),
        (build(f52="12"), _PREFIX + "o campo 52 deve ter 4 dígitos."),
        (build(drop="52"), _PREFIX + "o campo 52 deve ter 4 dígitos."),
        (build(f53="840"), _PREFIX + "o campo 53 deve ser 986 (real)."),
        (build(f54="1,50"), _PREFIX + "o campo 54 (valor) está mal formado."),
        (build(f58="US"), _PREFIX + "o campo 58 deve ser BR."),
        (
            build(f59=""),
            _PREFIX + "o campo 59 (nome) deve ter 1 a 25 caracteres.",
        ),
        (
            build(f60="a" * 16),
            _PREFIX + "o campo 60 (cidade) deve ter 1 a 15 caracteres.",
        ),
        (build(drop="62"), _PREFIX + "falta o campo 62 (dados adicionais)."),
        (
            build(f62=tlv("05", "a b")),
            _PREFIX + "o txid (62-05) deve ter 1 a 25 letras e dígitos, ou ***.",
        ),
        (
            build(f62=tlv("06", "x")),
            _PREFIX + "o txid (62-05) deve ter 1 a 25 letras e dígitos, ou ***.",
        ),
    ],
)
def test_error_messages_are_exact(code, message):
    with pytest.raises(InvalidFormat) as error:
        validate(code)
    assert str(error.value) == message


def test_last_field_and_crc_format_messages_are_exact():
    # Campo 63 que não é o último, e CRC com letras fora de A-F.
    body = build()[:-8]
    not_last = body + "6304" + "1D3D" + tlv("99", "x")
    with pytest.raises(InvalidFormat) as error:
        validate(not_last)
    assert str(error.value) == _PREFIX + "o campo 63 (CRC16) deve ser o último."
    with pytest.raises(InvalidFormat) as error:
        validate(body + "6304" + "ZZZZ")
    assert str(error.value) == _PREFIX + "o CRC16 deve ter 4 dígitos hexadecimais."


def test_checksum_and_length_messages_are_exact():
    with pytest.raises(InvalidChecksum) as checksum:
        validate(STATIC[:-4] + "0000")
    assert str(checksum.value) == _PREFIX + "o CRC16 não confere."
    expected = "Pix copia e cola deve ter no máximo 512 caracteres."
    for text in ("0" * 10_000_000, "0" * (MAX_PAYLOAD_LENGTH + 1)):
        with pytest.raises(InvalidLength) as length:
            validate(text)
        assert str(length.value) == expected
