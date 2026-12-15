# 0008. Entrada estrita: só caracteres de máscara e no máximo 64

- **Status:** Aceito
- **Data:** 2026-12-15

## Contexto

Até a v0.2.0, a entrada era normalizada removendo *qualquer* caractere que não
fosse dígito (ou letra, no CNPJ). Na revisão de segurança, isso mostrou dois
problemas:

1. `"<b>158.813.998-03</b>"`, `"CPF: 158.813.998-03"` e `"158.813.998-03\n"`
   eram CPFs válidos. Um sistema que validasse com `is_valid` e guardasse o
   texto original (em vez de `format(...)`) guardaria HTML, quebras de linha ou
   bytes nulos: porta para XSS armazenado e injeção em logs.
2. Não havia limite de tamanho. Uma entrada de 100 MB levava ~1 s e era
   copiada várias vezes na memória: amplificação de negação de serviço num
   formulário web.

## Decisão

A entrada só pode ter dígitos (e letras ASCII, no CNPJ), espaço, tab, espaço
não separável (comum em copiar e colar), `.`, `-` e `/`, e no máximo
`MAX_INPUT_LENGTH = 64` caracteres. Fora disso, `is_valid` retorna `False` e
`format` lança `ValueError`. A checagem fica em `_utils.is_well_formed` e
`_utils.check_input`, usadas por todos os documentos.

## Consequências

- Entradas com rótulos ("CPF: ...") ou lixo ao redor deixam de ser aceitas.
  É uma mudança de comportamento, registrada no CHANGELOG em "Segurança".
  Como o projeto está em `0.x` e a mudança fecha uma brecha, ela não passou
  por período de descontinuação.
- A validação de tamanho acontece antes de qualquer cópia: rejeitar 50 MB é
  instantâneo.
- `tests/test_security.py` cobre os casos.
