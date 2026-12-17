"""Testes de ``validate`` e das exceções que explicam a invalidez (ADR 0012)."""

import random

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

import pybrdocs
from pybrdocs import (
    boleto,
    cep,
    certidao,
    cnh,
    cnpj,
    cns,
    cpf,
    pis,
    pix_aleatoria,
    placa,
    renavam,
    titulo_eleitor,
)
from pybrdocs._utils import MAX_INPUT_LENGTH
from pybrdocs.exceptions import (
    InvalidChecksum,
    InvalidFormat,
    InvalidLength,
    ValidationError,
)

# Números gerados pela própria biblioteca (nada de dados reais, LGPD).
CPF = cpf.generate(rng=random.Random(2026))
CNPJ = cnpj.generate(alphanumeric=True, rng=random.Random(7))
CEP = "01001000"
PIS = pis.generate(rng=random.Random(2026))
PLACA = placa.generate(rng=random.Random(2026))
RENAVAM = renavam.generate(rng=random.Random(7))
CNH = cnh.generate(rng=random.Random(2026))
CNS = cns.generate(rng=random.Random(2026))
TITULO = titulo_eleitor.generate(rng=random.Random(2026))
CERTIDAO = certidao.generate(rng=random.Random(2026))
# Exemplo da especificação da Caixa, sem separadores.
BOLETO = "10499001270020000128770000000128110990000016000"
PIX = pix_aleatoria.generate(rng=random.Random(2026))
DOCS = {
    cpf: CPF,
    cnpj: CNPJ,
    cep: CEP,
    pis: PIS,
    placa: PLACA,
    renavam: RENAVAM,
    cnh: CNH,
    cns: CNS,
    titulo_eleitor: TITULO,
    certidao: CERTIDAO,
    boleto: BOLETO,
    pix_aleatoria: PIX,
}
ids = [m.__name__ for m in DOCS]


def with_wrong_check_digit(number: str) -> str:
    """Troca o último dígito por outro, o que sempre quebra o DV."""
    return number[:-1] + str((int(number[-1]) + 1) % 10)


def test_hierarchy():
    for error in (InvalidFormat, InvalidLength, InvalidChecksum):
        assert issubclass(error, ValidationError)
    # Quem já usa `except ValueError` continua pegando tudo.
    assert issubclass(ValidationError, ValueError)


@pytest.mark.parametrize("doc", DOCS, ids=ids)
def test_returns_compact_form(doc):
    number = DOCS[doc]
    assert doc.validate(number) == number
    assert doc.validate(doc.format(number)) == number


def test_cnpj_returns_uppercase():
    assert cnpj.validate("12.abc.345/01de-35") == "12ABC34501DE35"


def test_cep_has_no_checksum_but_rejects_zeros():
    with pytest.raises(InvalidFormat, match="faixa de CEP"):
        cep.validate("00000-000")


@pytest.mark.parametrize("doc", DOCS, ids=ids)
@pytest.mark.parametrize("value", ["", "1", "123"])
def test_wrong_length(doc, value):
    with pytest.raises(InvalidLength, match="mas a entrada tem"):
        doc.validate(value)


@pytest.mark.parametrize(
    "doc",
    [cpf, cnpj, pis, renavam, cnh, cns, titulo_eleitor, certidao, boleto],
    ids=[
        "cpf",
        "cnpj",
        "pis",
        "renavam",
        "cnh",
        "cns",
        "titulo_eleitor",
        "certidao",
        "boleto",
    ],
)
def test_wrong_check_digit(doc):
    with pytest.raises(InvalidChecksum, match="dígito verificador incorreto"):
        doc.validate(with_wrong_check_digit(DOCS[doc]))


@pytest.mark.parametrize(
    ("doc", "value", "message"),
    [
        (cpf, "11111111111", "todos os dígitos são iguais"),
        (cpf, "00000000000", "todos os dígitos são iguais"),
        (pis, "11111111111", "todos os dígitos são iguais"),
        (pis, "00000000000", "todos os dígitos são iguais"),
        (renavam, "00000000000", "todos os dígitos são iguais"),
        (renavam, "77777777777", "todos os dígitos são iguais"),
        (cnh, "00000000000", "todos os dígitos são iguais"),
        (cnh, "55555555555", "todos os dígitos são iguais"),
        (cns, "000000000000000", "começar com 1, 2, 7, 8 ou 9"),
        (cns, "300000000000000", "começar com 1, 2, 7, 8 ou 9"),
        (titulo_eleitor, "690847090028", "código da UF"),
        (titulo_eleitor, "690847092928", "código da UF"),
        (certidao, "10453901662013100012021000012321", "código do serviço"),
        (certidao, "10453901552013800012021000012321", "tipo do livro"),
        (certidao, "10453901552013000012021000012321", "tipo do livro"),
        (cnpj, "00000000000000", "todos os caracteres são iguais"),
        (cnpj, "GMX1TF3A7NUFA1", "devem ser números"),
        (cnpj, "gmx1tf3a7nuf1a", "devem ser números"),
        (placa, "1BC1234", "fora do padrão"),
        (placa, "ABCD234", "fora do padrão"),
        (placa, "ABC12D4", "fora do padrão"),
        (placa, "1234567", "fora do padrão"),
        (pix_aleatoria, "g" * 32, "dígitos hexadecimais"),
        (pix_aleatoria, "123e4567-e12b-12d1-a456-42665544000z", "dígitos hexadecimais"),
    ],
)
def test_invalid_format(doc, value, message):
    with pytest.raises(InvalidFormat, match=message):
        doc.validate(value)


