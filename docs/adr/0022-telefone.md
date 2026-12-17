# 0022. Telefone brasileiro: validar, formatar e gerar, com entrada própria

- **Status:** Aceito
- **Data:** 2026-12-17

## Contexto

O Vinicius aprovou, na lista de prioridades de 2026-12-17, um módulo de
telefone completo, aproveitando o `ddd` e o `ddi` que já existem (ADR 0017).
Telefone não é documento de identificação, mas tem formato regulado pela
Anatel e é dado que quem valida CPF e CEP quase sempre valida junto.

Dois pontos pedem decisão:

1. **A entrada.** O ADR 0008 só aceita dígitos, espaço, tab, espaço não
   separável, `.`, `-` e `/`. Telefone chega como `(11) 99999-9999` e
   `+55 11 99999-9999`, com `(`, `)` e `+`, que o ADR 0008 recusa. O Vinicius
   escolheu, em 2026-12-17, aceitá-los **só no telefone**.
2. **A fonte.** O Regulamento de Numeração da Anatel (Resolução 749/2022) não
   pôde ser baixado: o site pede captcha. As regras abaixo foram escritas de
   memória e estão sinalizadas como tal (princípio 1 de `arquitetura.md`).

## Decisão

- Um módulo, `pybrdocs.telefone`, com `is_valid`, `validate`, `format`,
  `generate` e `to_e164`. Cumpre `Document` e `GeneratableDocument` e entra em
  `DOCUMENTS` e `GENERATABLE`.
- Só números do **Brasil**: DDD de `pybrdocs.ddd`, mais celular de 9 dígitos
  (começa com 9) ou fixo de 8 (começa de 2 a 6; era 2 a 5 até a conferência com a Resolução 749/2022, art. 11). `+55` é opcional; outro código
  de país é inválido. Sem `+`, o `55` só é código de país com 12 ou 13
  dígitos, o que não se confunde com o DDD 55 (RS).
- Fora do escopo: números de outros países, o zero de discagem e a operadora,
  números não geográficos (`0800`, `0300`, `4004`...), códigos curtos (`190`)
  e a conferência da faixa de cada operadora. Telefone de outros países seria
  reimplementar o `libphonenumber`.
- Entrada própria: o módulo tem a sua expressão regular, com `(`, `)` e `+`
  além dos caracteres do ADR 0008, e o mesmo limite de 64 caracteres, conferido
  antes de qualquer varredura. Regras de estrutura: o `+` só no início (depois
  de espaços) e, no máximo, um par de parênteses em volta do DDD. A classe de
  caracteres é simples, sem repetição aninhada, então não há ReDoS.
  `_utils.is_well_formed` e `check_input` não mudam, e os outros módulos
  continuam estritos.
- `validate` devolve os 10 ou 11 dígitos nacionais; `format` dá
  `(11) 99999-9999` ou `(11) 3333-4444`; `to_e164` dá `+5511999999999`.
- `generate(masked=False, rng=None, *, mobile=True)`: celular por padrão, fixo
  com `mobile=False`. O DDD sai da tabela de `ddd`.
- As mensagens de erro nunca repetem a entrada (ADR 0006).

## Consequências

- Quem usa passa a validar telefone sem outra biblioteca, mas só números
  brasileiros comuns; o resto precisa de outro pacote.
- As regras de 8 e 9 dígitos e das faixas iniciais precisam ser conferidas no
  Regulamento de Numeração. Se algo estiver errado, corrigir é "Corrigido" no
  CHANGELOG.
- Telefone aceita `(`, `)` e `+`, e os outros módulos não: a regra estrita do
  ADR 0008 segue valendo para todo documento. Um módulo novo que queira uma
  exceção precisa de ADR próprio.
