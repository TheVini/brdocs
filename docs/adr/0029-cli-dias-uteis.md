# 0029. Linha de comando: dias úteis como grupo de comandos

- **Status:** Aceito
- **Data:** 2026-12-17

## Contexto

`pybrdocs.dias_uteis` (ADR 0023 e 0027) responde se uma data é dia útil, acha o
próximo, soma dias úteis e conta os de um intervalo. Quem usa um `Makefile` ou
um script de shell não tem como pedir isso sem abrir o Python. O pedido é expor
essas funções na CLI (ADR 0025, 0026 e 0028), com `optional_days`.

Conferido contra as regras do projeto, ele **não contradiz** nenhuma:

- não é um não-objetivo de `docs/arquitetura.md`: é cálculo local, sem rede;
- usa só a biblioteca padrão e as funções de `dias_uteis` (ADR 0002); o limite
  de 10.000 dias úteis do ADR 0023 continua valendo;
- `VERSIONAMENTO.md`: só acrescenta um grupo de comandos e duas opções; os
  comandos, as opções, os códigos de saída e a saída dos documentos atuais não
  mudam;
- ADR 0006: nenhuma mensagem nova repete o valor recebido.

## Decisão

1. **`dias_uteis` entra como "documento" da CLI, com comandos próprios.** A
   forma `pybrdocs <documento> <comando>` não muda: `pybrdocs dias_uteis
   <comando> ...` (também `dias-uteis`). Não é um documento de verdade (não tem
   `validate`/`format`/`generate`), então fica numa constante à parte, como a
   inscrição estadual (ADR 0028), e usa só estes comandos; os de documento
   (`validar`, `formatar`, `gerar`) não valem nele, e os dele não valem nos
   outros (código 2).

   | Comando (apelido em inglês) | Função | Saída |
   |---|---|---|
   | `verificar` (`check`) | `is_business_day` | `dia útil` ou `não é dia útil` (`business day` / `not a business day`), uma linha por data; `-q` não escreve nada |
   | `proximo` (`next`) | `next_business_day` | a data, `AAAA-MM-DD` |
   | `somar` (`add`) | `add_business_days` | a data, `AAAA-MM-DD`; exige `--dias N` (`--days`), de -10000 a 10000 |
   | `contar` (`count`) | `count_business_days` | o número; recebe exatamente duas datas, início e fim (sem contar o fim, como na biblioteca) |

2. **Opções:** `--uf` (opcional aqui), com as UFs de `pybrdocs.feriados`
   (`SUPPORTED_UFS`), e `--facultativos` (`--optional-days`), que liga
   `optional_days=True` (Carnaval e Corpus Christi; ADR 0027). Cada opção só
   vale onde faz sentido: `--dias` só em `somar`, `--facultativos` só em
   `dias_uteis`, `--uf` só na inscrição estadual e em `dias_uteis`. Sem as
   opções, o resultado é o dos feriados nacionais.
3. **Datas:** só `AAAA-MM-DD`, dígitos ASCII e dois hífens (não usa
   `date.fromisoformat`, que muda de comportamento entre versões do Python).
   Anos de 2003 a 9999, como em `pybrdocs.feriados`. Como nos outros
   documentos, sem valores (ou com `-`) as datas vêm da entrada padrão, uma por
   linha, exceto em `contar`, que precisa das duas nos argumentos.
4. **Códigos de saída:** 0 tudo certo; **1** só em `verificar`, quando alguma
   data não é dia útil (o "resultado negativo", como o `validar`); **2** uso
   incorreto, **e também data inválida ou resultado fora de 2003 a 9999**.
   Assim `verificar` nunca confunde "não é dia útil" com "não é uma data". O
   erro vai para o stderr como `valor N: <motivo>` e nunca repete o valor
   (ADR 0006 e 0025). Os motivos existem nos dois idiomas (ADR 0026).
5. **Limite:** `--dias` fora de -10000 a 10000 é erro de uso (código 2), com a
   mensagem do próprio parser, antes de chamar a biblioteca (ADR 0010).
6. **Contrato público:** o grupo `dias_uteis`, os comandos e apelidos acima,
   `--dias`/`--days`, `--facultativos`/`--optional-days`, o formato da saída e
   os códigos de saída. O texto dos motivos e da ajuda não é API.

## Alternativas descartadas

- **Uma CLI à parte** (`pybrdocs-dias`): outro entry point e outra superfície
  para o mesmo pacote; o `pybrdocs <nome> <comando>` já comporta.
- **Comandos de primeiro nível** (`pybrdocs somar ...`): quebra o padrão
  `<documento> <comando>` e o ADR 0025 (descartou "comando primeiro").
- **`dias_uteis validar`/`formatar`/`gerar`:** forçar o contrato `Document` num
  módulo que não é documento criaria comandos sem sentido.
- **Data inválida com código 1:** confundiria com "não é dia útil" em
  `verificar`; ver o item 4.
- **Datas em `DD/MM/AAAA`:** ambíguas com `MM/DD` e dependentes de formato
  local; o ISO é inequívoco e ordena como texto.

## Consequências

- `--uf` passa a valer em dois documentos e `--facultativos` e `--dias`
  aparecem na ajuda de todos, mas só valem em `dias_uteis`.
- A CLI importa `pybrdocs.dias_uteis` e `pybrdocs.feriados` só quando o grupo é
  usado (ADR 0021): os outros documentos não carregam os feriados.
- O teto `_MAX_BUSINESS_DAYS` da CLI repete o de `dias_uteis`; um teste confere
  que são iguais.
- Complexidade: `verificar` e `proximo` O(1); `somar` O(d), d = `--dias` (até
  10.000); `contar` O(y), y = anos do intervalo (até 7.997); espaço O(1) em
  todos, mais O(k) datas só se contarem k valores na entrada (ADR 0010 e 0025).
