"""CNPJ alfanumérico: o antes e o depois.

A partir de julho de 2026 a Receita Federal passou a emitir CNPJs com letras
nos 12 primeiros caracteres (IN RFB 2.229/2024). Os 2 dígitos verificadores
continuam numéricos. Validadores que fazem ``int(c)`` em cada caractere ou
removem tudo que não é dígito quebram com o novo formato.
"""

import re

from pybrdocs import cnpj

EXEMPLO_OFICIAL = "12.ABC.345/01DE-35"  # exemplo da própria Receita


def validador_antigo(valor: str) -> bool:
    """Como muitos sistemas validavam: só dígitos."""
    digitos = re.sub(r"\D", "", valor)
    return len(digitos) == 14  # (o cálculo do DV nem chega a rodar)


print("Antes (só dígitos):", validador_antigo(EXEMPLO_OFICIAL))  # False
print("Depois (pybrdocs):   ", cnpj.is_valid(EXEMPLO_OFICIAL))  # True

# Como o DV é calculado: cada caractere vale ord(c) - 48.
for caractere in "12ABC34501DE":
    print(f"{caractere} -> {ord(caractere) - 48}", end="  ")
print()

# CNPJs só numéricos continuam valendo, com o mesmo algoritmo.
print("Numérico:", cnpj.is_valid("88.447.294/0557-13"))  # True
