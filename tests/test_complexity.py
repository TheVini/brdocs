"""Garante a análise de complexidade documentada nas docstrings (Big O).

Cada documento recusa entradas acima de ``MAX_INPUT_LENGTH`` em O(1), antes de
varrer os caracteres. Por isso o custo de ``is_valid`` e ``format`` não cresce
com o tamanho da entrada. Em vez de medir tempo (instável em CI), estes testes
provam a ordem de execução: se alguma varredura linear fosse chamada para uma
entrada enorme, ``boom`` falharia.

Ver docs/adr/0010-complexidade-big-o.md e docs/adr/0008-entrada-estrita.md.
"""

import pytest

from brdocs import cep, certidao, cnh, cnpj, cpf, pis, placa, renavam
from brdocs._utils import MAX_INPUT_LENGTH

# Documento -> nome da varredura linear que ele importa de ``_utils``.
SCANNERS = [
    (cpf, "only_digits"),
    (cnpj, "only_alnum"),
    (cep, "only_digits"),
    (pis, "only_digits"),
    (placa, "only_alnum"),
    (renavam, "only_digits"),
    (cnh, "only_digits"),
    (certidao, "only_digits"),
]
HUGE = "1" * (MAX_INPUT_LENGTH + 1)
VERY_HUGE = "1" * 10_000_000


def boom(*_args: object, **_kwargs: object) -> str:
    raise AssertionError("a entrada grande foi varrida antes de ser recusada")


@pytest.mark.parametrize(
    ("doc", "scanner"), SCANNERS, ids=lambda v: getattr(v, "__name__", v)
)
@pytest.mark.parametrize("value", [HUGE, VERY_HUGE], ids=["limite+1", "10 milhões"])
def test_oversized_input_is_rejected_without_scanning(doc, scanner, value, monkeypatch):
    monkeypatch.setattr(doc, scanner, boom)
    assert doc.is_valid(value) is False
    with pytest.raises(ValueError, match="longo demais"):
        doc.format(value)


@pytest.mark.parametrize("doc", [cpf, cnpj, pis, renavam, cnh])
def test_generate_does_a_fixed_amount_of_work_per_attempt(doc):
    # Um sorteio por caractere da base e nenhuma busca em lista: o custo de
    # cada tentativa é fixo, e só se repete se a base tiver todos os caracteres
    # iguais (probabilidade desprezível). Aqui forçamos duas rejeições
    # seguidas e conferimos que o resultado continua válido.
    class Rigged:
        def __init__(self, sequence: list[str]) -> None:
            self.sequence = iter(sequence)

        def randint(self, _a: int, _b: int) -> int:
            return int(next(self.sequence))

        def choice(self, _alphabet: str) -> str:
            return next(self.sequence)

    base_len = {cpf: 9, cnpj: 12, pis: 10, renavam: 10, cnh: 9}[doc]
    repeated = ["7"] * base_len  # rejeitada: todos os caracteres iguais
    varied = [str(i % 10) for i in range(1, base_len + 1)]
    rng = Rigged(repeated + repeated + varied)
    number = doc.generate(rng=rng)  # type: ignore[arg-type]
    assert doc.is_valid(number)


def test_certidao_generate_draws_each_field_once_without_retrying():
    # Serventia, acervo, ano, tipo do livro, livro, folha e termo: 7 sorteios e
    # nenhuma nova tentativa, porque toda base sorteada é válida.
    class Counting:
        def __init__(self) -> None:
            self.calls = 0

        def randint(self, a: int, _b: int) -> int:
            self.calls += 1
            return a

    rng = Counting()
    number = certidao.generate(rng=rng)  # type: ignore[arg-type]
    assert rng.calls == 7
    assert certidao.is_valid(number)


@pytest.mark.parametrize("mercosul", [True, False])
def test_placa_generate_draws_exactly_seven_characters(mercosul):
    # A placa não tem dígito verificador nem combinação proibida: um sorteio
    # por caractere, sem nova tentativa.
    class Counting:
        def __init__(self) -> None:
            self.calls = 0

        def choice(self, alphabet: str) -> str:
            self.calls += 1
            return alphabet[0]

    rng = Counting()
    plate = placa.generate(rng=rng, mercosul=mercosul)  # type: ignore[arg-type]
    assert rng.calls == 7
    assert placa.is_valid(plate)
