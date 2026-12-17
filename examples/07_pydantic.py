"""Usar o pybrdocs como validador num modelo Pydantic v2.

Precisa de ``pip install pydantic``. Sem pydantic o script só avisa e sai.
"""

import sys

try:
    from pydantic import BaseModel, ValidationError, field_validator
except ImportError:
    print("pydantic não está instalado; pulando este exemplo.")
    sys.exit(0)

from pybrdocs import cpf


class Cliente(BaseModel):
    nome: str
    cpf: str

    @field_validator("cpf")
    @classmethod
    def validar_cpf(cls, valor: str) -> str:
        if not cpf.is_valid(valor):
            raise ValueError("CPF inválido")
        return cpf.format(valor)


print(Cliente(nome="Pessoa A", cpf="15881399803"))
try:
    Cliente(nome="Pessoa B", cpf="158.813.998-00")
except ValidationError as error:
    print(error.errors()[0]["msg"])
