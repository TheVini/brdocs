# Telefone

O telefone brasileiro tem o **DDD** (código de área, 2 dígitos) seguido do
número do assinante:

| Tipo | Número | Começa com | Exemplo |
|---|---|---|---|
| Celular | 9 dígitos | `9` | `(11) 99999-9999` |
| Fixo | 8 dígitos | `2` a `5` | `(11) 3333-4444` |

O DDD tem de ser um dos 67 de [`brdocs.ddd`](../referencia.md). O código do
país `+55` é opcional; outro código de país é inválido.

!!! warning "Fonte não conferida"
    Estas regras foram **escritas de memória**. O Regulamento de Numeração da
    Anatel (Resolução 749/2022) já foi lido, mas as regras dos números de 8 e
    9 dígitos ainda não foram alinhadas a ele. A tabela de DDDs, ao
    contrário, foi conferida com o plano de códigos da mesma resolução (veja a
    docstring de `brdocs.ddd`). Se algo estiver errado, corrija com o
    texto da resolução em mãos.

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
4. **DDD.** Tem de existir em `brdocs.ddd`.
5. **Número.** Com 9 dígitos, o primeiro é `9`. Com 8, o primeiro é de `2` a
   `5` (fixo).

```python
from brdocs import telefone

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
