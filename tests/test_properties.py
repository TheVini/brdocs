"""Testes de propriedade com hypothesis.

Em vez de poucos exemplos fixos, o hypothesis gera milhares de entradas e
procura uma que quebre a propriedade.
"""

import random
import uuid
from datetime import date, timedelta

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
    pis,
    pix_aleatoria,
    placa,
    renavam,
    titulo_eleitor,
)

seeds = st.integers(min_value=0, max_value=2**32)


@given(seeds, st.booleans())
def test_generated_cpf_is_valid(seed, masked):
    value = cpf.generate(masked=masked, rng=random.Random(seed))
    assert cpf.is_valid(value)


@given(seeds, st.booleans())
def test_generated_pis_is_valid(seed, masked):
    value = pis.generate(masked=masked, rng=random.Random(seed))
    assert pis.is_valid(value)


@given(seeds, st.integers(min_value=0, max_value=10), st.integers(1, 9))
def test_changing_a_pis_digit_only_collides_when_both_rests_give_digit_zero(
    seed, position, delta
):
    # Trocar o DV sempre invalida. Trocar um dígito da base muda o resto da
    # soma ponderada (os pesos vão de 2 a 9 e a troca de 1 a 9, e 11 é primo,
    # então o produto nunca é múltiplo de 11). O DV só continua igual quando o
    # resto antigo e o novo são ambos 0 ou 1 (os dois dão DV 0).
    value = pis.generate(rng=random.Random(seed))
    changed = (int(value[position]) + delta) % 10
    broken = value[:position] + str(changed) + value[position + 1 :]

    def rest(number: str) -> int:
        weights = (3, 2, 9, 8, 7, 6, 5, 4, 3, 2)
        return sum(int(d) * w for d, w in zip(number[:10], weights, strict=True)) % 11

    if position == 10:
        assert not pis.is_valid(broken)
    elif pis.is_valid(broken):
        assert rest(value) < 2
        assert rest(broken) < 2


@given(seeds, st.booleans(), st.booleans())
def test_generated_placa_is_valid_in_the_requested_format(seed, masked, mercosul):
    value = placa.generate(masked=masked, rng=random.Random(seed), mercosul=mercosul)
    assert placa.is_valid(value)
    # Antiga: 5º caractere é número; Mercosul: letra (Res. Contran 969/2022).
    assert placa.validate(value)[4].isdigit() is not mercosul
    assert ("-" in value) is (masked and not mercosul)


@given(seeds)
def test_placa_conversion_round_trip(seed):
    # Anexo II: a conversão troca um algarismo por uma letra de A a J, então
    # voltar para o padrão antigo devolve a placa original.
    old = placa.generate(rng=random.Random(seed), mercosul=False)
    new = placa.to_mercosul(old)
    assert placa.is_valid(new)
    assert new[4] in "ABCDEFGHIJ"
    assert new[:4] + new[5:] == old[:4] + old[5:]
    assert placa.to_old(new) == old
    assert placa.to_mercosul(new) == new  # idempotente
    assert placa.to_old(old) == old


@given(seeds, st.booleans())
def test_placa_format_and_validate_round_trip(seed, mercosul):
    value = placa.generate(rng=random.Random(seed), mercosul=mercosul)
    assert placa.validate(placa.format(value)) == value
    assert placa.format(value.lower()) == placa.format(value)


@given(seeds, st.booleans())
def test_generated_renavam_is_valid(seed, masked):
    value = renavam.generate(masked=masked, rng=random.Random(seed))
    assert renavam.is_valid(value)
    assert renavam.format(value) == value


@given(seeds, st.integers(min_value=0, max_value=10), st.integers(1, 9))
def test_changing_one_renavam_digit_only_collides_when_both_rests_give_zero(
    seed, position, delta
):
    # Mesmo raciocínio do PIS: os pesos vão de 2 a 9 e 11 é primo, então trocar
    # um dígito da base sempre muda o resto; o DV só fica igual quando o resto
    # antigo e o novo são 0 ou 1 (os dois dão DV 0).
    value = renavam.generate(rng=random.Random(seed))
    changed = (int(value[position]) + delta) % 10
    broken = value[:position] + str(changed) + value[position + 1 :]

    def rest(number: str) -> int:
        weights = (3, 2, 9, 8, 7, 6, 5, 4, 3, 2)
        return sum(int(d) * w for d, w in zip(number[:10], weights, strict=True)) % 11

    if position == 10:
        assert not renavam.is_valid(broken)
    elif renavam.is_valid(broken):
        assert rest(value) < 2
        assert rest(broken) < 2


