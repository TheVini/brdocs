# 0027. Dias úteis: ponto facultativo opcional com `optional_days`

- **Status:** Aceito (altera parte do [0023](0023-dias-uteis.md))
- **Data:** 2026-12-17

## Contexto

O ADR 0023 deixou o Carnaval e o Corpus Christi de fora de `dias_uteis` e
escreveu "sem parâmetro de dias extras, para manter a API pequena"; quem
precisava deles somava por fora a partir de `feriados.easter`. O Vinicius
pediu, em 2026-12-17, um parâmetro opcional para tratar esses dois pontos
facultativos como dias não úteis. Isso **contraria uma frase do ADR 0023**, por
isso este ADR a substitui só nesse ponto; o resto do 0023 vale como está.

Conferido contra as demais regras: não é não-objetivo de
`docs/arquitetura.md`; mantém zero dependências (ADR 0002), funções puras e
a ordem de complexidade (ADR 0010); e respeita o `VERSIONAMENTO.md`, porque o
parâmetro é novo, só por nome e o padrão reproduz o comportamento de antes
(versão minor).

### Feriado e ponto facultativo

- **Feriado** é fixado em lei (ADR 0020). `pybrdocs.feriados` só lista esses.
- **Ponto facultativo** é ato do governo federal, ano a ano (Portaria do
  Ministério da Gestão e da Inovação, hoje a MGI 11.460/2025 para 2026): o
  órgão federal pode dispensar o expediente, sem ser feriado. Bancos e muitos
  órgãos o seguem na prática. A lista de `feriados` **não muda**.

### Fonte e o que foi de memória

A Portaria MGI 11.460/2025 (conferida pela [matéria da Agência Gov](https://agenciagov.ebc.com.br/noticias/202512/confira-o-calendario-oficial-de-feriados-nacionais-e-pontos-facultativos-em-2026),
não pelo texto do Diário Oficial) lista para 2026: 16 e 17 de fevereiro,
Carnaval; 18 de fevereiro, Quarta-feira de Cinzas, ponto facultativo **até as
14 horas**; 4 de junho, Corpus Christi. As datas batem com a Páscoa de 2026
(5 de abril): 48 e 47 dias antes, e 60 dias depois.

**De memória, sem fonte conferida:** que a regra "segunda e terça de Carnaval
e Corpus Christi" vale também em outros anos. É o que o governo federal
costuma publicar, mas cada portaria é anual e pode mudar. Anos fora de 2026
seguem a regra, não uma portaria.

## Decisão

- Parâmetro novo `optional_days: bool = False`, **só por nome**, nas quatro
  funções de `dias_uteis` (`is_business_day`, `next_business_day`,
  `add_business_days`, `count_business_days`). O nome é em inglês, como o
  resto do código (`uf` é a exceção por ser a sigla oficial). Preferimos
  `optional_days` a `facultativos` (português no código) e a
  `include_optional` (não diz o que é opcional). Valor que não é `bool`
  lança `TypeError`, como os demais argumentos.
- Com `True`, são **não úteis** a segunda-feira de Carnaval (Páscoa menos 48
  dias), a terça-feira de Carnaval (menos 47) e Corpus Christi (mais 60).
- **A Quarta-feira de Cinzas continua útil.** O ponto facultativo vale só até
  as 14 horas; a função diz se o dia inteiro é útil, e meio expediente é
  expediente. Quem trata a quarta como dia perdido soma-a por fora.
- **Sem conflito com o Rio de Janeiro.** A terça de Carnaval já é feriado
  estadual no RJ (Lei 5.243/2008, ADR 0020). A regra é uma união de
  conjuntos de datas, então com `uf="RJ"` o dia sai uma vez só; a diferença
  é que só a segunda de Carnaval e o Corpus Christi dependem de
  `optional_days`.
- `feriados` não muda (nem `holidays`, nem `is_holiday`): ponto facultativo
  não vira feriado.
- A CLI não expõe dias úteis; não muda.
- Complexidade (ADR 0010): continua O(1) para `is_business_day` e
  `next_business_day`, O(n) limitado a 10.000 para `add_business_days` e O(y)
  para `count_business_days`; o custo extra é um cálculo da Páscoa, O(1), por
  dia consultado (ou por ano, na contagem).

## Consequências

- Quem precisa do calendário bancário tem uma opção só, sem somar datas por
  fora (o guia deixa de ensinar essa conta).
- O padrão não muda: quem já usa `dias_uteis` obtém os mesmos resultados.
- O Dia do Servidor Público, as vésperas de Natal e Ano Novo e outros pontos
  facultativos que a portaria lista em certos anos **não** entram, porque não
  seguem uma regra estável por ano.
- Se o governo mudar a regra de Carnaval ou Corpus Christi, a resposta de
  `optional_days=True` muda como correção de dado, em versão minor (ADR 0020).
