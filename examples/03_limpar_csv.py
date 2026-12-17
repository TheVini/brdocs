"""Limpar uma coluna de CNPJs vinda de uma planilha.

Usa só a biblioteca padrão (``csv``). Na vida real troque o ``StringIO``
por ``open("arquivo.csv", encoding="utf-8")``.
"""

import csv
import io

from pybrdocs import cnpj

# Dados fictícios: misturam máscaras, espaços, minúsculas e erros.
PLANILHA = """fornecedor,cnpj
Alfa,88447294055713
Beta, 61.698.716/8976-20
Gama,12.abc.345/01de-35
Delta,12.ABC.345/01DE-36
Épsilon,
"""

validos, invalidos = [], []
for linha in csv.DictReader(io.StringIO(PLANILHA)):
    valor = linha["cnpj"]
    if cnpj.is_valid(valor):
        validos.append({**linha, "cnpj": cnpj.format(valor)})
    else:
        invalidos.append(linha["fornecedor"])

saida = io.StringIO()
escritor = csv.DictWriter(saida, fieldnames=["fornecedor", "cnpj"])
escritor.writeheader()
escritor.writerows(validos)
print(saida.getvalue())
print(f"Linhas com CNPJ inválido: {', '.join(invalidos)}")
