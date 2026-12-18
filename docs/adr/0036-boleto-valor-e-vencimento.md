# 0036. Boleto: ler banco, moeda, valor e vencimento com `parse`

- **Status:** Aceito
- **Data:** 2026-12-18

## Contexto

`pybrdocs.boleto` só valida a linha digitável (47 dígitos) e o código de barras
(44) de cobrança e formata a linha. Quem lida com boletos também precisa do que
está dentro dos números: banco, moeda, valor e vencimento. O Vinicius pediu
(2026-12-18) o item de validar boleto e extrair valor e vencimento.

Conferido contra `docs/arquitetura.md`, `VERSIONAMENTO.md` e os ADRs: não há
conflito. Ler campos de posição fixa não consulta serviço externo nem diz se o
boleto existe (não-objetivos), a API nova é só adição (minor), a entrada continua
estrita (ADR 0008) e nada muda em `is_valid`, `validate` e `format`.

O vencimento é a parte difícil. O código de barras traz um **fator de
vencimento** de 4 dígitos: dias desde 07/10/1997 (Santander, "Código de barras",
abril de 2025, v36). Em 22/02/2025 o fator, que chegou a 9999 em 21/02/2025,
passou a **voltar a 1000** em vez de seguir para 10000, e o ciclo se repete a
cada 9.000 dias. Logo o fator 1000 a 9999 é ambíguo: pode ser de qualquer ciclo
(2000, 2025, 2049...). Quem desfaz a ambiguidade é a data em que se olha o
boleto, e ler o relógio dentro da biblioteca quebraria a previsibilidade
(princípio 2: funções puras, a mesma entrada dá a mesma saída).

## Decisão

1. **Escopo:** só boleto **bancário** (44 e 47 dígitos), o que o módulo já
   cobre. **Arrecadação** (48 dígitos, começa com 8: contas de consumo e
   tributos) segue de fora: aceitá-la mudaria o resultado de `is_valid`
   (hoje `False`), o que o `VERSIONAMENTO.md` (seção 3.2) trata como mudança de
   comportamento, e a especificação não foi conferida nesta rodada. Fica para
   um ADR próprio. `generate` também fica de fora: não foi pedido e a API é
   pequena.
2. **Função nova:** `boleto.parse(value, *, reference) -> BoletoInfo`, no mesmo
   módulo (ADR 0003). Confere o boleto com `validate` (mesmas exceções, e o
   `TypeError` para não-`str`) e só depois lê os campos. O nome `parse` é o
   padrão do resto da biblioteca para "ler campos"; `is_valid`, `validate` e
   `format` não mudam.
3. **Retorno:** `BoletoInfo(bank, currency, amount, due_date)`, um `NamedTuple`
   (como `extrair.Match`):
   - `bank`: `str` de 3 dígitos; `currency`: `str` de 1 dígito (`"9"` é o real);
   - `amount`: `Decimal` com 2 casas (centavos exatos, nunca `float`), ou `None`
     se o campo de valor está zerado (boleto sem valor: o pagador informa);
   - `due_date`: `datetime.date`, ou `None` se o fator é `0000` (sem vencimento).
   O campo livre **não** é devolvido (cada banco o define, e traz o nosso
   número).
4. **Fator de vencimento:** data base 07/10/1997. Fator `0000`: sem vencimento.
   Fatores de 1 a 999 só existem no primeiro ciclo (até 02/07/2000). Fatores de
   1000 a 9999: `base + fator + 9000 * n`, com `n >= 0`, escolhendo o `n` cujo
   resultado fica **mais perto de `reference`**; empate vai para o ciclo mais
   novo. Assim o fator 1000 é 03/07/2000, 22/02/2025 ou 14/10/2049.
5. **`reference` é obrigatório e só por nome** (`date`, sem padrão), em vez de
   `date.today()` escondido: a função fica pura e testável, e quem usa decide
   (hoje, a data de emissão, a data do arquivo). `datetime` também serve (é um
   `date`). Outro tipo lança `TypeError`. Perto do fim do calendário, se o ciclo
   passar de `9999-12-31`, vale o anterior.
6. **Fonte:** o fator, a data base, o reinício em 22/02/2025 e o valor zerado
   com 10 zeros vêm do Santander (acima); o `0000` como "sem fator" e o valor
   zerado vêm da especificação da Caixa. **A regra do ciclo mais próximo é do
   projeto**: não foi achada uma regra oficial pública (a Febraban só publica o
   padrão para associados). A Convergência Digital cita 13/10/2049 como a
   próxima mudança; pela conta (22/02/2025 = 1000, +1 por dia, máximo 9999), 13/10/2049 é o
   último dia com 9999 e o 1000 volta em 14/10/2049. Se a Febraban confirmar
   outra data, o cálculo muda numa minor, como os feriados (ADR 0020).
7. Complexidade (ADR 0010): O(1) em tempo e espaço; a escolha do ciclo é
   aritmética de inteiros, sem laço. Documentada na `Note:` e em
   `docs/arquitetura.md`.
8. A linha de comando fica para outro PR (uma mudança por PR).

## Consequências

- Quem usa passa `reference=date.today()` para o caso comum. Com ela dentro de
  meio ciclo (4.500 dias) do vencimento real, o resultado é exato; um boleto
  vencido há mais de 12 anos lido hoje cai no ciclo errado. É uma limitação da
  própria numeração, não da biblioteca.
- `parse` não diz se o boleto venceu, existe ou foi pago, e o vencimento é só
  uma data (a leitura do banco decide a tolerância de pagamento).
- Tipos novos na API pública (`BoletoInfo`, `parse`): travados em
  `tests/test_api.py` e `tests/typing/`.
- O valor e o vencimento de um boleto real são dado financeiro de alguém:
  a biblioteca não registra nem envia nada; os testes só usam números montados
  por funções de teste, nunca boletos reais.
