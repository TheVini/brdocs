"""Benchmarks com pytest-benchmark.

Rode com: ``pytest benchmarks --no-cov``. Não fazem parte da suíte normal;
servem para comparar desempenho antes e depois de uma mudança. No CI, o
workflow semanal (``quality.yml``) guarda o resultado e compara com a execução
anterior, falhando se algum caso ficar mais de 2x mais lento.

Cobertura: validar, formatar e gerar; a entrada mais longa aceita (64
caracteres); e entradas absurdas (10 milhões de caracteres), que devem ser
recusadas em tempo constante (ver docs/adr/0008 e docs/adr/0010).
"""

import contextlib
import random
from collections.abc import Callable

import pytest

from pybrdocs import cep, cnpj, cpf
from pybrdocs._utils import MAX_INPUT_LENGTH

rng = random.Random(0)
N = 1_000
CPFS = [cpf.generate(masked=True, rng=rng) for _ in range(N)]
CNPJS = [cnpj.generate(alphanumeric=True, masked=True, rng=rng) for _ in range(N)]
CEPS = ["01001-000"] * N
# A entrada mais longa que passa na checagem de tamanho: espaços + documento.
LONGEST_CPF = CPFS[0].rjust(MAX_INPUT_LENGTH)
LONGEST_CNPJ = CNPJS[0].rjust(MAX_INPUT_LENGTH)
# Entrada absurda: tem de ser recusada sem varredura (O(1)).
HUGE = "1" * 10_000_000


def refuses(func: Callable[[str], object], value: str) -> None:
    """Chama ``func`` e ignora o ``ValueError`` esperado de ``format``."""
    with contextlib.suppress(ValueError):
        func(value)


@pytest.mark.parametrize(
    ("name", "func", "values"),
    [
        ("cpf.is_valid", cpf.is_valid, CPFS),
        ("cnpj.is_valid", cnpj.is_valid, CNPJS),
        ("cep.is_valid", cep.is_valid, CEPS),
        ("cpf.format", cpf.format, CPFS),
        ("cnpj.format", cnpj.format, CNPJS),
        ("cep.format", cep.format, CEPS),
    ],
)
def test_bench_validate_and_format(benchmark, name, func, values):
    benchmark.group = "1.000 valores"
    benchmark.name = name
    benchmark(lambda: [func(v) for v in values])


@pytest.mark.parametrize(
    ("name", "make"),
    [
        ("cpf.generate", lambda r: cpf.generate(rng=r)),
        ("cnpj.generate", lambda r: cnpj.generate(rng=r)),
        ("cnpj.generate (alfanumérico)", lambda r: cnpj.generate(True, rng=r)),
    ],
)
def test_bench_generate(benchmark, name, make):
    benchmark.group = "generate (1.000 números)"
    benchmark.name = name
    source = random.Random(1)
    benchmark(lambda: [make(source) for _ in range(N)])


@pytest.mark.parametrize(
    ("name", "func", "value"),
    [
        ("cpf.is_valid", cpf.is_valid, LONGEST_CPF),
        ("cnpj.is_valid", cnpj.is_valid, LONGEST_CNPJ),
    ],
)
def test_bench_longest_accepted_input(benchmark, name, func, value):
    benchmark.group = "entrada mais longa aceita (64 caracteres, 1.000 vezes)"
    benchmark.name = name
    benchmark(lambda: [func(value) for _ in range(N)])


@pytest.mark.parametrize(
    ("name", "func"),
    [
        ("cpf.is_valid", cpf.is_valid),
        ("cnpj.is_valid", cnpj.is_valid),
        ("cep.is_valid", cep.is_valid),
    ],
)
def test_bench_huge_input_is_valid(benchmark, name, func):
    benchmark.group = "entrada de 10 milhões de caracteres (1.000 vezes)"
    benchmark.name = name
    benchmark(lambda: [func(HUGE) for _ in range(N)])


@pytest.mark.parametrize(
    ("name", "func"),
    [
        ("cpf.format", cpf.format),
        ("cnpj.format", cnpj.format),
        ("cep.format", cep.format),
    ],
)
def test_bench_huge_input_format(benchmark, name, func):
    benchmark.group = "entrada de 10 milhões de caracteres, format (1.000 vezes)"
    benchmark.name = name
    benchmark(lambda: [refuses(func, HUGE) for _ in range(N)])
