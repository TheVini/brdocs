# Certidão (matrícula de 32 dígitos)

Desde 2010 toda certidão do Registro Civil das Pessoas Naturais (nascimento,
casamento, óbito e as demais) traz uma **matrícula** de 32 dígitos. Por isso o
módulo `certidao` vale para todas elas, não só para a de nascimento.

O [Provimento CNJ nº 149/2023](https://www.legjur.com/legislacao/art/out_2026020900001492023-473),
Art. 473 (na redação do Provimento 182/2024), define os campos:

| Posições | Campo | Observação |
|---|---|---|
| 1 a 6 | Código nacional da serventia (CNS do cartório) | |
| 7 e 8 | Código do acervo | `01` é o acervo próprio |
| 9 e 10 | Código do serviço | sempre `55` (registro civil) |
| 11 a 14 | Ano do registro | |
| 15 | Tipo do livro | 1 nascimento, 2 casamento, 3 casamento religioso, 4 óbito, 5 natimorto, 6 proclamas, 7 demais atos |
| 16 a 20 | Número do livro | |
| 21 a 23 | Número da folha | |
| 24 a 30 | Número do termo | |
| 31 e 32 | Dígitos verificadores (DV) | |

O `pybrdocs` confere o tamanho, o código `55`, o tipo do livro (1 a 7) e os DVs.

!!! warning "Cálculo do DV sem fonte oficial"
    O CNJ e a Arpen publicam um programa que calcula o DV, não o algoritmo. O
    cálculo abaixo segue o `validate-docbr`, a única implementação aberta que
    encontrei, e **não foi conferido** com uma segunda biblioteca nem com uma
    certidão real. Se você tem a especificação do CNJ, ou uma certidão que o
    `pybrdocs` recuse, abra uma issue (sem expor dados pessoais).

## 1º dígito verificador

Multiplique os 30 primeiros dígitos pelos pesos `2 3 4 5 6 7 8 9 10 0 1`, que se
repetem até o fim (2, 3, ..., 10, depois 0 e 1, e de novo 2, 3...), e some. O DV é
o resto da divisão por 11; se o resto for 10, o DV é 1.

Com a matrícula fictícia `104539.01.55.2013.1.00012.021.0000123-21`, a soma
dá **288**; 288 % 11 = **2**. O 1º DV é **2**.

## 2º dígito verificador

Acrescente o 1º DV à base (31 dígitos) e use os pesos `1 2 3 4 5 6 7 8 9 10 0`,
que também se repetem. O DV é o resto da divisão por 11, e 1 se o resto for 10.
No exemplo, a soma dá **309**; 309 % 11 = **1**. Resultado: **21**.

```python
from pybrdocs import certidao

certidao.is_valid("104539.01.55.2013.1.00012.021.0000123-21")  # True
certidao.format("10453901552013100012021000012321")
# '104539.01.55.2013.1.00012.021.0000123-21'
```

## Máscara

Não há máscara oficial. `format` separa os campos oficiais com pontos e põe um
hífen antes dos DVs, como o `validate-docbr`.
