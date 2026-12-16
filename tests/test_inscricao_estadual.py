"""Testes da inscrição estadual (ADR 0014): a UF é parâmetro obrigatório.

O módulo não cumpre o protocolo ``Document``, então não entra nas listas
genéricas de ``test_documents.py`` e companhia. Os números fixos são os
exemplos dos roteiros de crítica do Sintegra (fictícios):
http://www.sintegra.gov.br/Cad_Estados/cad_SP.html (e MG, RS), a página do PR em
https://www.fazenda.pr.gov.br/Pagina/calculo-digito-verificador e, para o RJ, o
exemplo do Buscador NCM (sem fonte oficial completa). O resto foi gerado pela
biblioteca (random.Random(2026) e Random(1)).
"""

import random
import time

import pytest
from hypothesis import given
from hypothesis import strategies as st

from brdocs import inscricao_estadual as ie
from brdocs._utils import MAX_INPUT_LENGTH
from brdocs.exceptions import InvalidChecksum, InvalidFormat, InvalidLength

# UF -> (inscrição do exemplo oficial, com máscara; os dígitos)
EXAMPLES = {
    "SP": ("110.042.490.114", "110042490114"),
    "MG": ("062.307.904/0081", "0623079040081"),
    "RJ": ("99.999.99-3", "99999993"),
    "PR": ("123.45678-50", "1234567850"),
    "RS": ("224/3658792", "2243658792"),
}
UFS = list(EXAMPLES)
NOT_STRINGS = [None, 110042490114, 1.5, b"110042490114", ["110.042.490.114"]]


def test_supported_ufs():
    assert ie.SUPPORTED_UFS == ("MG", "PR", "RJ", "RS", "SP")
    assert sorted(EXAMPLES) == list(ie.SUPPORTED_UFS)


@pytest.mark.parametrize("uf", UFS)
def test_official_examples_are_valid_and_formatted(uf):
    masked, digits = EXAMPLES[uf]
    assert ie.is_valid(masked, uf=uf)
    assert ie.is_valid(digits, uf=uf)
    assert ie.format(digits, uf=uf) == masked
    assert ie.format(masked, uf=uf) == masked
    assert ie.validate(masked, uf=uf) == digits


@pytest.mark.parametrize("uf", ["sp", " SP ", "Sp"])
def test_uf_case_and_spaces_are_ignored(uf):
    assert ie.is_valid("110.042.490.114", uf=uf)


@pytest.mark.parametrize("uf", UFS)
def test_wrong_check_digit_is_invalid(uf):
    digits = EXAMPLES[uf][1]
    # A última posição é DV em todas as UFs.
    broken = digits[:-1] + str((int(digits[-1]) + 1) % 10)
    assert not ie.is_valid(broken, uf=uf)
    with pytest.raises(InvalidChecksum, match="dígito verificador incorreto"):
        ie.validate(broken, uf=uf)


@pytest.mark.parametrize(
    ("uf", "broken"),
    [
        ("SP", "110042491114"),  # 1º DV (9º dígito) errado
        ("MG", "0623079040091"),  # 1º DV errado
        ("PR", "1234567860"),  # 1º DV errado
    ],
)
def test_first_check_digit_is_checked(uf, broken):
    assert not ie.is_valid(broken, uf=uf)


@pytest.mark.parametrize("uf", UFS)
def test_other_uf_rules_do_not_validate_the_example(uf):
    # Os exemplos só valem na UF deles (pelo menos nestes casos).
    for other in UFS:
        digits = EXAMPLES[uf][1]
        if other != uf and len(digits) == len(EXAMPLES[other][1]):
            assert ie.is_valid(digits, uf=other) is False


@pytest.mark.parametrize("uf", UFS)
@pytest.mark.parametrize("value", ["", "1", "123", "1" * 14, "abc", "<b>1</b>"])
def test_invalid_values(uf, value):
    assert ie.is_valid(value, uf=uf) is False


@pytest.mark.parametrize("uf", UFS)
@pytest.mark.parametrize("value", NOT_STRINGS)
def test_is_valid_never_raises_for_the_value(uf, value):
    assert ie.is_valid(value, uf=uf) is False


@pytest.mark.parametrize("uf", ["BA", "", "SPP", "ZZ", "São Paulo"])
def test_unsupported_uf_raises_even_in_is_valid(uf):
    with pytest.raises(ValueError, match="UF sem regra suportada"):
        ie.is_valid("110.042.490.114", uf=uf)
    with pytest.raises(ValueError, match="MG, PR, RJ, RS, SP"):
        ie.format("110042490114", uf=uf)
    with pytest.raises(ValueError):
        ie.validate("110042490114", uf=uf)
    with pytest.raises(ValueError):
        ie.generate(uf=uf)


@pytest.mark.parametrize("uf", [None, 11, b"SP", ["SP"]])
def test_uf_that_is_not_a_str_raises_type_error(uf):
    with pytest.raises(TypeError, match="uf deve ser informado como str"):
        ie.is_valid("110.042.490.114", uf=uf)  # type: ignore[arg-type]


