"""O básico: validar, formatar e gerar.

Rode com: python examples/01_basico.py
"""

from pybrdocs import cep, cnpj, cpf

# Validação aceita com ou sem máscara e nunca lança exceção.
print(cpf.is_valid("158.813.998-03"))  # True
print(cpf.is_valid("158.813.998-04"))  # False (dígito verificador errado)
print(cnpj.is_valid("12.ABC.345/01DE-35"))  # True (CNPJ alfanumérico)
print(cep.is_valid("01001-000"))  # True (só o formato)

# Formatação devolve a máscara padrão.
print(cpf.format("15881399803"))  # 158.813.998-03
print(cnpj.format("12abc34501de35"))  # 12.ABC.345/01DE-35
print(cep.format("01001000"))  # 01001-000

# Formatar uma entrada com tamanho errado é erro de uso: ValueError.
try:
    cpf.format("123")
except ValueError as error:
    print(f"Erro: {error}")
