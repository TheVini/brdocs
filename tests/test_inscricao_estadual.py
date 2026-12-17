"""Testes da inscrição estadual (ADR 0014): a UF é parâmetro obrigatório.

O módulo não cumpre o protocolo ``Document``, então não entra nas listas
genéricas de ``test_documents.py`` e companhia. Os números fixos são os
exemplos dos roteiros de crítica do Sintegra (fictícios):
http://www.sintegra.gov.br/Cad_Estados/cad_SP.html (e MG, RS, BA, SC, GO, PE,
CE, PA, MA, ES, MT, PB, RN, AL, PI, SE, RO, TO, AC, AP e RR), a página do PR em
https://www.fazenda.pr.gov.br/Pagina/calculo-digito-verificador e, para o RJ, o
exemplo do Buscador NCM (sem fonte oficial completa), como o do DF (o roteiro do
Sintegra é só imagem). O resto foi gerado pela
biblioteca (random.Random(2026) e Random(1)).
"""

import random
import time

import pytest
from hypothesis import given
from hypothesis import strategies as st

from pybrdocs import inscricao_estadual as ie
from pybrdocs._utils import MAX_INPUT_LENGTH
from pybrdocs.exceptions import InvalidChecksum, InvalidFormat, InvalidLength

# UF -> (inscrição do exemplo oficial, com máscara; os dígitos)
EXAMPLES = {
    "SP": ("110.042.490.114", "110042490114"),
    "MG": ("062.307.904/0081", "0623079040081"),
    "RJ": ("99.999.99-3", "99999993"),
    "PR": ("123.45678-50", "1234567850"),
    "RS": ("224/3658792", "2243658792"),
    "BA": ("1000003-06", "100000306"),
    "SC": ("251.040.852", "251040852"),
    "GO": ("10.987.654-7", "109876547"),
    "PE": ("0321418-40", "032141840"),
    "CE": ("06000001-5", "060000015"),
    "PA": ("15999999-5", "159999995"),
    "MA": ("120000385", "120000385"),
    "ES": ("99999999-0", "999999990"),
    "MT": ("0013000001-9", "00130000019"),
    # O roteiro do AM não traz exemplo: número gerado (Random(2026)).
    "AM": ("15.881.399-5", "158813995"),
    "PB": ("06000001-5", "060000015"),
    "RN": ("20.0.040.040-0", "2000400400"),
    "AL": ("240000048", "240000048"),
    "PI": ("012345679", "012345679"),
    "DF": ("07.300001.001-09", "0730000100109"),
    # O roteiro do MS não traz exemplo: número gerado (Random(2026)).
    "MS": ("28.588.139-6", "285881396"),
    "SE": ("27123456-3", "271234563"),
    "RO": ("0000000062521-3", "00000000625213"),
    # Formato atual do TO: página da Sefaz-TO (calinse.htm).
    "TO": ("29 022783 6", "290227836"),
    "AC": ("01.004.823/001-12", "0100482300112"),
    "AP": ("030123459", "030123459"),
    "RR": ("24006628-1", "240066281"),
}
# Exemplos oficiais do outro tamanho aceito na UF (BA e PE).
OTHER_SIZE_EXAMPLES = [
    ("BA", "123456-63", "12345663"),  # módulo 10, 8 dígitos
    ("BA", "612345-57", "61234557"),  # módulo 11, 8 dígitos
    ("PE", "18.1.001.0000004-9", "18100100000049"),  # CACEPE, 14 dígitos
    ("PA", "75000002-3", "750000023"),  # 2º exemplo do PA
    ("RN", "20.040.040-1", "200400401"),  # RN, 9 dígitos
    ("RO", "101.62521-3", "101625213"),  # RO antigo, 9 dígitos
    ("TO", "29 01 022783 6", "29010227836"),  # TO antigo, 11 dígitos
    ("RR", "24006153-6", "240061536"),  # 2º exemplo de RR
]
# UFs com a mesma regra de DV (GO só muda o prefixo e duas exceções): um exemplo
# de uma pode valer na outra.
# Coincidências (cerca de 1 em 11 por par): o exemplo de PE (e-Fisco) passa na
# regra comum de 9 dígitos, e estes passam na regra de outra UF de mesmo tamanho.
COINCIDENCES = {
    ("RN", "PR"), ("PI", "RO"), ("SE", "PE"), ("RO", "PE"), ("RR", "RO"),
    ("PE", "AP"),
}  # fmt: skip
# AC e DF usam a mesma conta (o DF não confere prefixo).
# AL e RN (9 dígitos) usam "soma vezes 10, módulo 11", que dá o mesmo DV.
SAME_RULE = {
    "SC", "CE", "GO", "ES", "AM", "PA", "MA", "MS", "PB", "PI", "AL", "RN", "SE",
    "TO",
}  # fmt: skip
UFS = list(EXAMPLES)
NOT_STRINGS = [None, 110042490114, 1.5, b"110042490114", ["110.042.490.114"]]