def test_uf_is_keyword_only_and_required():
    with pytest.raises(TypeError):
        ie.is_valid("110.042.490.114", "SP")  # type: ignore[misc]
    with pytest.raises(TypeError):
        ie.is_valid("110.042.490.114")  # type: ignore[call-arg]
    with pytest.raises(TypeError):
        ie.generate()  # type: ignore[call-arg]


def test_sp_worked_example():
    # 11004249 + 0 + 11 + 4. 1º DV: soma 164, 164 % 11 = 10, algarismo mais à
    # direita: 0. 2º DV: soma 125, 125 % 11 = 4.
    assert ie._weighted("11004249", ie._SP_FIRST) == 164
    assert ie._weighted("11004249011", ie._SP_SECOND) == 125
    assert ie._fill_sp("110042490110") == "110042490114"


def test_mg_worked_example():
    # 062 0 307904 00: soma dos algarismos dos produtos 32, 40 - 32 = 8. 2º DV:
    # soma 219, 219 % 11 = 10, 11 - 10 = 1.
    assert ie._fill_mg("0623079040000") == "0623079040081"
    assert ie._weighted("062307904008", (3, 2, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2)) == 219


def test_mg_first_check_digit_zero_when_the_sum_is_a_multiple_of_ten():
    # Sem texto no roteiro: o DV é 0 e não 10.
    base = next(
        f"{n:011d}" for n in range(10_000) if ie._fill_mg(f"{n:011d}00")[11] == "0"
    )
    number = ie._fill_mg(base + "00")
    assert number[11] == "0"
    assert ie.is_valid(number, uf="MG")


def test_pr_worked_example():
    # 12345678: soma 138, 138 % 11 = 6, 11 - 6 = 5. 2º DV: soma 166, resto 1:
    # DV 0 (regra do resto 0 ou 1).
    assert ie._weighted("12345678", ie._PR_FIRST) == 138
    assert ie._weighted("123456785", ie._PR_SECOND) == 166
    assert ie._fill_pr("1234567800") == "1234567850"


def test_rs_worked_example():
    # 224365879: soma 207, 207 % 11 = 9, 11 - 9 = 2.
    assert ie._weighted("224365879", ie._RS) == 207
    assert ie._fill_rs("2243658790") == "2243658792"


def test_rs_difference_ten_or_eleven_gives_zero():
    # Resto 0 (diferença 11) e resto 1 (diferença 10): DV 0.
    found = {}
    for n in range(10**5):
        base = f"{n:09d}"
        rest = ie._weighted(base, ie._RS) % 11
        if rest in (0, 1) and rest not in found:
            found[rest] = ie._fill_rs(base + "0")[9]
        if len(found) == 2:
            break
    assert found == {0: "0", 1: "0"}


def test_rj_worked_example():
    # 9999999 com pesos 2 7 6 5 4 3 2: soma 261, 261 % 11 = 8, 11 - 8 = 3.
    assert ie._weighted("9999999", ie._RJ) == 261
    assert ie._fill_rj("99999990") == "99999993"


@pytest.mark.parametrize("uf", ["RJ", "PR"])
def test_remainder_zero_or_one_gives_zero(uf):
    # Resto 0 ou 1: DV 0 (roteiros do RJ e do PR). Os restos 0 e 1 são
    # forçados com bases que os produzem.
    fill = {"RJ": ie._fill_rj, "PR": ie._fill_pr}[uf]
    size = ie._LENGTH[uf]
    seen = set()
    for n in range(1, 100_000):
        digits = f"{n:0{size}d}"
        if uf == "RJ":
            rest = ie._weighted(digits[:7], ie._RJ) % 11
            dv = fill(digits)[7]
        else:
            rest = ie._weighted(digits[:8], ie._PR_FIRST) % 11
            dv = fill(digits)[8]
        if rest <= 1:
            assert dv == "0"
            seen.add(rest)
        if seen == {0, 1}:
            break
    assert seen == {0, 1}


def test_sp_remainder_ten_becomes_zero():
    # 164 % 11 = 10: o "algarismo mais à direita" do resto 10 é 0.
    assert ie._fill_sp("110042490110")[8] == "0"


def test_format_does_not_check_digits():
    assert ie.format("110042490115", uf="SP") == "110.042.490.115"


@pytest.mark.parametrize("uf", UFS)
def test_format_wrong_length(uf):
    with pytest.raises(InvalidLength, match=f"Inscrição estadual de {uf} deve ter"):
        ie.format("123", uf=uf)
    with pytest.raises(InvalidLength):
        ie.validate("1" * 20, uf=uf)


def test_format_error_does_not_leak_value():
    with pytest.raises(ValueError) as exc:
        ie.format("12345678901", uf="SP")
    assert "12345678901" not in str(exc.value)


def test_format_type_error():
    with pytest.raises(
        TypeError, match=r"^Inscrição estadual deve ser informado como str, não int$"
    ):
        ie.format(110042490114, uf="SP")  # type: ignore[arg-type]


