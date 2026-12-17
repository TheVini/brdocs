# Dias úteis

Um dia é **útil** quando cai de segunda a sexta e não é feriado. Os feriados
vêm de [`pybrdocs.feriados`](feriados.md) (nacionais e, com `uf=`, os da UF);
por isso valem os mesmos anos, de 2003 a 9999, e a mesma ressalva: se uma lei
mudar um feriado, uma versão nova muda a resposta.

| Função | O que faz | Custo |
|---|---|---|
| `is_business_day(dia)` | Diz se o dia é útil. | O(1) |
| `next_business_day(dia)` | Primeiro dia útil depois do dia. | O(1) |
| `add_business_days(dia, n)` | Anda `n` dias úteis (para trás, se negativo). O dia de partida não conta. | O(n), com n até 10.000 |
| `count_business_days(início, fim)` | Dias úteis de `início` até `fim`, sem o `fim`. | O(anos do intervalo) |

```python
from datetime import date

from pybrdocs import dias_uteis

dias_uteis.next_business_day(date(2026, 12, 24))  # 25 é feriado, 26 é sábado
# datetime.date(2026, 12, 28)
```

## Como a contagem fica rápida

`count_business_days` não olha dia por dia. O total de dias do intervalo se
divide em semanas inteiras (5 dias úteis cada) mais uma sobra de até 6 dias,
que se confere um a um. Depois, para cada ano do intervalo, tira os feriados
que caem em dia de semana. Dá para contar de 2003 a 9999 em cerca de 40 ms.

`add_business_days` anda um dia por vez e para na quantidade pedida. Por isso
tem um limite de 10.000 dias úteis (cerca de 40 anos), que custam uns 50 ms.

## O que não conta

- **Carnaval, Quarta-feira de Cinzas e Corpus Christi:** são pontos
  facultativos, não feriados por lei federal (ADR 0020 e ADR 0023). Quem os
  trata como dia sem expediente soma-os por fora, a partir de
  `feriados.easter`.
- **Feriados municipais** e mudanças de data por decreto num ano só (como a
  de Goiás) não são modelados.
- **Expediente de cada órgão ou banco:** o módulo só aplica a regra acima.
