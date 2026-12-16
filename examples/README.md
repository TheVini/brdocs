# Exemplos

Scripts curtos e executáveis. O CI roda todos eles (`tests/test_examples.py`),
então eles nunca ficam desatualizados.

| Arquivo | O que mostra |
|---|---|
| `01_basico.py` | Validar, formatar e tratar erro. |
| `02_validar_formulario.py` | Validar CPF/CNPJ e CEP de um formulário. |
| `03_limpar_csv.py` | Limpar uma coluna de CNPJs vinda de planilha (só `csv`). |
| `04_dados_de_teste.py` | Gerar dados fictícios reproduzíveis para testes. |
| `05_cnpj_alfanumerico.py` | O antes e o depois do CNPJ alfanumérico. |
| `06_pandas.py` | Coluna de CPFs num DataFrame (precisa de `pandas`). |
| `07_pydantic.py` | Validador num modelo Pydantic v2 (precisa de `pydantic`). |
| `08_pyspark.py` | UDFs para validar e formatar CPFs num DataFrame Spark (precisa de `pyspark` e Java). |
| `09_great_expectations.py` | Expectativa do Great Expectations 1.x sobre uma coluna de CPFs (precisa de `great-expectations` e `pandas`). |

Todos os números são fictícios, gerados pela própria biblioteca, exceto
`12.ABC.345/01DE-35`, que é o exemplo oficial da Receita Federal.

```bash
python examples/01_basico.py
```
