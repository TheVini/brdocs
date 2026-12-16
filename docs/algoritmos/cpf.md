# CPF

O CPF tem 11 dígitos: 9 de base e 2 dígitos verificadores (DV), calculados
pelo **módulo 11**.

!!! info "Fonte"
    A Receita Federal não publica uma especificação técnica do cálculo do DV
    do CPF. O algoritmo abaixo é o de domínio público, usado pelos sistemas da
    própria Receita.

## Primeiro DV

Multiplique os 9 dígitos da base pelos pesos de **10 a 2** e some. Com o CPF
fictício `158.813.998-03`:

| Dígito | 1 | 5 | 8 | 8 | 1 | 3 | 9 | 9 | 8 |
|---|---|---|---|---|---|---|---|---|---|
| Peso | 10 | 9 | 8 | 7 | 6 | 5 | 4 | 3 | 2 |
| Produto | 10 | 45 | 64 | 56 | 6 | 15 | 36 | 27 | 16 |

Soma = **275**. O DV é o resto de `(soma × 10) ÷ 11`, e vira 0 quando o resto é
10: (275 × 10) % 11 = **0**.

## Segundo DV

Repita com os 9 dígitos **mais o primeiro DV**, com pesos de **11 a 2**. A soma
dá **327**, e (327 × 10) % 11 = **3**.

Resultado: **158.813.998-03**.

## Sequências repetidas

CPFs com todos os dígitos iguais, como `111.111.111-11`, passam no cálculo,
mas não são emitidos pela Receita. A biblioteca os considera inválidos.

## Limitação do algoritmo { #limitacao }

Como o resto 10 vira DV 0, dois restos diferentes (0 e 10) dão o mesmo DV. Por
isso, raramente, trocar **um** dígito da base gera outro CPF válido, e o erro
de digitação passa despercebido. Isso é do próprio algoritmo do CPF, não da
biblioteca: os testes de propriedade (hypothesis) encontraram um caso concreto,
que está documentado nos testes.
