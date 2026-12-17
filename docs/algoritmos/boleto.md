# Boleto de cobrança

O `pybrdocs` valida os dois números que identificam um boleto de cobrança
bancária:

- a **linha digitável**, com **47 dígitos**, que se digita no internet banking;
- o **código de barras**, com **44 dígitos**, que o leitor óptico lê.

!!! warning "Fonte"
    A Febraban só publica o padrão para os associados. As regras abaixo vêm da
    [especificação de cobrança da Caixa](https://tdn.totvs.com.br/download/attachments/271849056/EspecificacaoCodBarrasCobranca_11posicoes_NN.pdf),
    que diz seguir o padrão Febraban, e batem com o exemplo dela. O
    [Circular BCB 3.656/2013](https://www.bcb.gov.br/pre/normativos/circ/2013/pdf/circ_3656_v1_o.pdf)
    só manda os bancos convencionarem o modelo entre si, sem trazer a regra.

!!! note "O que não é conferido"
    Só o tamanho e os dígitos verificadores. O `pybrdocs` não olha se o fator de
    vencimento é uma data possível (ele conta dias desde uma data base e já
    foi reiniciado), nem o valor, nem o campo livre (que cada banco define), nem se o
    boleto existe ou foi pago. Boletos de **arrecadação** (contas de consumo e
    tributos), que começam com 8, usam outro padrão e **não** são suportados.

## Código de barras (44 dígitos)

| Posições | Campo |
|---|---|
| 1 a 3 | Banco |
| 4 | Moeda (9 é o real) |
| 5 | Dígito verificador geral (DV) |
| 6 a 9 | Fator de vencimento |
| 10 a 19 | Valor |
| 20 a 44 | Campo livre (25 dígitos, definido por cada banco) |

O DV geral usa o **módulo 11**: some os 43 dígitos (todos, menos o próprio DV)
multiplicados pelos pesos 2 a 9, repetidos, **da direita para a esquerda**. O DV é
`11 - (soma % 11)`; se o resultado for 0, 10 ou 11, o DV é **1**.

## Linha digitável (47 dígitos)

A linha reorganiza os mesmos dígitos em 5 campos:

| Campo | Conteúdo |
|---|---|
| 1 | banco, moeda e as 5 primeiras posições do campo livre (9 dígitos), mais 1 DV |
| 2 | posições 6 a 15 do campo livre (10 dígitos), mais 1 DV |
| 3 | posições 16 a 25 do campo livre (10 dígitos), mais 1 DV |
| 4 | o DV geral |
| 5 | fator de vencimento e valor (14 dígitos) |

Os DVs dos campos 1 a 3 usam o **módulo 10**: multiplique os dígitos por 2, 1, 2,
1... da **direita para a esquerda**, some os **algarismos** de cada produto (18
vira 1 + 8) e o DV é `10 - (soma % 10)`, ou 0 se o resto for 0.

## Exemplo (da especificação da Caixa)

Linha digitável `10499.00127 00200.001287 70000.000128 1 10990000016000`:

- campo 1, `104990012`: soma 33, resto 3, DV **7**;
- campo 2, `0020000128`: DV **7**;
- campo 3, `7000000012`: DV **8**;
- DV geral: soma 362, resto 10, DV **1**.

```python
from pybrdocs import boleto

boleto.is_valid("10499.00127 00200.001287 70000.000128 1 10990000016000")  # True
boleto.format("10499001270020000128770000000128110990000016000")
# '10499.00127 00200.001287 70000.000128 1 10990000016000'
```

## Máscara

`format` devolve a linha digitável como se imprime no boleto, em cinco campos.
O código de barras não tem máscara e volta só com os dígitos.
