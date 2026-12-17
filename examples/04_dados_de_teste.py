"""Gerar dados fictícios para testes automatizados.

Com ``random.Random(semente)`` os números são sempre os mesmos, então seus
testes ficam reproduzíveis. Os números são válidos matematicamente, mas não
foram emitidos para ninguém: use só em testes (LGPD).
"""

import random

from pybrdocs import cnpj, cpf, nome

rng = random.Random(42)

clientes = [
    {
        "id": i,
        "nome": nome.full_name(surnames=2, rng=rng),
        "cpf": cpf.generate(masked=True, rng=rng),
    }
    for i in range(3)
]
empresas = [
    {"id": i, "cnpj": cnpj.generate(alphanumeric=True, masked=True, rng=rng)}
    for i in range(3)
]

for item in clientes + empresas:
    print(item)

# Em pytest, uma fixture típica:
#
#     @pytest.fixture
#     def cpf_valido():
#         return cpf.generate(rng=random.Random(0))