@given(st.integers(min_value=1, max_value=10**9 - 1))
def test_leading_zeros_do_not_change_the_renavam_check_digit(base9):
    # Códigos antigos, de 9 dígitos, viram 11 com zeros à esquerda: os pesos
    # dos zeros multiplicam 0, então o DV calculado é o mesmo.
    base = f"{base9:08d}"[-8:]
    old = base + renavam._check_digit(base.zfill(10))
    assert renavam.is_valid(old.zfill(11)) or len(set(old.zfill(11))) == 1


def _mod10_reference(digits: str) -> int:
    # Implementação independente do módulo 10: pesos 2 e 1 aplicados da
    # direita para a esquerda, somando os algarismos de cada produto.
    weights = [2 if i % 2 == 0 else 1 for i in range(len(digits))][::-1]
    total = sum(
        sum(map(int, str(int(d) * w))) for d, w in zip(digits, weights, strict=True)
    )
    return (10 - total % 10) % 10


def _mod11_reference(digits: str) -> int:
    weights = [2, 3, 4, 5, 6, 7, 8, 9]
    total = sum(int(d) * weights[i % 8] for i, d in enumerate(reversed(digits)))
    result = 11 - total % 11
    return result if 1 < result < 10 else 1


@st.composite
def boleto_barcodes(draw):
    bank = draw(st.integers(0, 799))
    currency = draw(st.integers(0, 9))
    rest = draw(st.text(alphabet="0123456789", min_size=39, max_size=39))
    head = f"{bank:03d}{currency}"
    dv = _mod11_reference(head + rest)
    return f"{head}{dv}{rest}"


def _linha_from_barcode(barcode: str) -> str:
    field1 = barcode[0:4] + barcode[19:24]
    field2 = barcode[24:34]
    field3 = barcode[34:44]
    return (
        field1
        + str(_mod10_reference(field1))
        + field2
        + str(_mod10_reference(field2))
        + field3
        + str(_mod10_reference(field3))
        + barcode[4]
        + barcode[5:19]
    )


def _collection_mod11_reference(digits: str) -> int:
    # Implementação independente da do módulo: pesos 2 a 9 da direita para a
    # esquerda; resto 0 e 1 dão DV 0, resto 10 dá DV 1 (Febraban, seção 09).
    weights = [2, 3, 4, 5, 6, 7, 8, 9]
    total = sum(int(d) * weights[i % 8] for i, d in enumerate(reversed(digits)))
    rest = total % 11
    return 0 if rest in (0, 1) else 1 if rest == 10 else 11 - rest


@st.composite
def collection_barcodes(draw, value_ids="6789"):
    segment = draw(st.sampled_from("12345679"))
    value_id = draw(st.sampled_from(value_ids))
    rest = draw(st.text(alphabet="0123456789", min_size=40, max_size=40))
    head = f"8{segment}{value_id}"
    mod = _mod10_reference if value_id in "67" else _collection_mod11_reference
    return f"{head}{mod(head + rest)}{rest}"


def _collection_linha(barcode: str) -> str:
    mod = _mod10_reference if barcode[2] in "67" else _collection_mod11_reference
    blocks = [barcode[i : i + 11] for i in range(0, 44, 11)]
    return "".join(b + str(mod(b)) for b in blocks)


@given(collection_barcodes())
def test_collection_barcode_and_linha_are_valid(barcode):
    assert boleto_arrecadacao.is_valid(barcode)
    linha = _collection_linha(barcode)
    assert boleto_arrecadacao.is_valid(linha)
    assert boleto_arrecadacao.validate(boleto_arrecadacao.format(linha)) == linha
    assert boleto_arrecadacao.parse(linha) == boleto_arrecadacao.parse(barcode)


@given(
    collection_barcodes(value_ids="67"),
    st.integers(0, 47).filter(lambda n: n != 2),
    st.integers(1, 9),
)
def test_changing_one_collection_digit_invalidates_the_linha(barcode, position, delta):
    # Com o módulo 10, trocar qualquer um dos dígitos (menos o identificador de
    # valor, que muda o módulo) é visto pelo DV do bloco ou pelo produto 8.
    linha = _collection_linha(barcode)
    changed = (int(linha[position]) + delta) % 10
    broken = linha[:position] + str(changed) + linha[position + 1 :]
    assert not boleto_arrecadacao.is_valid(broken)


@given(boleto_barcodes())
def test_boleto_barcode_and_linha_are_valid(barcode):
    assert boleto.is_valid(barcode)
    linha = _linha_from_barcode(barcode)
    assert boleto.is_valid(linha)
    assert boleto.validate(boleto.format(linha)) == linha