@pytest.mark.parametrize("uf", UFS)
def test_generate_is_valid_and_reproducible(uf):
    first = ie.generate(rng=random.Random(2026), uf=uf)
    assert first == ie.generate(rng=random.Random(2026), uf=uf)
    assert ie.is_valid(first, uf=uf)
    masked = ie.generate(masked=True, rng=random.Random(1), uf=uf)
    assert ie.is_valid(masked, uf=uf)
    assert ie.format(masked, uf=uf) == masked


@given(st.integers(0, 2**32), st.booleans(), st.sampled_from(UFS))
def test_generated_numbers_validate(seed, masked, uf):
    value = ie.generate(masked=masked, rng=random.Random(seed), uf=uf)
    assert ie.is_valid(value, uf=uf)
    assert ie.validate(value, uf=uf) == "".join(c for c in value if c.isdigit())


@given(st.integers(0, 2**32), st.sampled_from(UFS), st.integers(1, 9))
def test_changing_the_last_digit_invalidates(seed, uf, delta):
    value = ie.generate(rng=random.Random(seed), uf=uf)
    broken = value[:-1] + str((int(value[-1]) + delta) % 10)
    assert not ie.is_valid(broken, uf=uf)


@given(st.text(max_size=80), st.sampled_from(UFS))
def test_is_valid_never_raises_on_any_text(text, uf):
    assert ie.is_valid(text, uf=uf) in (True, False)


@given(st.text(alphabet="0123456789 .-/\tabcz<>٣", max_size=70), st.sampled_from(UFS))
def test_validate_agrees_with_is_valid(text, uf):
    try:
        ie.validate(text, uf=uf)
    except (InvalidFormat, InvalidLength, InvalidChecksum):
        assert not ie.is_valid(text, uf=uf)
    else:
        assert ie.is_valid(text, uf=uf)


# Segurança (ADR 0008), no mesmo espírito de tests/test_security.py.
@pytest.mark.parametrize("uf", UFS)
@pytest.mark.parametrize(
    "wrapper", ["<b>{}</b>", "{}\n", "{}\x00", "'; DROP TABLE x; -- {}", "IE: {}"]
)
def test_rejects_valid_number_wrapped_in_other_characters(uf, wrapper):
    value = wrapper.format(EXAMPLES[uf][0])
    assert ie.is_valid(value, uf=uf) is False
    with pytest.raises(InvalidFormat, match="caracteres não permitidos"):
        ie.format(value, uf=uf)


@pytest.mark.parametrize("uf", UFS)
def test_length_limit(uf):
    padded = EXAMPLES[uf][0].center(MAX_INPUT_LENGTH)
    assert ie.is_valid(padded, uf=uf)
    assert ie.is_valid(padded + " ", uf=uf) is False
    with pytest.raises(InvalidLength, match="longo demais"):
        ie.format(padded + " ", uf=uf)


@pytest.mark.parametrize("uf", UFS)
def test_huge_input_is_rejected_fast_and_without_scanning(uf, monkeypatch):
    def boom(*_args: object, **_kwargs: object) -> str:
        raise AssertionError("a entrada grande foi varrida antes de ser recusada")

    monkeypatch.setattr(ie, "only_digits", boom)
    huge = "1" * 50_000_000
    start = time.perf_counter()
    assert ie.is_valid(huge, uf=uf) is False
    with pytest.raises(ValueError, match="longo demais"):
        ie.format(huge, uf=uf)
    with pytest.raises(ValueError, match="longo demais"):
        ie.validate(huge, uf=uf)
    assert time.perf_counter() - start < 0.05


def _sp_reference(digits10: str) -> str:
    # Cálculo escrito de outro jeito (laço com pesos explícitos), só para
    # conferir _fill_sp em bases com todos os dígitos diferentes de zero.
    w1 = [1, 3, 4, 5, 6, 7, 8, 10]
    s1 = sum(int(digits10[i]) * w1[i] for i in range(8))
    dv1 = str(s1 % 11)[-1]
    eleven = digits10[:8] + dv1 + digits10[8:10]
    w2 = [3, 2, 10, 9, 8, 7, 6, 5, 4, 3, 2]
    s2 = sum(int(eleven[i]) * w2[i] for i in range(11))
    return eleven + str(s2 % 11)[-1]


@given(st.text(alphabet="0123456789", min_size=10, max_size=10))
def test_sp_matches_an_independent_calculation(base):
    number = _sp_reference(base)
    assert ie.is_valid(number, uf="SP")
    assert ie._fill_sp(base[:8] + "0" + base[8:] + "0") == number


def test_rs_difference_nine_is_kept():
    # Resto 2: 11 - 2 = 9, que é DV (só 10 e 11 viram 0).
    base = next(
        f"{n:09d}" for n in range(10**5) if ie._weighted(f"{n:09d}", ie._RS) % 11 == 2
    )
    assert ie._fill_rs(base + "0")[9] == "9"
