"""Validar e formatar uma coluna de CPFs num DataFrame do PySpark.

Precisa de ``pip install pyspark`` (e de Java). Sem pyspark o script só avisa e
sai, para que o CI rode sem dependências extras.

As funções do brdocs são puras e sem estado, então servem direto como UDF.
Atenção: o Spark serializa a UDF por referência ao módulo, então o ``brdocs``
precisa estar instalado também nos executores (num cluster: ``pip install
brdocs`` em cada nó, ``--py-files`` ou o ambiente do job).

Complexidade: cada linha custa O(1) (ADR 0010); o total é O(n) em n linhas.
"""

import os
import sys

try:
    from pyspark.sql import SparkSession
    from pyspark.sql import functions as F
    from pyspark.sql.types import BooleanType, StringType
except ImportError:
    print("pyspark não está instalado; pulando este exemplo.")
    sys.exit(0)

from brdocs import cpf

# Em modo local, os workers usam o mesmo Python (e o mesmo brdocs) deste script.
os.environ.setdefault("PYSPARK_PYTHON", sys.executable)

spark = SparkSession.builder.master("local[1]").appName("brdocs").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

# is_valid nunca lança exceção, nem para None (vira False), então é seguro numa UDF.
cpf_valido = F.udf(cpf.is_valid, BooleanType())
# format lança erro para entrada inválida; só formatamos o que já foi validado.
cpf_formatado = F.udf(
    lambda v: cpf.format(v) if cpf.is_valid(v) else None, StringType()
)

df = spark.createDataFrame(
    [("A", "15881399803"), ("B", "698.797.309-17"), ("C", "123"), ("D", None)],
    ["cliente", "cpf"],
)
df = df.withColumn("cpf_valido", cpf_valido("cpf")).withColumn(
    "cpf_formatado", cpf_formatado("cpf")
)
df.show()
spark.stop()
