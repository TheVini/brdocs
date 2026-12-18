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
    `is_valid` e `validate` só conferem o tamanho e os dígitos verificadores.
    Nenhuma função olha o campo livre (que cada banco define) nem diz se o
    boleto existe, venceu ou foi pago. Boletos de **arrecadação** (contas de
    consumo e tributos), que começam com 8, usam outro padrão e **não** são
    suportados.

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

## Valor e vencimento (`parse`)

`boleto.parse(valor, *, reference=...)` confere o boleto como `validate` e lê os
campos de posição fixa do código de barras (a linha digitável é reorganizada
antes), devolvendo um `BoletoInfo(bank, currency, amount, due_date)`:

```python
from datetime import date
from pybrdocs import boleto

linha = "10499.00127 00200.001287 70000.000128 1 10990000016000"
boleto.parse(linha, reference=date(2000, 10, 1))
# BoletoInfo(bank='104', currency='9', amount=Decimal('160.00'),
#            due_date=datetime.date(2000, 10, 10))
boleto.parse(linha, reference=date.today()).due_date  # o ciclo mais perto de hoje
```

- **Valor** (posições 10 a 19): 8 inteiros e 2 decimais, sem separador. Volta
  como `Decimal` (centavos exatos). Zeros dizem que o boleto não traz valor e
  `amount` é `None`.
- **Fator de vencimento** (posições 6 a 9): dias desde **07/10/1997**. `0000`
  quer dizer sem vencimento (`due_date` é `None`). O fator 9999 foi
  21/02/2025; em 22/02/2025 o fator **voltou a 1000** e o ciclo, de 9.000
  dias, se repete.
- **Por que `reference`:** com a volta do fator, o mesmo número é mais de uma
  data (o 1000 é 03/07/2000, 22/02/2025 e 14/10/2049). A função não lê o
  relógio, então você diz de quando olha o boleto, e vale a data do ciclo mais
  próxima dela (empate vai para o mais novo). Dentro de meio ciclo (4.500 dias)
  do vencimento real, o resultado é exato. **Essa regra de escolha é do
  projeto**: não há regra pública oficial (ADR 0036).

!!! warning "Fontes"
    O fator, a data base, o reinício e o valor zerado vêm do
    [manual de código de barras do Santander](https://cms.santander.com.br/sites/WPS/documentos/arq-cobranca-barras-port-jul22/25-05-06_134319_codigo-de+barras-santander-abril-2025-v36-ptbr.pdf)
    (abril de 2025); o `0000` como "sem fator" vem da especificação da Caixa
    citada acima. A data do próximo reinício (13/10/2049, segundo a
    [Convergência Digital](https://convergenciadigital.com.br/mercado/ti-acende-sinal-vermelho-para-evitar-apagao-em-erps-e-sistemas-bancarios-a-partir-do-dia-22-de-fevereiro/))
    é o último dia com 9999 pela nossa conta; o 1000 volta em 14/10/2049.