def test_supported_ufs():
    assert ie.SUPPORTED_UFS == (
        "AC", "AL", "AM", "AP", "BA", "CE", "DF", "ES", "GO", "MA", "MG", "MS",
        "MT", "PA", "PB", "PE", "PI", "PR", "RJ", "RN", "RO", "RR", "RS", "SC",
        "SE", "SP", "TO",
    )  # fmt: skip
    assert len(ie.SUPPORTED_UFS) == 27  # as 26 UFs e o DF
    assert sorted(EXAMPLES) == list(ie.SUPPORTED_UFS)


@pytest.mark.parametrize("uf", UFS)
def test_official_examples_are_valid_and_formatted(uf):
    masked, digits = EXAMPLES[uf]
    assert ie.is_valid(masked, uf=uf)
    assert ie.is_valid(digits, uf=uf)
    assert ie.format(digits, uf=uf) == masked
    assert ie.format(masked, uf=uf) == masked
    assert ie.validate(masked, uf=uf) == digits


@pytest.mark.parametrize(("uf", "masked", "digits"), OTHER_SIZE_EXAMPLES)
def test_official_examples_of_the_other_size(uf, masked, digits):
    assert ie.is_valid(masked, uf=uf)
    assert ie.is_valid(digits, uf=uf)
    assert ie.format(digits, uf=uf) == masked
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
        ("BA", "100000316"),  # 1º DV errado
        ("PE", "032141850"),  # 1º DV errado
        ("BA", "12345673"),  # 1º DV errado, 8 dígitos
    ],
)
def test_first_check_digit_is_checked(uf, broken):
    assert not ie.is_valid(broken, uf=uf)


@pytest.mark.parametrize("uf", UFS)
def test_other_uf_rules_do_not_validate_the_example(uf):
    # Os exemplos só valem na UF deles (pelo menos nestes casos).
    for other in UFS:
        digits = EXAMPLES[uf][1]
        same_rule = {uf, other} <= SAME_RULE or {uf, other} == {"AC", "DF"}
        coincidence = (uf, other) in COINCIDENCES or (uf == "PE" and other in SAME_RULE)
        same_rule = same_rule or coincidence
        if other != uf and not same_rule and len(digits) in ie._MASKS[other]:
            assert ie.is_valid(digits, uf=other) is False


@pytest.mark.parametrize("uf", UFS)
@pytest.mark.parametrize("value", ["", "1", "123", "1" * 14, "abc", "<b>1</b>"])
def test_invalid_values(uf, value):
    assert ie.is_valid(value, uf=uf) is False


@pytest.mark.parametrize("uf", UFS)
@pytest.mark.parametrize("value", NOT_STRINGS)
def test_is_valid_never_raises_for_the_value(uf, value):
    assert ie.is_valid(value, uf=uf) is False


@pytest.mark.parametrize("uf", ["XX", "", "SPP", "ZZ", "São Paulo"])
def test_unsupported_uf_raises_even_in_is_valid(uf):
    with pytest.raises(ValueError, match="UF sem regra suportada"):
        ie.is_valid("110.042.490.114", uf=uf)
    with pytest.raises(
        ValueError, match="AC, AL, AM, AP, BA, CE, DF, ES, GO, MA, MG, MS, MT, PA"
    ):
        ie.format("110042490114", uf=uf)
    with pytest.raises(ValueError):
        ie.validate("110042490114", uf=uf)
    with pytest.raises(ValueError):
        ie.generate(uf=uf)


