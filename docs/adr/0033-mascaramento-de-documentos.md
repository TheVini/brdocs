# 0033. Mascaramento de CPF e CNPJ em módulo próprio

- **Status:** Aceito
- **Data:** 2026-12-18

## Contexto

`docs/arquitetura.md` listava "Mascarar ou anonimizar" entre os não-objetivos,
com a ressalva de que "pode virar um módulo próprio no futuro, mas não é
validação". Quem usa a biblioteca precisa de uma forma segura de mostrar um
CPF ou CNPJ em log, relatório ou tela sem expor o número inteiro (LGPD), e hoje
cada projeto reescreve o fatiamento à mão, cada um com um padrão diferente.

O CPF é dado pessoal. O CNPJ de uma pessoa jurídica não é, mas o de MEI e de
empresário individual identifica uma pessoa física, então o tratamento é o
mesmo.

## Decisão

1. Criar o módulo `pybrdocs.mascara`, **fora** de `DOCUMENTS` e do contrato
   `Document` (como `nome`, ADR 0018 e `meses`, ADR 0017): não valida nem gera.
   Os módulos dos documentos não mudam.
2. Uma única função, `mask(value)`. Pelo tamanho, 11 caracteres são um CPF e
   14 são um CNPJ (numérico ou alfanumérico); não há ambiguidade.
3. Padrão (o caractere oculto é sempre `*`, e a pontuação é sempre posta):
   - CPF: oculta os 3 primeiros e os 2 últimos dígitos:
     `158.813.998-03` vira `***.813.998-**`.
   - CNPJ: oculta os 5 primeiros e os 2 últimos caracteres:
     `12.ABC.345/01DE-35` vira `**.***.345/01DE-**`.
   Ficam visíveis 6 dígitos do CPF e 7 caracteres do CNPJ. Os dois ocultam também os
   dígitos verificadores, por costume e para não passar a ideia de que o
   número foi conferido.
4. Não confere os dígitos verificadores: mascarar um valor inválido também
   serve para log. Quem precisa dessa garantia chama `is_valid` antes.
5. Mesmas regras de entrada dos documentos (ADR 0008): só `str`, só caracteres
   de máscara, no máximo 64. `TypeError` para não-`str`; `ValueError`
   (`InvalidLength` ou `InvalidFormat`) para o resto, sem repetir o valor
   (ADR 0006). Uma entrada que já está mascarada (`*`) é recusada, não repetida.
6. Complexidade O(1) em tempo e espaço, pelo mesmo motivo de `is_valid`.
7. Atualiza o não-objetivo em `docs/arquitetura.md`: mascarar passa a ser
   objetivo só para CPF e CNPJ. Anonimizar de verdade (hash, pseudonimização,
   tokenização), outros documentos e mascarar texto livre seguem fora.
8. A linha de comando fica para outro PR (uma mudança por PR).

## Consequências

- API pública nova e pequena (`pybrdocs.mascara.mask`); remover custaria uma
  versão major, então o padrão de máscara passa a ser parte do contrato:
  mudar quais posições ficam visíveis é **QUEBRA**.
- Mascarar **não** é anonimizar: os dígitos verificadores saem do
  cálculo, então ocultar os 2 últimos não esconde nada de fato: só os 3
  primeiros dígitos ficam em aberto (cerca de 1.000 candidatos), e o número
  pode ser cruzado com outros dados. Serve para reduzir exposição, não para
  tornar o dado anônimo no sentido da LGPD. A documentação diz isso.
- Outros documentos (CNH, PIS, título, telefone...) podem entrar depois, cada
  um com seu padrão e seu ADR.
