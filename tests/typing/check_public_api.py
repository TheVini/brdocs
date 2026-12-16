"""Teste de tipos: não roda no pytest, é checado pelo mypy e pelo pyright.

Se uma mudança quebrar os tipos públicos (por exemplo, ``is_valid`` deixar de
retornar ``bool``), o CI falha aqui. As linhas com ``type: ignore`` e
``pyright: ignore`` provam que usos errados continuam sendo apontados: se o
erro sumir, o mypy acusa "unused type: ignore" (warn_unused_ignores).
"""

from __future__ import annotations

import random

from brdocs import (
    boleto,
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
from brdocs.exceptions import InvalidChecksum, ValidationError
from brdocs.types import Document, GeneratableDocument

# Os módulos cumprem os protocolos estaticamente.
documents: list[Document] = [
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
]
generators: list[GeneratableDocument] = [
    cpf,
    cnpj,
    pis,
    placa,
    renavam,
    cnh,
    cns,
    titulo_eleitor,
    certidao,
    pix_aleatoria,
]

ok: bool = cpf.is_valid("158.813.998-03")
masked: str = cnpj.format("12abc34501de35")
compact: str = cpf.validate("158.813.998-03")
error_type: type[ValueError] = ValidationError
checksum_type: type[ValidationError] = InvalidChecksum
only_numeric: bool = cnpj.is_valid("88.447.294/0557-13", alphanumeric=False)
generated: str = cnpj.generate(alphanumeric=True, masked=True, rng=random.Random(1))
mercosul: str = placa.to_mercosul("ABC-1234")
old_plate: str = placa.generate(mercosul=False)

# Usos errados que o type checker precisa rejeitar.
not_a_str: int = cpf.format("15881399803")  # type: ignore[assignment]  # pyright: ignore[reportAssignmentType]
cep_cannot_generate: GeneratableDocument = cep  # type: ignore[assignment]  # pyright: ignore[reportAssignmentType]