def test_uf_type_error_names_the_type():
    with pytest.raises(TypeError, match=r"não int$"):
        ie.is_valid("110.042.490.114", uf=11)  # type: ignore[arg-type]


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
    size = next(iter(ie._MASKS[uf]))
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

    def rejects_huge() -> float:
        start = time.perf_counter()
        assert ie.is_valid(huge, uf=uf) is False
        with pytest.raises(ValueError, match="longo demais"):
            ie.format(huge, uf=uf)
        with pytest.raises(ValueError, match="longo demais"):
            ie.validate(huge, uf=uf)
        return time.perf_counter() - start

    # A garantia de "não varrer" é a checagem estrutural acima (only_digits
    # nunca é chamada). O tempo é só uma rede de segurança: usamos o melhor de
    # 5 execuções para que um atraso isolado do runner (visto no Windows do CI,
    # 0,066 s e 0,071 s contra o limite de 0,05 s) não derrube o teste. Varrer
    # 50 milhões de caracteres levaria bem mais que o limite em todas as
    # execuções. Custo: O(1) por chamada, 5 repetições.
    assert min(rejects_huge() for _ in range(5)) < 0.05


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


# --- BA, SC, GO, PE e CE (roteiros do Sintegra; GO também da secretaria) ---


def test_ba_worked_examples():
    # 123456-63 (módulo 10): 2º DV soma 77, resto 7, 10 - 7 = 3; 1º DV soma
    # 104 (com o 3), resto 4, 10 - 4 = 6.
    assert ie._weighted("123456", ie._down_to_two(6)) == 77
    assert ie._weighted("1234563", ie._down_to_two(7)) == 104
    # 612345-57 (módulo 11): somas 92 (resto 4, DV 7) e 127 (resto 6, DV 5).
    assert ie._weighted("612345", ie._down_to_two(6)) == 92
    assert ie._weighted("6123457", ie._down_to_two(7)) == 127
    # 1000003-06 (módulo 10, 9 dígitos): somas 14 (DV 6) e 30 (resto 0, DV 0).
    assert ie._weighted("1000003", ie._down_to_two(7)) == 14
    assert ie._weighted("10000036", ie._down_to_two(8)) == 30
    assert ie._fill_ba("100000300") == "100000306"


@pytest.mark.parametrize(
    ("size", "position"),
    [(8, 0), (9, 1)],  # 8 dígitos: o 1º decide o módulo; 9 dígitos: o 2º
)
@pytest.mark.parametrize("digit", "0123456789")
def test_ba_digit_that_chooses_the_modulus(size, position, digit):
    # Qualquer dígito na posição que escolhe o módulo gera números válidos.
    rng = random.Random(int(digit))
    for _ in range(50):
        raw = "".join(str(rng.randint(0, 9)) for _ in range(size))
        raw = raw[:position] + digit + raw[position + 1 :]
        number = ie._fill_ba(raw)
        assert ie.is_valid(number, uf="BA")
        assert number[position] == digit


def test_ba_remainder_rules():
    # Módulo 10: resto 0 dá DV 0. Módulo 11: resto 0 ou 1 dá DV 0.
    seen = set()
    for n in range(10**6):
        base = f"{n:07d}"
        modulus = 10 if base[1] in "0123458" else 11
        rest = ie._weighted(base, ie._down_to_two(7)) % modulus
        if rest <= (1 if modulus == 11 else 0):
            assert ie._fill_ba(base + "00")[8] == "0"
            seen.add((modulus, rest))
        if len(seen) == 3:
            break
    assert seen == {(10, 0), (11, 0), (11, 1)}


def test_sc_worked_example():
    # 25104085: soma 119, resto 9, 11 - 9 = 2.
    assert ie._weighted("25104085", ie._down_to_two(8)) == 119
    assert ie._last_digit_mod11("251040850") == "251040852"


def test_ce_worked_example():
    # 06000001: soma 50, resto 6, 11 - 6 = 5.
    assert ie._weighted("06000001", ie._down_to_two(8)) == 50


