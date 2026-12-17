"""Validar e formatar uma coluna de CPFs num pandas DataFrame.

Precisa de ``pip install pandas``. Sem pandas o script só avisa e sai,
para que o CI rode sem dependências extras.
"""

import sys

try:
    import pandas as pd
except ImportError:
    print("pandas não está instalado; pulando este exemplo.")
    sys.exit(0)

from pybrdocs import cpf

df = pd.DataFrame(
    {"cliente": ["A", "B", "C"], "cpf": ["15881399803", "698.797.309-17", "123"]}
)

df["cpf_valido"] = df["cpf"].map(cpf.is_valid)
df.loc[df["cpf_valido"], "cpf"] = df.loc[df["cpf_valido"], "cpf"].map(cpf.format)
print(df)
