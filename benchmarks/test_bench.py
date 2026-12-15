"""Benchmarks com pytest-benchmark.

Rode com: ``pytest benchmarks --no-cov``. Não fazem parte da suíte normal;
servem para comparar desempenho antes e depois de uma mudança.
"""

import random

import pytest

from brdocs import cep, cnpj, cpf

rng = random.Random(0)
CPFS = [cpf.generate(masked=True, rng=rng) for _ in range(1_000)]
CNPJS = [cnpj.generate(alphanumeric=True, masked=True, rng=rng) for _ in range(1_000)]


@pytest.mark.parametrize(
    ("name", "func", "values"),
    [
        ("cpf.is_valid", cpf.is_valid, CPFS),
        ("cnpj.is_valid", cnpj.is_valid, CNPJS),
        ("cpf.format", cpf.format, CPFS),
        ("cep.is_valid", cep.is_valid, ["01001-000"] * 1_000),
    ],
)
def test_bench_1000_values(benchmark, name, func, values):
    benchmark.group = "1.000 valores"
    benchmark.name = name
    benchmark(lambda: [func(v) for v in values])