def test_go_worked_example():
    # 10987654: soma 202, resto 4, 11 - 4 = 7.
    assert ie._weighted("10987654", ie._down_to_two(8)) == 202


PREFIXES = {
    "GO": ["10", "11", "15", *map(str, range(20, 30))],
    "PA": ["15", "75", "76", "77", "78", "79"],
    "MA": ["12"],
    "MS": ["28", "50"],
    "RN": ["20"],
    "AL": ["240", "243", "245", "247", "248"],
    "AC": ["01"],
    "AP": ["03"],
    "RR": ["24"],
}


def _with_prefix(uf: str, prefix: str) -> str:
    size = next(iter(ie._MASKS[uf]))
    return ie._FILL[uf]((prefix + "12345678901234")[:size])


@pytest.mark.parametrize(
    ("uf", "prefix"), [(uf, p) for uf, ps in PREFIXES.items() for p in ps]
)
def test_accepted_prefixes(uf, prefix):
    number = _with_prefix(uf, prefix)
    assert ie.is_valid(number, uf=uf)


@pytest.mark.parametrize("uf", PREFIXES)
def test_prefix_table_matches_the_roteiros(uf):
    assert list(ie._PREFIXES[uf]) == PREFIXES[uf]


@pytest.mark.parametrize("uf", PREFIXES)
@pytest.mark.parametrize("prefix", [f"{n:02d}" for n in range(100)])
def test_other_prefixes_are_rejected(uf, prefix):
    if any(p.startswith(prefix) for p in PREFIXES[uf]):
        return
    number = _with_prefix(uf, prefix)
    assert not ie.is_valid(number, uf=uf)
    with pytest.raises(InvalidFormat, match="prefixo que a UF não usa"):
        ie.validate(number, uf=uf)
    assert ie.format(number, uf=uf)  # format não confere o prefixo


def test_go_remainder_one_inside_the_range_gives_one():
    # Roteiro da secretaria: resto 1 entre 10103105 e 10119997 dá DV 1; fora
    # da faixa, DV 0.
    inside = next(
        str(n)
        for n in range(10103105, 10119998)
        if ie._weighted(str(n), ie._down_to_two(8)) % 11 == 1
    )
    outside = next(
        str(n)
        for n in range(10120000, 10200000)
        if ie._weighted(str(n), ie._down_to_two(8)) % 11 == 1
    )
    assert ie.is_valid(inside + "1", uf="GO")
    assert not ie.is_valid(inside + "0", uf="GO")
    assert ie.is_valid(outside + "0", uf="GO")
    assert not ie.is_valid(outside + "1", uf="GO")


@pytest.mark.parametrize("base", ["10103105", "10119997"])
def test_go_range_limits_are_inclusive(base):
    rest = ie._weighted(base, ie._down_to_two(8)) % 11
    expected = "1" if rest == 1 else ie._zero_if_small(rest)
    assert ie._fill_go(base + "0") == base + expected


def test_go_range_upper_limit_with_remainder_one():
    # Força o limite: o último número da faixa com resto 1 dá DV 1, e o
    # primeiro depois dela com resto 1 dá DV 0.
    last = next(
        n
        for n in range(10119997, 10103104, -1)
        if ie._weighted(str(n), ie._down_to_two(8)) % 11 == 1
    )
    assert ie._fill_go(f"{last}0")[8] == "1"
    first = next(
        n
        for n in range(10103105, 10119998)
        if ie._weighted(str(n), ie._down_to_two(8)) % 11 == 1
    )
    assert ie._fill_go(f"{first}0")[8] == "1"
    before = next(
        n
        for n in range(10103104, 10000000, -1)
        if ie._weighted(str(n), ie._down_to_two(8)) % 11 == 1
    )
    assert ie._fill_go(f"{before}0")[8] == "0"


@pytest.mark.parametrize(("dv", "valid"), [("0", True), ("1", True), ("2", False)])
def test_go_11094402_accepts_zero_or_one(dv, valid):
    assert ie.is_valid("11094402" + dv, uf="GO") is valid


