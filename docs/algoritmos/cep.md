# CEP

O CEP (Código de Endereçamento Postal) tem 8 dígitos, no formato `00000-000`:
5 dígitos, um hífen e 3 dígitos de sufixo.

O CEP **não tem dígito verificador**. Por isso, a biblioteca só confere o
formato: 8 dígitos, diferente de `00000-000` (nenhuma faixa de CEP começa em
zero).

```python
from pybrdocs import cep

cep.is_valid("01001-000")  # True
cep.is_valid("99999-999")  # True: o formato está certo, mas pode não existir
```

!!! note "Saber se o CEP existe"
    Confirmar que um CEP existe exige consultar a base dos Correios ou uma
    API. Isso está fora do escopo do `pybrdocs`, que não faz acesso à rede
    (veja os não-objetivos em [Arquitetura](../arquitetura.md)).
