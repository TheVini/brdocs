# RENAVAM

O código RENAVAM (Registro Nacional de Veículos Automotores) identifica o
veículo e não muda na venda nem na troca de cidade. Desde 1º de abril de
2013, tem **11 dígitos**: 10 de base e 1 dígito verificador (DV).

A [Portaria Denatran nº 27/2013](https://www.normasbrasil.com.br/norma/portaria-27-2013_250594.html)
diz que o DV é "calculado através do módulo 11, peso 9".

!!! warning "Parte da regra sem fonte oficial"
    A portaria não diz o sentido dos pesos nem o que fazer quando o resto é
    0 ou 1. A leitura abaixo (pesos de 2 a 9 da direita para a esquerda; resto
    0 ou 1 dá DV 0) foi conferida contra duas bibliotecas independentes, o
    `validate-docbr` e o `brutils`, que dão o mesmo resultado. Se você tiver
    a especificação completa do Senatran, abra uma issue.

## Calcular o DV

Da direita para a esquerda, os pesos vão de 2 a 9 e recomeçam em 2. Escritos
da esquerda para a direita, ficam `3 2 9 8 7 6 5 4 3 2`. Com o código fictício
`52601815907`:

| Dígito | 5 | 2 | 6 | 0 | 1 | 8 | 1 | 5 | 9 | 0 |
|---|---|---|---|---|---|---|---|---|---|---|
| Peso | 3 | 2 | 9 | 8 | 7 | 6 | 5 | 4 | 3 | 2 |
| Produto | 15 | 4 | 54 | 0 | 7 | 48 | 5 | 20 | 27 | 0 |

Soma = **180**. O resto da divisão por 11 é 180 % 11 = **4**, e o DV é
11 − 4 = **7**. Quando o resto é 0 ou 1, o DV é **0**.

Resultado: **52601815907**.

## Códigos antigos, de 9 dígitos

Veículos registrados antes de abril de 2013 têm código de 9 dígitos. A
biblioteca só aceita 11: complete com zeros à esquerda. Os zeros multiplicam
seus pesos por 0, então a soma e o DV não mudam.

```python
from pybrdocs import renavam

renavam.is_valid("609142720")  # False: faltam os zeros
renavam.is_valid("609142720".zfill(11))  # True
```

## Máscara e sequências repetidas

Não encontrei máscara oficial para o RENAVAM, então `format` devolve os 11
dígitos juntos (e aceita a entrada com espaços ou hífen). O código
`00000000000` passa no cálculo, mas não é aceito: é uma decisão do projeto,
sem fonte oficial (o `brutils` também recusa; o `validate-docbr` aceita).
