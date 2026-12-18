# Boleto de arrecadação

O `pybrdocs.boleto_arrecadacao` valida os dois números que identificam um boleto
de arrecadação (contas de consumo e tributos, o "convênio"):

- a **linha digitável**, com **48 dígitos**, que se digita no internet banking;
- o **código de barras**, com **44 dígitos**, que o leitor óptico lê.

Os dois **começam com 8**. Os de cobrança bancária (44 e 47 dígitos) ficam no
módulo [`boleto`](boleto.md): cada módulo só aceita o seu.

!!! note "Fonte"
    [Layout Padrão de Arrecadação/Recebimento com Utilização do Código de Barras](https://cmsarquivos.febraban.org.br/Arquivos/documentos/PDF/Layout%20-%20C%C3%B3digo%20de%20Barras%20-%20Vers%C3%A3o%208%20-%2011_05_2026.pdf),
    da Febraban, versão 8 (seções 04, 07 e 09). O layout não traz um exemplo
    completo confiável: o exemplo de teste vem do README do pacote
    [`febraban-barcode`](https://pypi.org/project/febraban-barcode/0.3.5/), outra
    implementação, e bate com as regras abaixo.

!!! note "O que não é conferido"
    `is_valid` e `validate` só conferem o tamanho, o produto 8, o identificador
    de valor e os dígitos verificadores. Nada olha o segmento (a Febraban define
    1 a 7 e 9, mas pode criar outros), a empresa nem o campo livre, e nenhuma
    função diz se o boleto existe, venceu ou foi pago.

## Código de barras (44 dígitos)

| Posições | Campo |
|---|---|
| 1 | Produto (sempre 8) |
| 2 | Segmento (1 prefeituras, 2 saneamento, 3 energia e gás, 4 telecomunicações, 5 órgãos governamentais, 6 carnês, 7 multas de trânsito, 9 uso do banco) |
| 3 | Identificador de valor (6, 7, 8 ou 9) |
| 4 | Dígito verificador geral (DV) |
| 5 a 15 | Valor, 11 dígitos |
| 16 a 44 | Empresa ou órgão (4 dígitos da Febraban, ou 8 do CNPJ) e campo livre |

O **identificador de valor** diz o que o campo valor significa e qual módulo
calcula os DVs:

| Identificador | Valor | Módulo |
|---|---|---|
| 6 | efetivo (reais, centavos nos 2 últimos dígitos) | 10 |
| 7 | de referência (não são reais) | 10 |
| 8 | efetivo | 11 |
| 9 | de referência | 11 |

O DV geral é calculado sobre as **43 posições** sem o próprio DV.

## Linha digitável (48 dígitos)

São 4 blocos: cada um tem 11 dígitos do código de barras (sem o DV geral, em
ordem) e depois o seu DV, pelo mesmo módulo do identificador de valor. A linha
confere os 4 DVs e, com os blocos juntos, o DV geral.

## Os dois módulos

**Módulo 10:** multiplique os dígitos por 2, 1, 2, 1... da **direita para a
esquerda**, some os **algarismos** de cada produto (18 vira 1 + 8) e o DV é
`10 - (soma % 10)`, ou 0 se o resto for 0. Exemplo da Febraban: `01230067896` dá
soma 37, DV **3**.

**Módulo 11:** pesos 2 a 9, repetidos, da direita para a esquerda. O DV é
`11 - (soma % 11)`, com **resto 0 ou 1 dando DV 0** e resto 10 dando DV 1.
Exemplo da Febraban: `01230067896` dá soma 176, DV **0**. Atenção: no boleto de
cobrança o DV 0 vira 1; aqui não.

## Exemplo

Linha digitável `84670000000-9 10991042202-0 31231000000-4 00000054321-5`
(segmento 4, identificador 6, módulo 10, DVs dos blocos 9, 0, 4 e 5, DV geral 7):

```python
from pybrdocs import boleto_arrecadacao

boleto_arrecadacao.is_valid(
    "84670000000-9 10991042202-0 31231000000-4 00000054321-5"
)  # True
boleto_arrecadacao.format("846700000009109910422020312310000004000000543215")
# '84670000000-9 10991042202-0 31231000000-4 00000054321-5'
```

## Máscara

`format` devolve a linha digitável em 4 blocos, cada um com o DV depois do
hífen. O código de barras não tem máscara e volta só com os dígitos.

## Valor (`parse`)

`boleto_arrecadacao.parse(valor)` confere o boleto como `validate` e devolve um
`ArrecadacaoInfo(segment, value_id, amount)`:

```python
boleto_arrecadacao.parse("84670000000109910422023123100000000000054321")
# ArrecadacaoInfo(segment='4', value_id='6', amount=Decimal('10.99'))
```

- `amount` é `Decimal` em reais só com identificador 6 ou 8. Com 7 ou 9 o número
  é valor de referência e `amount` é `None`; com o campo zerado o pagador
  informa o valor, e também é `None`.
- O **vencimento não é lido**: quando existe, está no início do campo livre em
  AAAAMMDD, mas a posição do campo livre depende da empresa (4 ou 8 dígitos de
  identificação). Por isso `parse` não pede data de referência, ao contrário do
  [`boleto.parse`](boleto.md).

## Complexidade

Tempo e espaço O(1): a entrada é recusada acima de 64 caracteres antes de
qualquer varredura e o cálculo percorre no máximo 48 dígitos.
