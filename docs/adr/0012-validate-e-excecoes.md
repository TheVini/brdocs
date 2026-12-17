# 0012. `validate` e exceções que explicam a invalidez

- **Status:** Aceito
- **Data:** 2026-12-16

## Contexto

O ADR 0004 definiu que `is_valid` responde só sim ou não, e antecipou uma
função separada para quem precisa do motivo. Em formulários, "CPF inválido"
é pouco: o usuário quer saber se faltou dígito, se digitou letra ou se errou
um número. O `python-stdnum` oferece isso com `validate` e exceções
`InvalidFormat`, `InvalidLength` e `InvalidChecksum`; o `validate-docbr` e o
`brutils` não.

## Decisão

- Cada documento ganha `validate(value: str) -> str`: devolve a forma
  compacta (só dígitos; no CNPJ, caracteres em maiúsculas) ou lança uma
  exceção. `TypeError` para não-`str`, como em `format`.
- Novo módulo `pybrdocs.exceptions`, com `ValidationError(ValueError)` e as
  subclasses `InvalidFormat`, `InvalidLength` e `InvalidChecksum`. Como todas
  são `ValueError`, quem já captura `ValueError` continua funcionando.
- `format` e a checagem de entrada (ADR 0008) passam a lançar essas
  subclasses (`InvalidLength` para tamanho, `InvalidFormat` para caracteres).
  O tipo é mais específico, nunca mais geral, e as mensagens não mudam.
- As mensagens nunca repetem o valor recebido (ADR 0006).
- `is_valid` **não** é reescrita em cima de `validate`: continua sem lançar
  exceção internamente (mais rápida nas entradas inválidas e nas gigantes,
  ADR 0008) e com o código que já tem testes de mutação. Os dois caminhos
  fazem as mesmas checagens, e `tests/test_validate.py` confere com
  hypothesis que `validate` lança se e somente se `is_valid` é `False`.
- `validate` **não** entra no protocolo `pybrdocs.types.Document`: acrescentar
  um método ao protocolo quebraria quem já o implementa. Pode entrar numa major.

## Consequências

- A API cresce em uma função por documento e um módulo; é aditiva, então é
  uma versão minor.
- A lógica de validação existe em dois lugares por documento (`is_valid` e
  `validate`). O teste de equivalência é o que impede que se separem.
- Fica aberto para o futuro: `validate(value, *, alphanumeric=...)` no CNPJ,
  se for útil, seguindo o `is_valid`.