def test_pe_worked_examples():
    # e-Fisco 0321418-40: soma 73, resto 7, DV 4; soma 100, resto 1, DV 0.
    assert ie._weighted("0321418", ie._down_to_two(7)) == 73
    assert ie._weighted("03214184", ie._down_to_two(8)) == 100
    # CACEPE 18.1.001.0000004-9: soma 57, resto 2, 11 - 2 = 9.
    assert ie._weighted("1810010000004", ie._PE_OLD) == 57


def test_pe_old_format_subtracts_ten_above_nine():
    # 11 - resto: resto 0 dá 11 (DV 1) e resto 1 dá 10 (DV 0).
    found = {}
    for n in range(10**6):
        base = f"{n:013d}"
        rest = ie._weighted(base, ie._PE_OLD) % 11
        if rest in (0, 1, 2) and rest not in found:
            found[rest] = ie._fill_pe(base + "0")[13]
        if len(found) == 3:
            break
    assert found == {0: "1", 1: "0", 2: "9"}


@pytest.mark.parametrize(
    ("uf", "message"),
    [("BA", "deve ter 8 ou 9 dígitos"), ("PE", "deve ter 9 ou 14 dígitos")],
)
def test_two_sizes_in_the_length_message(uf, message):
    with pytest.raises(InvalidLength, match=message):
        ie.format("1234567890", uf=uf)


@pytest.mark.parametrize(("uf", "size"), [("BA", 9), ("PE", 9)])
def test_generate_uses_the_current_size(uf, size):
    assert len(ie.generate(rng=random.Random(7), uf=uf)) == size


@given(st.integers(0, 2**32), st.sampled_from(sorted(PREFIXES)))
def test_generates_only_accepted_prefixes(seed, uf):
    number = ie.generate(rng=random.Random(seed), uf=uf)
    assert number.startswith(tuple(PREFIXES[uf]))


def _ba_reference(base: str) -> str:
    # Cálculo da BA escrito de outro jeito (laços explícitos), para conferir
    # _fill_ba: base de 6 (IE de 8 dígitos) ou 7 dígitos (IE de 9).
    chooser = base[0] if len(base) == 6 else base[1]
    modulus = 10 if chooser in ("0", "1", "2", "3", "4", "5", "8") else 11

    def dv(digits: str) -> int:
        total = 0
        weight = len(digits) + 1
        for char in digits:
            total += int(char) * weight
            weight -= 1
        rest = total % modulus
        if rest == 0 or (modulus == 11 and rest == 1):
            return 0
        return modulus - rest

    second = dv(base)
    first = dv(base + str(second))
    return f"{base}{first}{second}"


@given(st.text(alphabet="0123456789", min_size=6, max_size=7))
def test_ba_matches_an_independent_calculation(base):
    number = _ba_reference(base)
    assert ie._fill_ba(base + "00") == number
    assert ie.is_valid(number, uf="BA")


def test_remainder_two_gives_nine():
    # Resto 2: 11 - 2 = 9 (só resto 0 ou 1 dá DV 0), em SC, CE e GO.
    base = next(
        f"{n:08d}"
        for n in range(10**5)
        if ie._weighted(f"{n:08d}", ie._down_to_two(8)) % 11 == 2
    )
    assert ie._last_digit_mod11(base + "0")[8] == "9"


def test_generate_can_draw_zeros():
    # Os dígitos sorteados vão de 0 a 9 (em PE, os 7 primeiros são sorteados).
    drawn = {ie.generate(rng=random.Random(seed), uf="PE")[0] for seed in range(200)}
    assert drawn == set("0123456789")


def _mg_reference(base: str) -> str:
    # Cálculo de MG escrito de outro jeito (algarismos dos produtos via str),
    # para conferir _fill_mg: base de 11 dígitos (município, número e ordem).
    spread = base[:3] + "0" + base[3:]
    products = "".join(str(int(c) * (2 if i % 2 else 1)) for i, c in enumerate(spread))
    total = sum(int(c) for c in products)
    first = (10 - total % 10) % 10
    head = base + str(first)
    weights = [3, 2, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2]
    rest = sum(int(c) * w for c, w in zip(head, weights, strict=True)) % 11
    return head + str(0 if rest < 2 else 11 - rest)