@pytest.mark.parametrize("doc", DOCS, ids=ids)
@pytest.mark.parametrize("template", ["<b>{}</b>", "CPF: {}", "{}\n", "{}\x00", "{}٣"])
def test_unexpected_characters(doc, template):
    with pytest.raises(InvalidFormat, match="caracteres não permitidos"):
        doc.validate(template.format(DOCS[doc]))


@pytest.mark.parametrize("doc", DOCS, ids=ids)
def test_too_long_is_a_length_error(doc):
    with pytest.raises(InvalidLength, match="longo demais"):
        doc.validate("1" * (MAX_INPUT_LENGTH + 1))


@pytest.mark.parametrize("doc", DOCS, ids=ids)
@pytest.mark.parametrize("value", [None, 0, b"", [], object()])
def test_type_error(doc, value):
    with pytest.raises(TypeError, match=r"deve ser informado como str, não"):
        doc.validate(value)  # type: ignore[arg-type]


@pytest.mark.parametrize("doc", DOCS, ids=ids)
def test_format_errors_are_specific_but_still_value_errors(doc):
    with pytest.raises(InvalidLength):
        doc.format("1")
    with pytest.raises(InvalidFormat):
        doc.format("<b>1</b>")
    with pytest.raises(ValueError):
        doc.format("1")


# Valores inválidos de cada documento; nenhum deles aparece nas mensagens fixas.
BAD_VALUES = {
    cpf: ["<b>SEGREDO</b>", "7" * 11, "5" * 65, with_wrong_check_digit(CPF)],
    cnpj: [
        "<b>SEGREDO</b>",
        "7" * 14,
        "5" * 65,
        "GMX1TF3A7NUFA1",
        with_wrong_check_digit(CNPJ),
    ],
    cep: ["<b>SEGREDO</b>", "5" * 65, "123456789", "0" * 8],
    pis: ["<b>SEGREDO</b>", "7" * 11, "5" * 65, with_wrong_check_digit(PIS)],
    placa: ["<b>SEGREDO</b>", "5" * 65, "1BC1234", "ABC12345", "ABCD234"],
    renavam: ["<b>SEGREDO</b>", "7" * 11, "5" * 65, with_wrong_check_digit(RENAVAM)],
    cnh: ["<b>SEGREDO</b>", "7" * 11, "5" * 65, with_wrong_check_digit(CNH)],
    cns: ["<b>SEGREDO</b>", "3" * 15, "5" * 65, with_wrong_check_digit(CNS)],
    titulo_eleitor: [
        "<b>SEGREDO</b>",
        "7" * 12,
        "5" * 65,
        with_wrong_check_digit(TITULO),
    ],
    certidao: [
        "<b>SEGREDO</b>",
        "7" * 32,
        "5" * 65,
        with_wrong_check_digit(CERTIDAO),
    ],
    boleto: ["<b>SEGREDO</b>", "7" * 47, "5" * 65, with_wrong_check_digit(BOLETO)],
    pix_aleatoria: ["<b>SEGREDO</b>", "7" * 31, "5" * 65, "g" * 32],
}


@pytest.mark.parametrize("doc", DOCS, ids=ids)
def test_messages_never_repeat_the_value(doc):
    for value in BAD_VALUES[doc]:
        with pytest.raises(ValidationError) as caught:
            doc.validate(value)
        message = str(caught.value)
        assert value not in message
        assert value.strip("<b>/") not in message


# Alfabeto pequeno e cheio de armadilhas: dígitos, letras, máscara, Unicode.
TRICKY = "0123456789aAbBzZ .-/\t\u00a0\n<>٣²"


@pytest.mark.parametrize("doc", DOCS, ids=ids)
@settings(max_examples=300)
@given(st.text(alphabet=TRICKY, max_size=70))
def test_validate_agrees_with_is_valid_on_noise(doc, value):
    try:
        doc.validate(value)
    except ValidationError:
        assert not doc.is_valid(value)
    else:
        assert doc.is_valid(value)


@pytest.mark.parametrize("doc", DOCS, ids=ids)
@settings(max_examples=300)
@given(st.integers(0, 2**32), st.integers(0, 13), st.sampled_from("0159AZ"))
def test_validate_agrees_with_is_valid_near_valid_numbers(doc, seed, pos, char):
    # Números válidos com um caractere trocado: o caso que mais interessa.
    rng = random.Random(seed)
    if doc is cep:
        number = "".join(rng.choice("0123456789") for _ in range(8))
    elif doc is cnpj:
        number = cnpj.generate(alphanumeric=True, rng=rng)
    elif doc is boleto:
        number = BOLETO  # o boleto não tem generate
    else:
        number = doc.generate(rng=rng)
    pos %= len(number)
    mutated = number[:pos] + char + number[pos + 1 :]
    try:
        doc.validate(mutated)
    except ValidationError:
        assert not doc.is_valid(mutated)
    else:
        assert doc.is_valid(mutated)


@pytest.mark.parametrize("doc", DOCS, ids=ids)
@given(st.integers(0, 2**32))
def test_generated_numbers_validate(doc, seed):
    rng = random.Random(seed)
    if doc in (cep, boleto):
        return  # CEP e boleto não têm gerador
    number = cnpj.generate(True, rng=rng) if doc is cnpj else doc.generate(rng=rng)
    assert doc.validate(number) == number


def test_exceptions_module_is_exported():
    assert pybrdocs.exceptions.ValidationError is ValidationError
