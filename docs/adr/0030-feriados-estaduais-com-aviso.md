# 0030. Feriados estaduais com aviso: Goiás e Santa Catarina

- **Status:** Aceito (complementa o [0020](0020-feriados-por-regra.md))
- **Data:** 2026-12-17

## Contexto

A regra de trabalho dos feriados estaduais era "só com lei confirmada em fonte
oficial". Faltavam AL, AP, GO, MT, PE, PR, RR, SC e TO. A pesquisa de
2026-12-17 achou lei confirmada só para Pernambuco (art. 49 da Lei 16.241/2017,
já incluído). O Vinicius pediu para colocar as outras UFs "com aviso", mas só
as que têm data real conhecida.

## Decisão

- **Goiás entra.** A lei está confirmada: art. 269, II, "a" e "c", da Lei
  20.756/2020 (26/7 e 28/10), lida no PDF do Estatuto. O que fica de **aviso**
  é a data: o § 1º deixa o governador transferir os dois por decreto, e ele o
  faz todo ano. É o mesmo modelo do Acre: datas fixas da lei, sem modelar a
  transferência, com o aviso no docstring, no guia e no CHANGELOG. A alínea de
  24/10 (Goiânia) não entra, porque não li o texto vigente depois da Lei
  21.682/2022.
- **Santa Catarina entra por uma fonte oficial secundária.** O texto da Lei
  17.335/2017 **não** foi baixado; a regra "o feriado de 11 de agosto fica
  transferido para o domingo subsequente" vem do calendário anual do governo
  (notícias da Secretaria da Fazenda de 2020 e 2021), que cita a lei. Isso
  **abre uma exceção** à regra "só com lei confirmada": a lei existe e é citada
  por fonte oficial, mas o módulo não leu o texto. A data cai sempre num
  domingo, então não muda nenhum dia útil. Modelada por
  `_STATE_SUNDAY` (primeiro domingo em ou depois do dia de origem).
- **Ficam de fora**, sem inventar data: PR (a Lei 18.384/2014 revogou o 19/12),
  TO (a Lei 2.013/2009 tirou o 18/3 do calendário de feriados; não achei lei
  para outra data), MT (só o 20/11, hoje nacional), AL, AP e RR (sem lei fixa
  achada em fonte oficial). O motivo e o que falta estão em
  `docs/algoritmos/feriados.md` e no `README_DETAILED.md`.
- Em qualquer UF, uma regra que se apoia em fonte secundária ou em data sujeita
  a decreto leva aviso nos mesmos lugares (docstring, guia, CHANGELOG).

## Consequências

- Mais duas UFs (GO e SC) em `SUPPORTED_UFS`; só adição, versão minor.
- Quem usa Goiás precisa conferir o decreto do ano; o aviso está na
  documentação. Se o texto da Lei 17.335 mostrar outra regra, corrigir é
  mudança de dado (minor), como no ADR 0020.
- A conferência com a `holidays` tem exceções documentadas (24/10 de GO,
  28/10 de GO que ela não traz, 25/11 de SC).
