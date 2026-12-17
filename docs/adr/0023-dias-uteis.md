# 0023. Dias úteis em módulo próprio, só com feriados legais

- **Status:** Aceito (a frase sobre dias extras foi alterada pelo [0027](0027-dias-uteis-pontos-facultativos.md))
- **Data:** 2026-12-17

## Contexto

Quem usa `pybrdocs.feriados` costuma querer o próximo dia útil e a contagem de
dias úteis (prazos, vencimentos). O ADR 0020 deixou o módulo de feriados só
com feriados e fora dele os pontos facultativos (Carnaval, Corpus Christi),
que bancos e muitos órgãos tratam como dias sem expediente. Qualquer função de
dia útil precisa escolher o que é "útil". O Vinicius pediu, em 2026-12-17, o
item de dias úteis da lista de prioridades, só com feriados nacionais e as
UFs já modeladas.

## Decisão

- Um módulo novo, `pybrdocs.dias_uteis`, que importa de `pybrdocs.feriados`. O
  `feriados` não muda e continua só com feriados (ADR 0020).
- Dia útil é de segunda a sexta e fora de `feriados.holidays` (nacionais e,
  com `uf=`, os da UF). Carnaval, Cinzas e Corpus Christi **não** entram, como
  em `feriados`; quem precisa deles os soma por fora a partir de
  `feriados.easter` (menos 47 dias para a terça de Carnaval, mais 60 para
  Corpus Christi), o que o guia mostra. Sem parâmetro de dias extras, para
  manter a API pequena (o ADR 0027 depois acrescentou `optional_days=True`,
  que os trata como não úteis; o padrão segue sendo este).
- Quatro funções, todas com `uf` só por nome: `is_business_day`,
  `next_business_day`, `add_business_days` (andar `days` dias úteis, para trás
  se negativo; o dia de partida não conta) e `count_business_days` (de `start`
  incluído até `end` excluído, como `range`).
- Mesmos anos e mesmos erros de `feriados`: fora de 2003 a 9999, ou com UF sem
  feriados modelados, lança `ValueError`; tipo errado, `TypeError`. O ano é
  conferido mesmo num fim de semana, para o erro não depender do dia da semana.
- Complexidade (ADR 0010): `is_business_day` e `next_business_day` são O(1);
  `count_business_days` é O(y), com y = anos do intervalo (no máximo 7.997),
  por aritmética de semanas, sem laço sobre os dias; `add_business_days` é
  O(n) com n = `abs(days)`, **limitado a 10.000** (cerca de 40 anos; 50 ms
  medidos). Passar do limite lança `ValueError`. O limite existe para não
  haver laço sem teto sobre a entrada.

## Consequências

- Quem usa tem o próximo dia útil e a contagem sem outra biblioteca, mas só
  com a definição legal de feriado. O resultado vale para quem é bancário só
  depois de somar o Carnaval e o Corpus Christi.
- `uf=` só funciona nas UFs de `feriados.SUPPORTED_UFS`; as outras lançam
  `ValueError` até entrarem em `feriados`. Quando entrarem, a resposta de
  `dias_uteis` muda junto, como versão minor (ADR 0020).
- Feriado municipal e mudança pontual de data por decreto (como as de Goiás)
  ficam de fora. Se um feriado mudar de lei, os anos afetados mudam na versão
  seguinte.
