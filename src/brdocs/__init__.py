"""brdocs: validação, formatação e geração de documentos brasileiros.

O módulo :mod:`brdocs.nome` gera nomes fictícios para completar os dados de
teste; ele não é documento e não segue o contrato abaixo (ADR 0018).

Cada documento é um módulo com a mesma API: ``is_valid``, ``format`` e,
quando faz sentido, ``generate``. O contrato está em :mod:`brdocs.types`.

Examples:
    >>> from brdocs import cep, cnpj, cpf
    >>> cpf.is_valid("158.813.998-03")
    True
    >>> cnpj.format("12abc34501de35")
    '12.ABC.345/01DE-35'
    >>> cep.is_valid("01001-000")
    True
"""

from . import (
    boleto,
    cep,
    certidao,
    cnh,
    cnpj,
    cns,
    cpf,
    ddd,
    ddi,
    exceptions,
    feriados,
    inscricao_estadual,
    meses,
    nome,
    pis,
    pix_aleatoria,
    placa,
    renavam,
    titulo_eleitor,
    types,
    uf,
)

__all__ = [
    "__version__",
    "boleto",
    "cep",
    "certidao",
    "cnh",
    "cnpj",
    "cns",
    "cpf",
    "ddd",
    "ddi",
    "exceptions",
    "feriados",
    "inscricao_estadual",
    "meses",
    "nome",
    "pis",
    "pix_aleatoria",
    "placa",
    "renavam",
    "titulo_eleitor",
    "types",
    "uf",
]
__version__ = "0.2.0"
