# 0039. Boleto de arrecadação num módulo próprio

- **Status:** Aceito
- **Data:** 2026-12-18

## Contexto

O Vinicius pediu (2026-12-18) o boleto de arrecadação: contas de consumo e
tributos, com linha digitável de 48 dígitos e código de barras de 44 que começa
com 8. O ADR 0036 deixou esse boleto de fora e reservou um ADR próprio, porque
`boleto.is_valid` hoje devolve `False` para ele e a seção 3.2 do
`VERSIONAMENTO.md` trata mudar o resultado de uma função existente como mudança
de comportamento.

Conferido contra `docs/arquitetura.md`, `VERSIONAMENTO.md` e os ADRs: ler e
conferir dígitos não consulta serviço externo nem diz se o boleto existe
(não-objetivos), e a entrada continua estrita (ADR 0008: 48 dígitos com
separadores cabem em 64 caracteres).

Ao contrário do boleto de cobrança, a fonte é pública: a Febraban publica o
"Layout Padrão de Arrecadação/Recebimento com Utilização do Código de Barras"
(versão 8, 11/05/2026, seções 04, 07 e 09).

## Decisão

1. **Módulo novo `pybrdocs.boleto_arrecadacao`** (ADR 0003: um módulo por
   documento), em vez de aceitar 48 dígitos em `pybrdocs.boleto`. Assim
   `boleto.is_valid`, `validate`, `format` e `parse` não mudam (nada de
   `False` virar `True`), e o aviso "arrecadação não é suportada" de `boleto`
   continua certo; passa a apontar para o módulo novo. É só adição (minor).
2. **API:** `is_valid` (nunca lança), `validate` (devolve os dígitos; mesmas
   exceções do `boleto`), `format` (linha digitável em 4 blocos
   `00000000000-0`; o código de barras volta só com os dígitos) e `parse`.
   Cumpre o contrato `Document`; não tem `generate` (como o `boleto`).
3. **Regras:** produto `8`; o identificador de valor (3ª posição) é `6` ou `7`
   (DV pelo módulo 10) ou `8` ou `9` (módulo 11); o DV geral (4ª posição) é
   calculado sobre as 43 outras posições e cada bloco da linha tem o seu DV
   pelo mesmo módulo. O módulo 11 é o da Febraban para arrecadação: resto 0 ou 1
   dá DV 0 e resto 10 dá DV 1, **diferente** do boleto de cobrança (em que o
   DV 0 vira 1). Identificador fora de 6 a 9 é `InvalidFormat`.
4. **`parse(value) -> ArrecadacaoInfo(segment, value_id, amount)`**, `NamedTuple`.
   `amount` é `Decimal` em reais só com `value_id` 6 ou 8 e campo não zero; com
   7 ou 9 o número é valor de referência (não são reais) e vem `None`. Não
   devolve a empresa (4 dígitos da Febraban ou 8 do CNPJ, e o número não diz
   qual) nem o campo livre, e **não lê o vencimento**: quando existe, está no
   início do campo livre em AAAAMMDD, mas a posição depende da empresa. Por isso
   `parse` não pede data de referência (ao contrário do ADR 0036).
5. **Segmento não é conferido** contra a lista (1 a 7 e 9): a Febraban pode criar
   códigos, e rejeitar um válido seria pior que aceitar um desconhecido.
6. Complexidade (ADR 0010): O(1) em tempo e espaço, entrada limitada a 64
   caracteres antes de varrer; documentada na `Note:` e em `docs/arquitetura.md`.
7. A linha de comando fica para outro PR (uma mudança por PR).

## Consequências

- Quem lida com os dois boletos chama `boleto` ou `boleto_arrecadacao` conforme o
  primeiro dígito; a biblioteca não escolhe sozinha.
- **O que não foi conferido:** a especificação não traz exemplo completo
  confiável. Os vetores de teste são o exemplo de outra implementação
  (`febraban-barcode`, 44 e 48 dígitos) e os exemplos de módulo 10 e 11 da
  Febraban; os demais números são montados por funções de teste. Nenhum boleto
  real é usado (LGPD).
- Tipos novos na API pública (`ArrecadacaoInfo`, `parse`): travados em
  `tests/test_api.py` e `tests/typing/`.