@given(boleto_barcodes(), st.integers(0, 32), st.integers(1, 9))
def test_changing_one_boleto_digit_invalidates_the_linha(barcode, position, delta):
    # Trocar um dígito dos 3 primeiros campos (ou do DV geral) quebra o módulo
    # 10 do campo ou o DV geral. Fator e valor ficam de fora: o DV geral vale 1
    # para os restos 0, 1 e 10, então uma troca pode, por acaso, não ser vista.
    linha = _linha_from_barcode(barcode)
    changed = (int(linha[position]) + delta) % 10
    broken = linha[:position] + str(changed) + linha[position + 1 :]
    assert not boleto.is_valid(broken)


@given(seeds, st.booleans())
def test_generated_cns_is_valid(seed, masked):
    value = cns.generate(masked=masked, rng=random.Random(seed))
    assert cns.is_valid(value)
    assert cns.validate(value) == value.replace(" ", "")


@given(seeds, st.integers(min_value=0, max_value=14), st.integers(1, 9))
def test_changing_one_cns_digit_invalidates_provisional(seed, position, delta):
    # No provisório, trocar um dígito muda a soma por um valor não nulo
    # módulo 11 (o peso vai de 1 a 15 e delta de 1 a 9), exceto no 1º dígito,
    # que também muda o tipo do cartão.
    rng = random.Random(seed)
    value = cns.generate(rng=rng)
    while value[0] not in "789":
        value = cns.generate(rng=rng)
    changed = (int(value[position]) + delta) % 10
    broken = value[:position] + str(changed) + value[position + 1 :]
    weight = 15 - position
    if (weight * (changed - int(value[position]))) % 11:
        assert not cns.is_valid(broken) or position == 0


@given(seeds, st.booleans())
def test_generated_titulo_eleitor_is_valid(seed, masked):
    value = titulo_eleitor.generate(masked=masked, rng=random.Random(seed))
    assert titulo_eleitor.is_valid(value)
    assert titulo_eleitor.validate(value) == value.replace(" ", "")
    assert titulo_eleitor.format(value) == titulo_eleitor.format(value.replace(" ", ""))


@given(seeds, st.integers(min_value=10, max_value=11), st.integers(1, 9))
def test_changing_one_titulo_check_digit_invalidates(seed, position, delta):
    value = titulo_eleitor.generate(rng=random.Random(seed))
    changed = (int(value[position]) + delta) % 10
    broken = value[:position] + str(changed) + value[position + 1 :]
    assert not titulo_eleitor.is_valid(broken)


@given(seeds, st.booleans())
def test_generated_certidao_is_valid(seed, masked):
    value = certidao.generate(masked=masked, rng=random.Random(seed))
    assert certidao.is_valid(value)
    assert certidao.validate(value) == "".join(c for c in value if c.isdigit())


@given(seeds, st.integers(min_value=30, max_value=31), st.integers(1, 9))
def test_changing_one_certidao_check_digit_invalidates(seed, position, delta):
    # O 1º DV entra no cálculo do 2º; trocar qualquer um dos dois quebra a
    # matrícula, porque o 2º DV (peso 0 a 10) muda ou o 1º deixa de bater.
    value = certidao.generate(rng=random.Random(seed))
    changed = (int(value[position]) + delta) % 10
    broken = value[:position] + str(changed) + value[position + 1 :]
    assert not certidao.is_valid(broken)


@given(seeds, st.booleans())
def test_generated_pix_key_is_valid(seed, masked):
    value = pix_aleatoria.generate(masked=masked, rng=random.Random(seed))
    assert pix_aleatoria.is_valid(value)
    assert pix_aleatoria.is_valid(value.upper())
    assert pix_aleatoria.format(value) == pix_aleatoria.format(value.replace("-", ""))
    assert uuid.UUID(pix_aleatoria.format(value)).version == 4


@given(seeds, st.booleans())
def test_generated_cnh_is_valid(seed, masked):
    value = cnh.generate(masked=masked, rng=random.Random(seed))
    assert cnh.is_valid(value)
    assert cnh.format(value) == value


@given(seeds, st.integers(min_value=9, max_value=10), st.integers(1, 9))
def test_changing_one_cnh_check_digit_invalidates(seed, position, delta):
    value = cnh.generate(rng=random.Random(seed))
    changed = (int(value[position]) + delta) % 10
    broken = value[:position] + str(changed) + value[position + 1 :]
    assert not cnh.is_valid(broken)


