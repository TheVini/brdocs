"""Validar os campos de um formulário de cadastro.

Mostra o padrão recomendado: ``is_valid`` para decidir, ``format`` para
guardar o valor normalizado. As mensagens de erro não repetem o número
digitado, para não vazar dados pessoais em logs.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from pybrdocs import cep, cnpj, cpf


@dataclass
class Cadastro:
    nome: str
    documento: str  # CPF ou CNPJ
    cep: str
    erros: list[str] = field(default_factory=list)

    def validar(self) -> bool:
        if cpf.is_valid(self.documento):
            self.documento = cpf.format(self.documento)
        elif cnpj.is_valid(self.documento):
            self.documento = cnpj.format(self.documento)
        else:
            self.erros.append("Documento: informe um CPF ou CNPJ válido.")

        if cep.is_valid(self.cep):
            self.cep = cep.format(self.cep)
        else:
            self.erros.append("CEP: informe 8 dígitos.")
        return not self.erros


# Dados fictícios, gerados pela própria biblioteca.
formularios = [
    Cadastro("Pessoa A", "15881399803", "01001000"),
    Cadastro("Empresa B", "12.abc.345/01de-35", "01001-000"),
    Cadastro("Pessoa C", "158.813.998-00", "0100"),
]

for form in formularios:
    if form.validar():
        print(f"OK   {form.nome}: {form.documento}, CEP {form.cep}")
    else:
        print(f"ERRO {form.nome}: {' '.join(form.erros)}")
