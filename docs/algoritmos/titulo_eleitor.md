# Título de eleitor

O `pybrdocs` valida o **número de inscrição** do título de eleitor. Ele tem
**12 dígitos**: 8 sequenciais, 2 que indicam a unidade da Federação de origem
e 2 dígitos verificadores (DV).

A [Resolução TSE nº 23.659/2021](https://www.tse.jus.br/legislacao/compilada/res/2021/resolucao-no-23-659-de-26-de-outubro-de-2021),
Art. 36, parágrafo único, diz que o número "será composto por até 12
algarismos": os oito primeiros são sequenciais (os zeros à esquerda são
desprezados na emissão), os dois seguintes representam a unidade da Federação
de origem e os dois últimos são dígitos verificadores "determinados com base
no Módulo 11". Os códigos de UF vão de **01** (São Paulo) a **27**
(Tocantins), e **28** é o exterior (`ZZ`). O `pybrdocs` recusa qualquer outro
código.

!!! warning "Parte da regra sem fonte oficial"
    A resolução **não traz os pesos nem o tratamento dos restos**. O cálculo
    abaixo foi conferido contra o `brutils` e o `validate-docbr`. As duas
    bibliotecas discordam num ponto: o `brutils` (como a Wikipédia, que cita
    uma página pessoal) aplica uma **exceção para São Paulo e Minas Gerais**,
    em que resto 0 dá DV 1; o `validate-docbr` segue só a resolução, e dá
    DV 0. O `pybrdocs` aplica a exceção, que **não tem fonte oficial**. Se você
    tem um título de SP ou MG que contradiga isso, ou a especificação do TSE,
    abra uma issue.

## 1º dígito verificador

Multiplique os 8 dígitos sequenciais pelos pesos `2 3 4 5 6 7 8 9` e some. O
DV é o **resto** da divisão por 11. Se o resto for 10, o DV é 0; se for 0 em
SP ou MG, o DV é 1. Com o número fictício `6908 4709 2828`:

| Dígito | 6 | 9 | 0 | 8 | 4 | 7 | 0 | 9 |
|---|---|---|---|---|---|---|---|---|
| Peso | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
| Produto | 12 | 27 | 0 | 40 | 24 | 49 | 0 | 81 |

Soma = **233**; 233 % 11 = **2**. O 1º DV é **2**.

## 2º dígito verificador

Multiplique os 2 dígitos da UF e o 1º DV pelos pesos `7 8 9` e some. O DV é o
resto da divisão por 11, com as mesmas regras de 10 e de 0.

| Dígito | 2 (UF) | 8 (UF) | 2 (1º DV) |
|---|---|---|---|
| Peso | 7 | 8 | 9 |
| Produto | 14 | 64 | 18 |

Soma = **96**; 96 % 11 = **8**. O 2º DV é **8**. Resultado: **690847092828**.

```python
from pybrdocs import titulo_eleitor

titulo_eleitor.is_valid("6908 4709 2828")  # True
titulo_eleitor.format("690847092828")  # '6908 4709 2828'
```

## Máscara e números mais curtos

Não encontrei máscara oficial. `format` agrupa em três blocos de quatro
dígitos (o `brutils` agrupa em 4, 4, 2 e 2). Como a resolução diz "até 12
algarismos", há títulos antigos com menos dígitos; o `pybrdocs` exige os 12, e
quem tiver o número sem os zeros à esquerda deve completá-los (veja a seção do
guia sobre o zero à esquerda). O `brutils` também aceita 13 dígitos em SP e
MG, o que a resolução não prevê; o `pybrdocs` não.
