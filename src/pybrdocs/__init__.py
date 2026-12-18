"""pybrdocs: validação, formatação e geração de documentos brasileiros.

O módulo :mod:`pybrdocs.nome` gera nomes fictícios para completar os dados de
teste; ele não é documento e não segue o contrato abaixo (ADR 0018).

Cada documento é um módulo com a mesma API: ``is_valid``, ``format`` e,
quando faz sentido, ``generate``. O contrato está em :mod:`pybrdocs.types`.

Examples:
    >>> from pybrdocs import cep, cnpj, cpf
    >>> cpf.is_valid("158.813.998-03")
    True
    >>> cnpj.format("12abc34501de35")
    '12.ABC.345/01DE-35'
    >>> cep.is_valid("01001-000")
    True
"""

from __future__ import annotations

import importlib
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    # Só para mypy, pyright e editores enxergarem os módulos; em tempo de
    # execução eles são importados sob demanda por ``__getattr__`` (ADR 0021).
    from . import (
        boleto,
        boleto_arrecadacao,
        cep,
        certidao,
        cnh,
        cnpj,
        cns,
        cpf,
        ddd,
        ddi,
        dias_uteis,
        exceptions,
        extrair,
        feriados,
        inscricao_estadual,
        mascara,
        meses,
        nome,
        pis,
        pix_aleatoria,
        pix_copia_e_cola,
        placa,
        renavam,
        telefone,
        titulo_eleitor,
        types,
        uf,
    )

__all__ = [
    "__version__",
    "boleto",
    "boleto_arrecadacao",
    "cep",
    "certidao",
    "cnh",
    "cnpj",
    "cns",
    "cpf",
    "ddd",
    "ddi",
    "dias_uteis",
    "exceptions",
    "extrair",
    "feriados",
    "inscricao_estadual",
    "mascara",
    "meses",
    "nome",
    "pis",
    "pix_aleatoria",
    "pix_copia_e_cola",
    "placa",
    "renavam",
    "telefone",
    "titulo_eleitor",
    "types",
    "uf",
]
__version__ = "0.7.0"

_SUBMODULES = frozenset(__all__) - {"__version__"}


def __getattr__(name: str) -> object:
    """Importa o submódulo na primeira vez que ``pybrdocs.<nome>`` é usado (ADR 0021).

    Assim ``import pybrdocs`` não carrega as tabelas de dados de quem só valida
    um CPF. ``from pybrdocs import cpf`` e ``import pybrdocs.cpf`` seguem iguais.

    Note:
        Tempo e espaço O(1) por chamada, além do custo único de importar o
        submódulo; o conjunto de nomes é fixo (27 módulos). Depois da primeira
        vez o módulo vira atributo do pacote e esta função não roda mais.

    Examples:
        >>> import pybrdocs
        >>> pybrdocs.cpf.is_valid("158.813.998-03")
        True
    """
    if name in _SUBMODULES:
        return importlib.import_module(f".{name}", __name__)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__() -> list[str]:
    """Lista os submódulos mesmo antes de serem importados.

    Note:
        Tempo O(k log k) e espaço O(k), com k = 27 nomes fixos.
    """
    return sorted({*globals(), *_SUBMODULES})
