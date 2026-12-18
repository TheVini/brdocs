"""Testes de segurança: entradas maliciosas ou absurdas.

Ver SECURITY.md e docs/adr/0008-entrada-estrita.md.
"""

import time

import pytest
from hypothesis import given
from hypothesis import strategies as st

from pybrdocs import (
    boleto,
    boleto_arrecadacao,
    cep,
    certidao,
    cnh,
    cnpj,
    cns,
    cpf,
    meses,
    pis,
    pix_aleatoria,
    placa,
    renavam,
    telefone,
    titulo_eleitor,
)
from pybrdocs._utils import MAX_INPUT_LENGTH

VALID = {
    cpf: "158.813.998-03",
    cnpj: "12.ABC.345/01DE-35",
    cep: "01001-000",
    pis: "158.81399.86-6",
    placa: "DKQ-8139",  # gerada com random.Random(2026)
    renavam: "5260181590-7",  # gerado com random.Random(7)
    cnh: "158 813 998 30",  # gerado com random.Random(2026)
    cns: "158 8139 9869 0000",  # gerado com random.Random(2026)
    titulo_eleitor: "1598 8001 1171",  # gerado com random.Random(2026)
    certidao: "12490641552026584829880172196025",  # Random(2026)
    boleto: "10499.00127 00200.001287 70000.000128 1 10990000016000",  # Caixa
    boleto_arrecadacao: "84670000000-9 10991042202-0 31231000000-4 00000054321-5",
    telefone: "(32) 95881-3998",  # gerado com random.Random(2026)
    pix_aleatoria: "f38b2ffc-80a4-4f5a-91c9-bc701e7ea419",  # Random(2026)
}
DOCS = list(VALID)
ids = [m.__name__ for m in DOCS]

WRAPPERS = [
    "<b>{}</b>",  # HTML: seria guardado como XSS se o app salvasse o original
    "<script>{}</script>",
    "{}\n",  # quebra de linha: injeção em logs ou cabeçalhos
    "{}\r\nSet-Cookie: x=1",
    "{}\x00",  # byte nulo
    "'; DROP TABLE clientes; -- {}",
    "{}#",
    "CPF: {}",
    "{}​",  # espaço de largura zero
]


@pytest.mark.parametrize("doc", DOCS, ids=ids)
@pytest.mark.parametrize("wrapper", WRAPPERS)
def test_rejects_valid_number_wrapped_in_other_characters(doc, wrapper):
    value = wrapper.format(VALID[doc])
    assert doc.is_valid(value) is False
    # Com um boleto mascarado (54 caracteres), alguns invólucros passam de 64:
    # aí o erro é o do tamanho, que também recusa a entrada.
    message = "caracteres não permitidos|longo demais"
    with pytest.raises(ValueError, match=message):
        doc.format(value)
    with pytest.raises(ValueError, match=message):
        doc.validate(value)


@pytest.mark.parametrize("doc", DOCS, ids=ids)
def test_accepts_real_world_separators(doc):
    value = VALID[doc]
    for variant in (value, f"  {value}  ", value.replace("-", " "), f"\t{value}"):
        assert doc.is_valid(variant), repr(variant)


def test_accepts_non_breaking_space_from_copy_paste():
    assert cpf.is_valid("158\u00a0813\u00a0998\u00a003")


@pytest.mark.parametrize("doc", DOCS, ids=ids)
def test_rejects_fullwidth_and_other_unicode_digits(doc):
    fullwidth = VALID[doc].translate(
        {ord(c): ord(c) + 0xFEE0 for c in "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"}
    )
    assert doc.is_valid(fullwidth) is False


@pytest.mark.parametrize("doc", DOCS, ids=ids)
def test_length_limit(doc):
    padded = VALID[doc].center(MAX_INPUT_LENGTH)
    assert len(padded) == MAX_INPUT_LENGTH
    assert doc.is_valid(padded)
    assert doc.is_valid(padded + " ") is False
    with pytest.raises(ValueError, match="longo demais"):
        doc.format(padded + " ")
    assert doc.validate(padded) == doc.validate(VALID[doc])
    with pytest.raises(ValueError, match="longo demais"):
        doc.validate(padded + " ")


@pytest.mark.parametrize("doc", DOCS, ids=ids)
def test_huge_input_is_rejected_fast(doc):
    huge = "1" * 50_000_000  # 50 MB

    def rejects_huge() -> float:
        start = time.perf_counter()
        assert doc.is_valid(huge) is False
        with pytest.raises(ValueError):
            doc.format(huge)
        with pytest.raises(ValueError):
            doc.validate(huge)
        return time.perf_counter() - start

    # Sem o limite, isto levava ~0,5 s por chamada. Com ele, é instantâneo.
    # Melhor de 5 execuções, para um atraso isolado do runner (Windows do CI)
    # não derrubar o teste. O(1) por chamada, 5 repetições.
    assert min(rejects_huge() for _ in range(5)) < 0.05


@pytest.mark.parametrize("doc", DOCS, ids=ids)
def test_error_messages_never_echo_input(doc):
    secret = "<b>" + VALID[doc] + "</b>"
    with pytest.raises(ValueError) as exc:
        doc.format(secret)
    assert VALID[doc] not in str(exc.value)
    assert "<b>" not in str(exc.value)


@given(st.text(min_size=1), st.sampled_from(DOCS))
def test_any_disallowed_character_makes_input_invalid(text, doc):
    allowed = set("0123456789 .-/\t\u00a0")
    if doc is telefone:
        allowed |= set("()+")  # só o telefone aceita estes (ADR 0022)
    if doc in (cnpj, placa, pix_aleatoria):
        allowed |= set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz")
    if set(text) - allowed:
        assert doc.is_valid(VALID[doc] + text) is False


