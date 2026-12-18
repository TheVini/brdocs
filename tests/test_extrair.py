"""Testes de pybrdocs.extrair (ADR 0034). Só números gerados com semente fixa."""

import random

import pytest
from hypothesis import given
from hypothesis import strategies as st

from pybrdocs import cnpj, cpf, extrair
from pybrdocs.exceptions import InvalidLength
from pybrdocs.extrair import MAX_TEXT_LENGTH, Match

# Exemplo oficial da Receita (CNPJ alfanumérico) e CPF gerado com Random(2026).
CNPJ_ALNUM = "12.ABC.345/01DE-35"
CPF = "158.813.998-03"
CEP = "01001-000"


def kinds(text: str) -> list[tuple[str, str]]:
    return [(m.kind, m.value) for m in extrair.find(text)]


def test_finds_all_three_with_positions():
    text = f"CPF {CPF}, CNPJ {CNPJ_ALNUM} e CEP {CEP}."
    result = extrair.find(text)
    assert [m.kind for m in result] == ["cpf", "cnpj", "cep"]
    assert all(text[m.start : m.end] == m.value for m in result)
    assert result[0] == Match("cpf", CPF, 4, 18)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        (CPF, [("cpf", CPF)]),
        ("15881399803", [("cpf", "15881399803")]),
        ("(" + CPF + ")", [("cpf", CPF)]),
        (CPF + ".", [("cpf", CPF)]),  # ponto final da frase
        (CPF + ", outro", [("cpf", CPF)]),
        ("12ABC34501DE35", [("cnpj", "12ABC34501DE35")]),
        ("88.447.294/0557-13", [("cnpj", "88.447.294/0557-13")]),
        (CEP, [("cep", CEP)]),
        (f"{CPF}\n{CPF}", [("cpf", CPF), ("cpf", CPF)]),  # repetido: cada ocorrência
    ],
)
def test_valid_documents_are_found(text, expected):
    assert kinds(text) == expected


@pytest.mark.parametrize(
    "text",
    [
        "158.813.998-04",  # DV errado
        "15881399804",
        "11111111111",  # sequência repetida
        "12ABC34501DE36",  # DV errado no CNPJ
        "12abc34501de35",  # CNPJ sem pontuação só em maiúsculas
        "01001000",  # CEP sem hífen não conta (colide com outros números)
        "00000-000",  # CEP inválido
        "",
        "sem documento nenhum",
    ],
)
def test_invalid_or_ambiguous_candidates_are_ignored(text):
    assert extrair.find(text) == ()


@pytest.mark.parametrize(
    "text",
    [
        "1" + CPF,  # dígito colado antes
        CPF + "1",  # dígito colado depois
        "A" + CPF,  # letra colada
        "1.158.813.998-03",  # parte de uma sequência maior ligada por ponto
        "158.813.998-03-1",
        "158.813.998-03/1",
        "9" + "15881399803",  # 12 dígitos
        "158813998031",
        "123" + CNPJ_ALNUM,
        "1" + CEP,
        CEP + "1",
        "91234-5678",  # telefone: 91234-567 seguido de dígito
    ],
)
def test_candidates_glued_to_other_characters_are_ignored(text):
    assert extrair.find(text) == ()


def test_cnpj_does_not_hide_a_cpf_inside_it():
    # Um CNPJ numérico de 14 dígitos não deixa achar um CPF de 11 dentro dele.
    value = cnpj.generate(rng=random.Random(1), masked=False)
    assert kinds(value) == [("cnpj", value)]


def test_results_are_sorted_by_position():
    text = f"{CEP} {CPF} {CNPJ_ALNUM} {CEP}"
    starts = [m.start for m in extrair.find(text)]
    assert starts == sorted(starts)
    assert len(starts) == 4


def test_unicode_digits_and_accents_are_not_documents():
    assert extrair.find("١٥٨.٨١٣.٩٩٨-٠٣") == ()
    assert kinds(f"número:{CPF}áéí") == [("cpf", CPF)]


def test_text_at_the_limit_is_accepted_and_above_is_rejected():
    assert extrair.find("x" * MAX_TEXT_LENGTH) == ()
    with pytest.raises(InvalidLength) as error:
        extrair.find("x" * (MAX_TEXT_LENGTH + 1))
    assert "x" * 10 not in str(error.value)
    assert str(MAX_TEXT_LENGTH) in str(error.value)


@pytest.mark.parametrize("value", [None, 123, b"abc", ["a"]])
def test_non_str_raises_type_error(value):
    with pytest.raises(TypeError, match="Texto deve ser informado como str"):
        extrair.find(value)  # type: ignore[arg-type]


def test_hostile_text_is_linear_and_fast():
    # Muitos quase-candidatos seguidos: sem retrocesso, o custo é linear.
    text = ("1" * 10 + " ") * 70_000 + ("12.ABC.345/01D" + " ") * 10_000
    assert len(text) <= MAX_TEXT_LENGTH
    assert extrair.find(text) == ()


@given(
    st.integers(min_value=0, max_value=2**32),
    st.text(alphabet=" ,;:\n\t()", max_size=3),
)
def test_every_generated_document_is_found_between_separators(seed, sep):
    rng = random.Random(seed)
    cpf_value = cpf.generate(rng=rng, masked=bool(seed % 2))
    cnpj_value = cnpj.generate(rng=rng, masked=bool(seed % 3))
    text = f"x{sep} {cpf_value} {sep} {cnpj_value} {sep}y"
    assert kinds(text) == [("cpf", cpf_value), ("cnpj", cnpj_value)]


@given(st.text(max_size=300))
def test_every_match_is_valid_and_points_into_the_text(text):
    for m in extrair.find(text):
        assert text[m.start : m.end] == m.value
        assert {"cpf": cpf.is_valid, "cnpj": cnpj.is_valid}.get(
            m.kind, lambda v: len(v) == 9
        )(m.value)
