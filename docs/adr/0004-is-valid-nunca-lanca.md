# 0004. `is_valid` nunca lança; `format` lança

- **Status:** Aceito
- **Data:** 2026-12-15

## Contexto

Validar é uma pergunta ("isto é um CPF?"); a resposta para lixo é "não".
Formatar uma entrada inválida é erro de uso e precisa aparecer.

## Decisão

`is_valid(value: object) -> bool` aceita qualquer objeto e retorna `False`
para tudo que não for um documento válido, sem lançar. `format` lança
`ValueError` para tamanho errado e `TypeError` para não-`str`. `format` não
confere os dígitos verificadores.

## Consequências

`is_valid` serve direto em filtros e validadores. Um erro de tipo do
chamador passa calado em `is_valid`; é o preço da simplicidade. Quem precisa
de "por que é inválido" terá, no futuro, uma função separada.
