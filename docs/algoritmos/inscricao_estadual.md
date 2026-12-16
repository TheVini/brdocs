# Inscrição estadual

Cada UF tem a sua regra de tamanho, máscara e dígito verificador (DV) da
inscrição estadual (IE), então **a UF é obrigatória** e só vale por nome:

```python
from brdocs import inscricao_estadual as ie

ie.is_valid("110.042.490.114", uf="SP")  # True
ie.format("062307904 0081", uf="MG")  # '062.307.904/0081'
ie.SUPPORTED_UFS  # ('MG', 'PR', 'RJ', 'RS', 'SP')
```

Uma UF fora de `SUPPORTED_UFS` lança `ValueError`, inclusive em `is_valid`:
devolver `False` recusaria em silêncio inscrições válidas de outras UFs. Só o
`value` nunca faz `is_valid` lançar. O módulo não segue o contrato dos outros
documentos (o [ADR 0014](../adr/0014-inscricao-estadual-por-uf.md) explica por
quê). Só inscrições numéricas: a de produtor rural de SP (começa com `P`) não
é suportada.

As regras vêm dos "roteiros de crítica" das secretarias de fazenda, publicados
no Sintegra (`sintegra.gov.br/Cad_Estados/cad_UF.html`) e, para o PR, também na
[página da Fazenda do Paraná](https://www.fazenda.pr.gov.br/Pagina/calculo-digito-verificador).

!!! warning "Lacunas nas fontes"
    - **RJ:** a página do Sintegra só traz a regra do resto. Os pesos
      `2 7 6 5 4 3 2` vêm de um site independente (Buscador NCM) que diz citar o
      roteiro, e a máscara também.
    - **MG:** o roteiro não diz o que fazer quando a soma do 1º DV já é múltipla
      de 10. Aqui o DV é 0.
    - **SP:** o roteiro tem um erro de digitação no exemplo do 2º DV (escreve
      118, mas a soma é 125); vale o cálculo, que bate com o número do exemplo.

## SP (12 dígitos, `000.000.000.000`)

O 9º e o 12º dígitos são DVs. O DV é o **algarismo mais à direita** do resto
da divisão por 11 (resto 10 vira 0).

- 1º DV: os 8 primeiros dígitos pelos pesos `1 3 4 5 6 7 8 10`.
- 2º DV: os 11 primeiros dígitos pelos pesos `3 2 10 9 8 7 6 5 4 3 2`.

Exemplo `110.042.490.114`: soma 164, 164 % 11 = 10, DV 0; soma 125,
125 % 11 = 4, DV 4.

## MG (13 dígitos, `000.000.000/0000`)

Município (3 dígitos), número (6), ordem (2) e 2 DVs.

- 1º DV: ponha um `0` depois do município (`062 0 307904 00`), multiplique os 12
  dígitos por 1 e 2 alternados, **some os algarismos** de cada produto e
  subtraia da dezena exata acima. Exemplo: soma 32, 40 − 32 = **8**.
- 2º DV: os 12 dígitos (sem o `0` inserido, com o 1º DV), da direita para a
  esquerda, pelos pesos 2, 3, ..., 11 (e de novo 2, 3). Exemplo: soma 219,
  resto 10, 11 − 10 = **1**. Resto 0 ou 1 dá DV 0.

Resultado: `062.307.904/0081`.

## RJ (8 dígitos, `00.000.00-0`)

Os 7 primeiros dígitos pelos pesos `2 7 6 5 4 3 2`. Resto 0 ou 1 dá DV 0; senão,
11 − resto. Exemplo `99.999.99-3`: soma 261, resto 8, DV 3.

## PR (10 dígitos, `000.00000-00`)

- 1º DV: os 8 primeiros dígitos pelos pesos `3 2 7 6 5 4 3 2`.
- 2º DV: os 9 primeiros dígitos pelos pesos `4 3 2 7 6 5 4 3 2`.

Resto 0 ou 1 dá DV 0; senão, 11 − resto. Exemplo `123.45678-50`: soma 138,
resto 6, DV 5; soma 166, resto 1, DV 0.

## RS (10 dígitos, `000/0000000`)

Os 9 primeiros dígitos pelos pesos `2 9 8 7 6 5 4 3 2`. O DV é 11 − resto; se
der 10 ou 11, é 0. Exemplo `224/3658792`: soma 207, resto 9, DV 2.
