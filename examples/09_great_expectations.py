"""Checar uma coluna de CPFs com o Great Expectations (1.x) e pandas.

Precisa de ``pip install great-expectations pandas``. Sem eles o script só
avisa e sai, para que o CI rode sem dependências extras.

Padrão: o pybrdocs marca cada linha como válida ou não, e a expectativa exige
que a coluna marcada só tenha ``True``. Assim a regra oficial (dígitos
verificadores) fica no pybrdocs, sem expectativa customizada.

Complexidade: O(1) por linha no pybrdocs; o total é O(n) em n linhas.
"""

import sys

try:
    import great_expectations as gx
    import great_expectations.expectations as gxe
    import pandas as pd
except ImportError:
    print("great-expectations/pandas não estão instalados; pulando este exemplo.")
    sys.exit(0)

from pybrdocs import cpf

df = pd.DataFrame(
    {"cliente": ["A", "B", "C"], "cpf": ["15881399803", "698.797.309-17", "123"]}
)
df["cpf_valido"] = df["cpf"].map(cpf.is_valid)

context = gx.get_context(mode="ephemeral")
batch = (
    context.data_sources.add_pandas("clientes")
    .add_dataframe_asset("tabela")
    .add_batch_definition_whole_dataframe("tudo")
    .get_batch(batch_parameters={"dataframe": df})
)
resultado = batch.validate(
    gxe.ExpectColumnValuesToBeInSet(column="cpf_valido", value_set=[True])
)
print("Todos os CPFs válidos?", resultado.success)
print("Linhas inválidas:", resultado.result["unexpected_count"])
