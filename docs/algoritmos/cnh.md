# CNH

O `pybrdocs` valida o **número de registro** da CNH: o Registro Nacional do
condutor, que o acompanha a vida toda. Ele tem **11 dígitos**: 9 de base e 2
dígitos verificadores (DV). O número do espelho e o do formulário RENACH são
outros números e não são validados aqui.

A [Resolução Contran nº 886/2021](https://www.gov.br/transportes/pt-br/assuntos/transito/conteudo-contran/resolucoes/Resolucao8862021F.pdf/@@display-file/file),
Art. 4º, diz que o registro tem "9 (nove) caracteres mais 2 (dois) dígitos
verificadores", que o DV é calculado pelo "módulo 11" e que "sempre que o
resto da divisão for 0 (zero) ou 1 (um), o dígito verificador será 0 (zero)".

!!! warning "Parte da regra sem fonte oficial"
    A resolução não traz os pesos. O cálculo abaixo segue o `validate-docbr`.
    O 1º DV bate com a frase da resolução. O **desconto** do 2º DV não tem
    fonte oficial: o `validate-docbr` o aplica e o `brutils`, na prática, não
    (a condição que escreveu nunca é verdadeira). As duas bibliotecas
    discordam em cerca de 1 a cada 11 números. Se você tiver a especificação
    do Senatran, abra uma issue.

## 1º dígito verificador

Multiplique os 9 dígitos da base pelos pesos `9 8 7 6 5 4 3 2 1` e some. O DV
é o **resto** da divisão por 11; se o resto for 10, o DV é 0. Com o número
fictício `158 813 998 30`:

| Dígito | 1 | 5 | 8 | 8 | 1 | 3 | 9 | 9 | 8 |
|---|---|---|---|---|---|---|---|---|---|
| Peso | 9 | 8 | 7 | 6 | 5 | 4 | 3 | 2 | 1 |
| Produto | 9 | 40 | 56 | 48 | 5 | 12 | 27 | 18 | 8 |

Soma = **223**; 223 % 11 = **3**. O 1º DV é **3**.

!!! note "Por que isso bate com a resolução"
    Usar o resto com os pesos 9 a 1 é o mesmo que usar 11 − resto com os
    pesos complementares 2 a 10 (cada par de pesos soma 11). Nessa forma, os
    restos 0 e 1 dão DV 0, como diz a resolução.

## 2º dígito verificador

Multiplique os mesmos 9 dígitos pelos pesos `1 2 3 4 5 6 7 8 9` e some. O DV é
o resto da divisão por 11 (e 0 se o resto for 10).

| Dígito | 1 | 5 | 8 | 8 | 1 | 3 | 9 | 9 | 8 |
|---|---|---|---|---|---|---|---|---|---|
| Peso | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
| Produto | 1 | 10 | 24 | 32 | 5 | 18 | 63 | 72 | 72 |

Soma = **297**; 297 % 11 = **0**. O 2º DV é **0**. Resultado: **15881399830**.

### O desconto

Quando o resto do 1º DV dá 10 (e o 1º DV vira 0), tira-se 2 do resto do 2º
DV, dando a volta em 11 (0 − 2 vira 9). Exemplo com a base fictícia
`795422058`: o 1º resto é 230 % 11 = 10, então o 1º DV é 0; o 2º resto é
190 % 11 = 3, e 3 − 2 = 1. Resultado: **79542205801**.

```python
from pybrdocs import cnh

cnh.is_valid("79542205801")  # True (com o desconto)
cnh.is_valid("79542205803")  # False (sem o desconto, como no brutils)
```

## Máscara e sequências repetidas

Não encontrei máscara oficial para o número de registro, então `format`
devolve os 11 dígitos juntos (e aceita a entrada com espaços). Números com
todos os dígitos iguais, como `00000000000` (que passa no cálculo), não são
aceitos, como no `validate-docbr` e no `brutils`.