@given(st.text(alphabet="0123456789", min_size=9, max_size=9))
def test_cnh_first_digit_matches_the_contran_rule(base):
    # Resolução Contran 886/2021, Art. 4º, § 1º: módulo 11, e resto 0 ou 1 dá
    # DV 0. Com os pesos complementares (2 a 10), DV = 11 - resto é o mesmo
    # que o resto dos pesos 9 a 1 que a biblioteca usa.
    complement = sum(int(d) * w for d, w in zip(base, range(2, 11), strict=True))
    rest = complement % 11
    expected = 0 if rest < 2 else 11 - rest
    assert cnh._first_check_digit(base) == str(expected)


@given(seeds, st.booleans(), st.booleans())
def test_generated_cnpj_is_valid(seed, alphanumeric, masked):
    rng = random.Random(seed)
    value = cnpj.generate(alphanumeric=alphanumeric, masked=masked, rng=rng)
    assert cnpj.is_valid(value)


@given(seeds, st.booleans())
def test_alphanumeric_false_accepts_exactly_the_numeric_cnpjs(seed, alphanumeric):
    value = cnpj.generate(alphanumeric=alphanumeric, rng=random.Random(seed))
    assert cnpj.is_valid(value, alphanumeric=False) == value.isdigit()


@given(seeds)
def test_format_round_trip(seed):
    rng = random.Random(seed)
    raw_cpf = cpf.generate(rng=rng)
    raw_cnpj = cnpj.generate(alphanumeric=True, rng=rng)
    assert cpf.format(cpf.format(raw_cpf)) == cpf.format(raw_cpf)
    assert cnpj.format(cnpj.format(raw_cnpj)) == cnpj.format(raw_cnpj)
    assert cpf.is_valid(cpf.format(raw_cpf))
    assert cnpj.is_valid(cnpj.format(raw_cnpj))


@given(seeds, st.integers(min_value=9, max_value=10), st.integers(1, 9))
def test_changing_one_cpf_check_digit_invalidates(seed, position, delta):
    # Trocar um dígito verificador sempre invalida o CPF.
    #
    # Trocar um dígito da *base* nem sempre invalida: como o resto 10 vira
    # DV 0, dois restos diferentes (0 e 10) dão o mesmo DV. O hypothesis
    # achou um caso assim; é uma limitação do próprio algoritmo do CPF, não
    # desta biblioteca. Ver test_cpf_base_typo_can_go_undetected.
    value = cpf.generate(rng=random.Random(seed))
    changed = (int(value[position]) + delta) % 10
    broken = value[:position] + str(changed) + value[position + 1 :]
    assert not cpf.is_valid(broken)


def test_cpf_base_typo_can_go_undetected():
    # Exemplo concreto da limitação acima, encontrado pelo hypothesis.
    original = cpf.generate(rng=random.Random(25322))
    typo = str((int(original[0]) + 1) % 10) + original[1:]
    assert cpf.is_valid(original)
    assert cpf.is_valid(typo)


@given(seeds, st.integers(min_value=12, max_value=13), st.integers(1, 9))
def test_changing_one_cnpj_check_digit_invalidates(seed, position, delta):
    value = cnpj.generate(alphanumeric=True, rng=random.Random(seed))
    changed = (int(value[position]) + delta) % 10
    broken = value[:position] + str(changed) + value[position + 1 :]
    assert not cnpj.is_valid(broken)


@given(st.text())
def test_is_valid_never_raises_on_any_text(text):
    for module in (
        cpf,
        cnpj,
        cep,
        pis,
        placa,
        renavam,
        cnh,
        cns,
        titulo_eleitor,
        certidao,
        boleto,
        pix_aleatoria,
    ):
        assert module.is_valid(text) in (True, False)


@given(st.text(alphabet="0123456789", min_size=8, max_size=8))
def test_cep_format_round_trip(digits):
    assert cep.format(digits).replace("-", "") == digits


@given(
    day=st.dates(min_value=date(2000, 7, 3), max_value=date(2300, 1, 1)),
    shift=st.integers(min_value=-4000, max_value=4000),
)
def test_boleto_due_date_round_trips_near_the_reference(day, shift):
    # Com a referência a menos de meio ciclo (4.500 dias) do vencimento, o
    # fator de vencimento volta à mesma data: sem ambiguidade.
    factor = (day - date(1997, 10, 7)).days
    while factor > 9999:
        factor -= 9000
    rest = f"{factor:04d}0000012345" + "9" * 25
    head = "1049"
    barcode = f"{head}{boleto._mod11(head + rest)}{rest}"
    reference = day + timedelta(days=shift)
    assert boleto.parse(barcode, reference=reference).due_date == day
