# Telefone

O telefone brasileiro tem o **DDD** (código de área, 2 dígitos) seguido do
número do assinante:

| Tipo | Número | Começa com | Exemplo |
|---|---|---|---|
| Celular | 9 dígitos | `9` | `(11) 99999-9999` |
| Fixo | 8 dígitos | `2` a `6` | `(11) 3333-4444` |

O DDD tem de ser um dos 67 de [`pybrdocs.ddd`](../referencia.md). O código do
país `+55` é opcional; outro código de país é inválido.

!!! note "Fonte"
    As faixas vêm do [Regulamento de Numeração da Anatel](https://informacoes.anatel.gov.br/legislacao/resolucoes/2022/1641-resolucao-749)
    (Resolução 749/2022): o art. 11 destina os números de 8 dígitos de `2` a
    `6` ao fixo, e o art. 12 destina os de 9 dígitos que começam em `7`, `8` e
    `9` ao celular. O módulo aceita **só o `9`** no celular: `7` e `8` estão
    reservados na norma, mas não são emitidos. O texto lido é o compilado no
    site da Anatel; mudanças posteriores não foram conferidas. A tabela de DDDs
    foi conferida com o plano de códigos da mesma resolução (veja a docstring
    de `pybrdocs.ddd`).

## Passo a passo

1. **Entrada.** Só dígitos, espaço, tab, espaço não separável, `.`, `-`, `/`,
   `(`, `)` e `+`, com no máximo 64 caracteres. É a única exceção à
   [entrada estrita](../adr/0008-entrada-estrita.md) (ADR 0022). O `+` só vale
   no início, e os parênteses, num único par em volta do DDD.
2. **País.** Com `+`, os dois primeiros dígitos têm de ser `55`. Sem `+`, o
   `55` inicial só é código de país se o total tiver 12 ou 13 dígitos; o
   número nacional tem 10 ou 11, então `(55) 2333-4444` (DDD 55, no RS) não se
   confunde.
3. **Tamanho.** 10 ou 11 dígitos sem o `55`.
4. **DDD.** Tem de existir em `pybrdocs.ddd`.
5. **Número.** Com 9 dígitos, o primeiro é `9`. Com 8, o primeiro é de `2` a
   `6` (fixo).

```python
from pybrdocs import telefone

telefone.validate("+55 (11) 99999-9999")  # '11999999999'
telefone.format("1133334444")  # '(11) 3333-4444'
telefone.to_e164("(11) 99999-9999")  # '+5511999999999'
```

## O que não faz

- Telefones de outros países (seria reescrever o `libphonenumber`).
- O zero de discagem e a operadora (`0 15 11 ...`).
- Números não geográficos (`0800`, `0300`, `4004`...) e códigos curtos
  (`190`, `192`).
- Dizer se a linha existe ou está ativa, ou conferir a faixa de cada operadora.