@given(st.text(alphabet="0123456789", min_size=11, max_size=11))
def test_mg_matches_an_independent_calculation(base):
    number = _mg_reference(base)
    assert ie._fill_mg(base + "00") == number
    assert ie.is_valid(number, uf="MG")


def test_pa_worked_examples():
    # 15999999: soma 292, resto 6, DV 5. 75000002: soma 107, resto 8, DV 3.
    assert ie._weighted("15999999", ie._down_to_two(8)) == 292
    assert ie._weighted("75000002", ie._down_to_two(8)) == 107


def test_ma_worked_example():
    # 12000038: soma 50, resto 6, DV 5.
    assert ie._weighted("12000038", ie._down_to_two(8)) == 50


def test_es_worked_example():
    # 99999999: soma 396, resto 0, DV 0.
    assert ie._weighted("99999999", ie._down_to_two(8)) == 396


def test_mt_worked_example():
    # 0013000001: soma 35, resto 2, DV 9.
    assert ie._weighted("0013000001", ie._MT) == 35
    assert ie._fill_mt("00130000010") == "00130000019"


def test_mt_remainder_rules():
    found = {}
    for n in range(10**6):
        base = f"{n:010d}"
        rest = ie._weighted(base, ie._MT) % 11
        if rest in (0, 1, 2) and rest not in found:
            found[rest] = ie._fill_mt(base + "0")[10]
        if len(found) == 3:
            break
    assert found == {0: "0", 1: "0", 2: "9"}


def test_am_example_is_reproducible():
    assert ie.generate(rng=random.Random(2026), uf="AM") == "158813995"


@pytest.mark.parametrize("third", "0123456789")
def test_al_third_digit_is_the_company_type(third):
    # 0 normal, 3 produtor rural, 5 substituta, 7 e 8 microempresa.
    number = _with_prefix("AL", "24" + third)
    assert ie.is_valid(number, uf="AL") is (third in "03578")


def test_al_and_rn_worked_examples():
    # AL 24000004: soma 58, 580 % 11 = 8. RN 20040040: soma 54, 540 % 11 = 1;
    # RN 200040040: soma 56, 560 % 11 = 10, DV 0.
    assert ie._weighted("24000004", ie._down_to_two(8)) == 58
    assert ie._weighted("20040040", ie._down_to_two(8)) == 54
    assert ie._weighted("200040040", ie._down_to_two(9)) == 56
    assert ie._fill_times_ten("2000400400") == "2000400400"


@given(st.text(alphabet="0123456789", min_size=8, max_size=8))
def test_times_ten_equals_the_common_rule(base):
    # (soma * 10) % 11 é o mesmo que 11 - resto (ou 0 para resto 0 ou 1).
    assert ie._fill_times_ten(base + "0") == ie._last_digit_mod11(base + "0")


def test_times_ten_remainder_ten_gives_zero():
    base = next(
        f"{n:09d}"
        for n in range(10**5)
        if ie._weighted(f"{n:09d}", ie._down_to_two(9)) * 10 % 11 == 10
    )
    assert ie._fill_times_ten(base + "5")[9] == "0"


def test_df_worked_example():
    # 07300001001: soma 34, resto 1, DV 0; soma 46, resto 2, DV 9 (Buscador NCM).
    assert ie._weighted("07300001001", ie._DF_FIRST) == 34
    assert ie._weighted("073000010010", ie._DF_SECOND) == 46
    assert ie._fill_df("0730000100100") == "0730000100109"


def test_df_first_check_digit_is_checked():
    assert not ie.is_valid("0730000100119", uf="DF")


def test_pi_worked_example():
    # 01234567: soma 112, resto 2, DV 9.
    assert ie._weighted("01234567", ie._down_to_two(8)) == 112


def test_ms_example_is_reproducible():
    assert ie.generate(rng=random.Random(2026), uf="MS") == "285881396"


def test_se_worked_example():
    # 27123456: soma 151, resto 8, DV 3.
    assert ie._weighted("27123456", ie._down_to_two(8)) == 151


