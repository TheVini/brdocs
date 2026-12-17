# CNS (Cartão Nacional de Saúde)

O CNS, o "Cartão SUS", tem **15 dígitos** e dois tipos, que se reconhecem pelo
primeiro dígito:

- **definitivo** (começa com **1** ou **2**): os 11 primeiros dígitos são o
  PIS/NIT da pessoa, seguidos de `000` ou `001` e de 1 dígito verificador (DV);
- **provisório** (começa com **7**, **8** ou **9**): vale quando a soma dos 15
  dígitos, multiplicados pelos pesos de 15 a 1, é divisível por 11.

O cálculo vem do documento
["Algoritmos Aplicativo de carga SIB-XML"](https://www.gov.br/ans/pt-br/arquivos/assuntos/espaco-da-operadora-de-plano-de-saude/aplicativos-ans/sib/sibalgoritmosxml1002072026.pdf),
da ANS, que traz o código das duas formas.

!!! warning "Parte da regra sem fonte oficial"
    O documento da ANS não diz que o primeiro dígito deve ser 1, 2, 7, 8 ou
    9, nem traz máscara. Essas duas partes seguem o `validate-docbr`. Não
    encontrei uma especificação do Ministério da Saúde ou do DataSUS. Se você
    tiver, abra uma issue.

## CNS definitivo

Multiplique os 11 primeiros dígitos (o PIS) pelos pesos `15 14 13 ... 5` e
some. O DV é `11 - (soma % 11)`, com 11 virando 0. Os dígitos 12 a 14 são
`000`. Com o PIS fictício `10000000008`:

| Dígito | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 8 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Peso | 15 | 14 | 13 | 12 | 11 | 10 | 9 | 8 | 7 | 6 | 5 |

Soma = 15 + 40 = **55**; 55 % 11 = 0; DV = 11 → **0**. Resultado:
**100000000080000**.

### Quando o DV daria 10

Se `11 - resto` der 10, soma-se 2 à soma, recalcula-se o DV e os dígitos 12 a
14 passam a ser `001`. Com o PIS fictício `10000000006`: soma = 15 + 30 = 45,
resto 1, DV 10. Soma 2: 47, resto 3, DV 8. Resultado: **100000000060018**.

## CNS provisório

Os 15 dígitos, com os pesos `15 14 13 ... 1`, devem somar um múltiplo de 11. O
último dígito (peso 1) completa a soma. Se isso exigisse o dígito 10, o `generate`
sorteia outro número.

```python
from pybrdocs import cns

cns.is_valid("158 8139 9869 0000")  # True (definitivo)
cns.format("158813998690000")  # '158 8139 9869 0000'
```

## Máscara

Não há máscara oficial. `format` usa `000 0000 0000 0000`, a do `validate-docbr`.
