# PIS, PASEP, NIS e NIT

PIS, PASEP, NIS e NIT são nomes do **mesmo número**: 11 dígitos, sendo 10 de
base e 1 dígito verificador (DV), calculado pelo **módulo 11**. Por isso o
`pybrdocs` tem um só módulo, `pis`, que vale para os quatro.

!!! warning "Sem fonte oficial"
    Não encontrei uma especificação oficial publicada (Caixa, Dataprev, INSS
    ou eSocial) com o cálculo do DV. A regra abaixo foi escrita de memória e
    conferida contra duas bibliotecas independentes (`validate-docbr` e
    `brutils`), que concordam com a `pybrdocs` em centenas de milhares de
    números gerados. Se você tiver o documento oficial, abra uma issue.

## Calcular o DV

Multiplique os 10 dígitos da base pelos pesos `3 2 9 8 7 6 5 4 3 2` e some. Com
o número fictício `158.81399.86-6`:

| Dígito | 1 | 5 | 8 | 8 | 1 | 3 | 9 | 9 | 8 | 6 |
|---|---|---|---|---|---|---|---|---|---|---|
| Peso | 3 | 2 | 9 | 8 | 7 | 6 | 5 | 4 | 3 | 2 |
| Produto | 3 | 10 | 72 | 64 | 7 | 18 | 45 | 36 | 24 | 12 |

Soma = **291**. O resto da divisão por 11 é 291 % 11 = **5**, e o DV é
11 − 5 = **6**. Quando o resto é 0 ou 1, o DV é **0**.

Resultado: **158.81399.86-6**.

## Sequências repetidas

Números com todos os dígitos iguais, como `000.00000.00-0` (que passa no
cálculo com DV 0), não são considerados válidos pela biblioteca. É uma decisão
do projeto, sem fonte oficial: o `validate-docbr` também os recusa, o `brutils`
aceita `000.00000.00-0`.

```python
from pybrdocs import pis

pis.is_valid("158.81399.86-6")  # True
pis.is_valid("000.00000.00-0")  # False
```