def test_ro_worked_examples():
    # Antigo 101.62521-3: só 62521, pesos 6 a 2, soma 74, resto 8, DV 3. O
    # novo 0000000062521-3 dá a mesma soma.
    assert ie._weighted("62521", ie._down_to_two(5)) == 74
    assert ie._weighted("0000000062521", ie._RO_NEW) == 74


def test_ro_old_format_ignores_the_city():
    assert ie.is_valid("999.62521-3", uf="RO")


def test_ro_subtracts_ten_above_nine():
    # 11 - resto: resto 0 dá 11 (DV 1), resto 1 dá 10 (DV 0).
    found = {}
    for n in range(10**5):
        base = f"{n:013d}"
        rest = ie._weighted(base, ie._RO_NEW) % 11
        if rest in (0, 1, 2) and rest not in found:
            found[rest] = ie._fill_ro(base + "0")[13]
        if len(found) == 3:
            break
    assert found == {0: "1", 1: "0", 2: "9"}
    old = {}
    for n in range(10**5):
        company = f"{n:05d}"
        rest = ie._weighted(company, ie._down_to_two(5)) % 11
        if rest in (0, 1) and rest not in old:
            old[rest] = ie._fill_ro("101" + company + "0")[8]
    assert old == {0: "1", 1: "0"}


@pytest.mark.parametrize("kind", [f"{n:02d}" for n in range(100)])
def test_to_old_format_company_type(kind):
    # 01, 02, 03 e 99 (Sintegra e Sefaz-TO); os dois não entram no cálculo.
    number = "29" + kind + "0227836"
    assert ie.is_valid(number, uf="TO") is (kind in ("01", "02", "03", "99"))


def test_to_old_type_is_an_invalid_format():
    with pytest.raises(InvalidFormat, match="prefixo"):
        ie.validate("29 04 022783 6", uf="TO")


def test_to_old_check_digit_is_checked():
    assert not ie.is_valid("29010227837", uf="TO")
    assert ie._fill_to("29010227830") == "29010227836"


def test_ac_worked_example():
    # 01004823001: soma 120, resto 10, DV 1; soma 141, resto 9, DV 2.
    assert ie._weighted("01004823001", ie._DF_FIRST) == 120
    assert ie._weighted("010048230011", ie._DF_SECOND) == 141


def test_ap_worked_example():
    # 03012345: p = 5, soma 5 + 74 = 79, resto 2, DV 9.
    assert ie._weighted("03012345", ie._down_to_two(8)) == 74


@pytest.mark.parametrize(
    ("first", "last", "extra", "d"),
    [
        (3000000, 3017000, 5, "0"),
        (3017001, 3019022, 9, "1"),
        (3019023, 3099999, 0, "0"),
    ],
)
def test_ap_ranges(first, last, extra, d):
    # Confere p (somado à soma) e d (DV quando 11 - resto dá 11) nas pontas de
    # cada faixa e no primeiro número da faixa com resto 0.
    def expected(base: str) -> str:
        dv = 11 - (extra + ie._weighted(base, ie._down_to_two(8))) % 11
        return {10: "0", 11: d}.get(dv, str(dv))

    for n in (first, last):
        base = f"{n:08d}"
        assert ie._fill_ap(base + "0") == base + expected(base)
    zero = next(
        f"{n:08d}"
        for n in range(first, last + 1)
        if (extra + ie._weighted(f"{n:08d}", ie._down_to_two(8))) % 11 == 0
    )
    assert ie._fill_ap(zero + "0")[8] == d
    one = next(
        f"{n:08d}"
        for n in range(first, last + 1)
        if (extra + ie._weighted(f"{n:08d}", ie._down_to_two(8))) % 11 == 1
    )
    assert ie._fill_ap(one + "5")[8] == "0"


def test_rr_worked_example():
    # 24006153: pesos 1 a 8, soma 105, 105 % 9 = 6.
    assert ie._weighted("24006153", tuple(range(1, 9))) == 105
    assert ie._fill_rr("240061530") == "240061536"


def test_rr_check_digit_can_be_eight_but_not_nine():
    # Módulo 9: o DV vai de 0 a 8.
    seen = {ie.generate(rng=random.Random(seed), uf="RR")[8] for seed in range(300)}
    assert seen == set("012345678")
