# 0020. Feriados nacionais calculados por regra, de 2003 a 9999

- **Status:** Aceito
- **Data:** 2026-12-16

## Contexto

O Vinicius pediu a lista de feriados nacionais e estaduais até o ano 9999.
Feriado não é documento; a ampliação do escopo para dados de referência
brasileiros foi aprovada por ele em 2026-12-16 e está no ADR 0017 (dados de
referência). Este ADR trata só de **como** modelar os feriados.

Uma tabela com milhares de datas seria grande e mais uma coisa a manter. As
datas saem de duas regras: a lei, que fixa o dia e o mês, e a Páscoa, que
define a Sexta-feira Santa. A lista nacional de hoje vem da Lei 662/1949 na
redação da Lei 10.607/2002, da Lei 6.802/1980, da Lei 9.093/1995 e da Lei
14.759/2023; antes de 2003 a lista era outra, e reconstituir a história
(1890, 1930, 1949...) traria regras difíceis de conferir.

## Decisão

- Um módulo, `pybrdocs.feriados`, com `holidays(year)`, `is_holiday(day)`,
  `easter(year)`, o tipo `Holiday` (`NamedTuple` com `date` e `name`) e as
  constantes `FIRST_YEAR` (2003) e `LAST_YEAR` (9999). Funções puras, sem
  tabela de datas, sem I/O, sem dependências.
- Cada feriado de data fixa guarda o primeiro ano em que vale (o Dia da
  Consciência Negra, desde 2024). A Páscoa usa o algoritmo gregoriano
  anônimo (Meeus/Jones/Butcher).
- Anos fora de 2003 a 9999 lançam `ValueError`, inclusive em `is_holiday`:
  responder `False` diria algo que o módulo não sabe. Tipo errado lança
  `TypeError`.
- Só feriados. Pontos facultativos (Carnaval, Corpus Christi) ficam de fora,
  porque não são feriados por lei federal. Municipais também ficam de fora.
- **Mudança de lei não é quebra.** Anos futuros assumem a legislação vigente
  quando a versão saiu. Quando uma lei criar, mudar ou extinguir um feriado,
  a nova versão muda a resposta para os anos afetados como versão **minor**,
  com entrada em "Alterado" no CHANGELOG citando a lei. Isso é corrigir o
  dado, não mudar a API; o VERSIONAMENTO.md passa a dizer isso.
- Os feriados estaduais entram depois, em PRs próprios, com um parâmetro
  opcional `uf=None` (só por nome), que mantém o comportamento de hoje.
- A biblioteca `holidays` (MIT) entra só no extra `dev`, para conferir as
  datas de 2003 a 2100 nos testes; a `python-dateutil`, que vem com ela,
  confere a Páscoa de 2003 a 9999. São duas implementações independentes,
  usadas por muitos projetos; o pacote publicado não as usa (ADR 0002).

## Consequências

- Qualquer ano até 9999 responde em O(1), sem tabela.
- Quem guarda o resultado de anos futuros precisa saber que ele pode mudar
  numa versão nova, se a lei mudar; o docstring do módulo e o guia avisam.
- Anos antes de 2003 não são atendidos. Se houver demanda, um ADR novo pode
  modelar a legislação antiga.
- A Sexta-feira Santa é nacional na prática (Portaria anual do governo
  federal), mas a Lei 9.093/1995 a põe entre os feriados religiosos
  municipais; o módulo segue a Portaria e sinaliza isso.