@pytest.mark.parametrize("doc", DOCS, ids=ids)
def test_format_accepts_input_at_exact_length_limit(doc):
    padded = VALID[doc].center(MAX_INPUT_LENGTH)
    assert doc.format(padded) == doc.format(VALID[doc])


@pytest.mark.parametrize(
    ("doc", "message"),
    [
        (
            cpf,
            "CPF contém caracteres não permitidos; "
            "use só dígitos, espaços, '.', '-' e '/'.",
        ),
        (
            cnpj,
            "CNPJ contém caracteres não permitidos; "
            "use só letras, dígitos, espaços, '.', '-' e '/'.",
        ),
        (
            cep,
            "CEP contém caracteres não permitidos; "
            "use só dígitos, espaços, '.', '-' e '/'.",
        ),
        (
            pis,
            "PIS contém caracteres não permitidos; "
            "use só dígitos, espaços, '.', '-' e '/'.",
        ),
        (
            placa,
            "Placa contém caracteres não permitidos; "
            "use só letras, dígitos, espaços, '.', '-' e '/'.",
        ),
        (
            renavam,
            "RENAVAM contém caracteres não permitidos; "
            "use só dígitos, espaços, '.', '-' e '/'.",
        ),
        (
            cnh,
            "CNH contém caracteres não permitidos; "
            "use só dígitos, espaços, '.', '-' e '/'.",
        ),
        (
            boleto,
            "Boleto contém caracteres não permitidos; "
            "use só dígitos, espaços, '.', '-' e '/'.",
        ),
        (
            boleto_arrecadacao,
            "Boleto de arrecadação contém caracteres não permitidos; "
            "use só dígitos, espaços, '.', '-' e '/'.",
        ),
        (
            certidao,
            "Certidão contém caracteres não permitidos; "
            "use só dígitos, espaços, '.', '-' e '/'.",
        ),
        (
            cns,
            "CNS contém caracteres não permitidos; "
            "use só dígitos, espaços, '.', '-' e '/'.",
        ),
        (
            titulo_eleitor,
            "Título de eleitor contém caracteres não permitidos; "
            "use só dígitos, espaços, '.', '-' e '/'.",
        ),
        (
            telefone,
            "Telefone contém caracteres não permitidos; "
            "use só dígitos, espaços, '.', '-', '/', '(', ')' e '+'.",
        ),
        (
            pix_aleatoria,
            "Chave Pix aleatória contém caracteres não permitidos; "
            "use só letras, dígitos, espaços, '.', '-' e '/'.",
        ),
    ],
    ids=ids,
)
def test_disallowed_characters_message(doc, message):
    with pytest.raises(ValueError) as exc:
        doc.format(VALID[doc] + "#")
    assert str(exc.value) == message


def test_too_long_message():
    with pytest.raises(ValueError) as exc:
        cpf.format("1" * 65)
    assert str(exc.value) == (
        "CPF longo demais: a entrada pode ter no máximo 64 caracteres."
    )


@pytest.mark.parametrize("wrapper", WRAPPERS)
def test_meses_rejects_month_wrapped_in_other_characters(wrapper):
    # meses não é documento, mas recebe texto de usuário do mesmo jeito.
    assert meses.is_valid("março") is True
    value = wrapper.format("março")
    assert meses.is_valid(value) is False
    with pytest.raises(ValueError) as exc:
        meses.name(value)
    assert "março" not in str(exc.value)


def test_meses_huge_input_is_rejected_fast():
    start = time.perf_counter()
    assert meses.is_valid("jan" * 10_000_000) is False
    assert time.perf_counter() - start < 0.1


@pytest.mark.parametrize("wrapper", WRAPPERS)
def test_mask_rejects_wrapped_input_without_echoing_it(wrapper):
    # pybrdocs.mascara.mask segue a mesma entrada estrita dos documentos (ADR 0033).
    from pybrdocs import mascara

    with pytest.raises(ValueError) as error:
        mascara.mask(wrapper.format(VALID[cpf]))
    assert "158" not in str(error.value)
    assert "script" not in str(error.value)


def test_find_huge_text_is_rejected_before_scanning(monkeypatch):
    # pybrdocs.extrair.find recusa texto acima do limite sem varrê-lo (ADR 0034).
    from pybrdocs import extrair

    def boom(*_a: object, **_k: object) -> None:
        raise AssertionError("o texto grande foi varrido antes de ser recusado")

    monkeypatch.setattr(
        extrair, "_PATTERNS", ((("cpf", type("P", (), {"finditer": boom})(), boom),))
    )
    with pytest.raises(ValueError):
        extrair.find("1" * (extrair.MAX_TEXT_LENGTH + 1))


@pytest.mark.parametrize(
    "payload",
    [
        "<script>alert(1)</script>",
        "00020126\n63041D3D",
        "00" * 5_000_000,
        "0" * 513,
        "\x00" * 10,
        "9" * 600,
    ],
)
def test_pix_copia_e_cola_rejects_hostile_input_without_echo(payload):
    # pybrdocs.pix_copia_e_cola segue o ADR 0037: limite próprio de 512
    # caracteres, só ASCII imprimível, e erros que não repetem a entrada.
    from pybrdocs import pix_copia_e_cola

    assert pix_copia_e_cola.is_valid(payload) is False
    with pytest.raises(ValueError) as error:
        pix_copia_e_cola.validate(payload)
    assert "script" not in str(error.value)
