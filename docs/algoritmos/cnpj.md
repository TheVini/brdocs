# CNPJ alfanumérico

A partir de julho de 2026, a Receita Federal passou a emitir CNPJs com
**letras** nos 12 primeiros caracteres (Instrução Normativa RFB 2.119/2022,
alterada pela IN RFB 2.229/2024). Os 2 últimos, os dígitos verificadores (DV),
continuam sendo números. CNPJs só com números continuam válidos e usam o
mesmo cálculo.

```
 12 . ABC . 345 / 01DE - 35
 └──── raiz ───┘ └ordem┘   └ DV
```

Fontes oficiais:

- [Perguntas e respostas sobre o CNPJ alfanumérico, Receita Federal](https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/perguntas-e-respostas/cnpj/cnpj-alfanumerico.pdf)
- [Cálculo do DV do CNPJ alfanumérico, Serpro](https://serpro.gov.br/menu/noticias/videos/calculodvcnpjalfanaumerico.pdf)

## 1. Converter cada caractere em número

Cada caractere vale o seu **código ASCII menos 48**. Assim, os dígitos
continuam valendo o próprio número e as letras valem de 17 a 42:

| Caractere | `0`…`9` | `A` | `B` | `C` | `D` | `E` | … | `Z` |
|---|---|---|---|---|---|---|---|---|
| ASCII | 48…57 | 65 | 66 | 67 | 68 | 69 | … | 90 |
| Valor | 0…9 | 17 | 18 | 19 | 20 | 21 | … | 42 |

É isso que permite um único algoritmo para os dois formatos: num CNPJ só com
números, o resultado é idêntico ao cálculo tradicional.

## 2. Calcular o primeiro DV

Multiplique os 12 primeiros valores pelos pesos `5 4 3 2 9 8 7 6 5 4 3 2` e
some. Com o exemplo oficial da Receita, `12ABC34501DE`:

| Caractere | 1 | 2 | A | B | C | 3 | 4 | 5 | 0 | 1 | D | E |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Valor | 1 | 2 | 17 | 18 | 19 | 3 | 4 | 5 | 0 | 1 | 20 | 21 |
| Peso | 5 | 4 | 3 | 2 | 9 | 8 | 7 | 6 | 5 | 4 | 3 | 2 |
| Produto | 5 | 8 | 51 | 36 | 171 | 24 | 28 | 30 | 0 | 4 | 60 | 42 |

Soma = **459**. Resto da divisão por 11: 459 % 11 = **8**.

- Se o resto for 0 ou 1, o DV é **0**.
- Senão, o DV é **11 − resto** = 11 − 8 = **3**.

## 3. Calcular o segundo DV

Repita com os 12 caracteres **mais o primeiro DV**, usando os pesos
`6 5 4 3 2 9 8 7 6 5 4 3 2`. A soma dá **424**, o resto é 424 % 11 = **6**, e o
segundo DV é 11 − 6 = **5**.

Resultado: **12.ABC.345/01DE-35**.

```python
from pybrdocs import cnpj

cnpj.is_valid("12.ABC.345/01DE-35")  # True
```

Este passo a passo, com as somas 459 e 424, está nos testes da biblioteca
(`tests/test_official_vectors.py`): se o cálculo mudar, o CI falha.

## O que muda para o seu sistema

Validadores antigos que removem tudo que não é dígito, ou que fazem `int(c)` em
cada caractere, quebram com o novo formato:

```python
import re

re.sub(r"\D", "", "12.ABC.345/01DE-35")  # '123450135': só 9 caracteres
```

Também vale revisar colunas numéricas no banco de dados (o CNPJ passa a ser
texto) e máscaras de formulário que só aceitam dígitos.

Se algum sistema seu ainda não aceita letras, e você precisa recusar o novo
formato enquanto migra, use `alphanumeric=False`:

```python
cnpj.is_valid("12.ABC.345/01DE-35", alphanumeric=False)  # False, tem letras
cnpj.is_valid("88.447.294/0557-13", alphanumeric=False)  # True, numérico
```

O padrão é `alphanumeric=True`, que aceita os dois formatos. Ligue o padrão
de volta quando o sistema estiver pronto.
