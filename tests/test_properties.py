"""Testes de propriedade com hypothesis.

Em vez de poucos exemplos fixos, o hypothesis gera milhares de entradas e
procura uma que quebre a propriedade.
"""

import random

from hypothesis import given
from hypothesis import strategies as st

from brdocs import cep, cnpj, cpf

seeds = st.integers(min_value=0, max_value=2**32)


@given(seeds, st.booleans())
def test_generated_cpf_is_valid(seed, masked):
    value = cpf.generate(masked=masked, rng=random.Random(seed))
    assert cpf.is_valid(value)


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
    for module in (cpf, cnpj, cep):
        assert module.is_valid(text) in (True, False)


@given(st.text(alphabet="0123456789", min_size=8, max_size=8))
def test_cep_format_round_trip(digits):
    assert cep.format(digits).replace("-", "") == digits
