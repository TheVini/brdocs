# Feriados nacionais e estaduais

O módulo `pybrdocs.feriados` calcula os feriados nacionais (e, com `uf=`, os
estaduais) de **qualquer ano de 2003 a 9999**, sem tabela de datas: os de data fixa vêm da lei, e a
Sexta-feira Santa sai do cálculo da Páscoa.

```python
from datetime import date

from pybrdocs import feriados

feriados.is_holiday(date(2026, 4, 3))  # True (Paixão de Cristo)
feriados.easter(2026)  # datetime.date(2026, 4, 5)
for holiday in feriados.holidays(2026):
    print(holiday.date, holiday.name)
```

## De onde vem cada feriado

Conferido em 2026-12-16 nas leis do Planalto e na
[Portaria MGI 11.460/2025](https://www.in.gov.br/en/web/dou/-/portaria-mgi-n-11.460-de-29-de-dezembro-de-2025-678388627),
que lista os feriados nacionais de 2026. Os nomes são os da Portaria.

| Data | Feriado | Lei | Desde |
|---|---|---|---|
| 1º/1 | Confraternização Universal | [Lei 662/1949](https://www.planalto.gov.br/ccivil_03/leis/l0662.htm), redação da Lei 10.607/2002 | 2003 |
| Sexta antes da Páscoa | Paixão de Cristo | [Lei 9.093/1995](https://www.planalto.gov.br/ccivil_03/leis/l9093.htm), art. 2º | 2003 |
| 21/4 | Tiradentes | Lei 662/1949 | 2003 |
| 1º/5 | Dia Mundial do Trabalho | Lei 662/1949 | 2003 |
| 7/9 | Independência do Brasil | Lei 662/1949 | 2003 |
| 12/10 | Nossa Senhora Aparecida | [Lei 6.802/1980](https://www.planalto.gov.br/ccivil_03/leis/l6802.htm) | 2003 |
| 2/11 | Finados | Lei 662/1949 | 2003 |
| 15/11 | Proclamação da República | Lei 662/1949 | 2003 |
| 20/11 | Dia Nacional de Zumbi e da Consciência Negra | [Lei 14.759/2023](https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2023/lei/l14759.htm) | 2024 |
| 25/12 | Natal | Lei 662/1949 | 2003 |

!!! note "Por que começa em 2003"
    A lista de hoje é a da Lei 662/1949 na redação da
    [Lei 10.607/2002](https://www.planalto.gov.br/ccivil_03/leis/2002/l10607.htm),
    de dezembro de 2002. Antes dela as leis eram outras, e o módulo não
    reconstitui essa história: anos antes de 2003 lançam `ValueError`.

!!! warning "Anos futuros assumem a lei de hoje"
    Se uma lei nova criar ou mudar um feriado, uma versão nova do `pybrdocs`
    muda a resposta para os anos afetados (versão minor, com nota no
    CHANGELOG; ver o [ADR 0020](../adr/0020-feriados-por-regra.md)). Foi o que
    aconteceu com o 20 de novembro, que virou feriado nacional em 2024.

!!! info "Sexta-feira Santa"
    A Lei 9.093/1995 põe a Sexta-feira da Paixão entre os feriados
    **religiosos**, declarados em lei municipal. Na prática ela é feriado em
    todo o país, e a Portaria anual do governo federal a lista como feriado
    nacional; o módulo segue a Portaria.

## Feriados estaduais

Com `uf="SP"`, `holidays` e `is_holiday` somam os feriados da UF aos
nacionais. A [Lei 9.093/1995](https://www.planalto.gov.br/ccivil_03/leis/l9093.htm),
art. 1º, II, diz que o feriado civil estadual é "a data magna do Estado
fixada em lei estadual". UFs suportadas por ora: **AC, AM, BA, CE, DF, ES, GO, MA, MG, MS, PA, PB, PE, PI, RJ, RN, RO, RS, SC, SE e SP**
(`feriados.SUPPORTED_UFS`); as outras entram aos poucos. Uma UF sem regra
lança `ValueError`, como na inscrição estadual, para não devolver só os
nacionais em silêncio.

```python
feriados.is_holiday(date(2026, 9, 20))  # False
feriados.is_holiday(date(2026, 9, 20), uf="RS")  # True
feriados.holidays(2026, uf="PR")  # ValueError: UF ainda sem regra
```

| UF | Data | Feriado | Fonte |
|---|---|---|---|
| AC | 20/1 | Dia do Católico | Lei estadual 3.137/2016 (citada no decreto anual do Executivo); vale desde **2017** |
| AC | 23/1 | Dia do Evangélico | Lei estadual 1.538/2004; vale desde **2005** |
| AC | 8/3 | Dia Internacional da Mulher | Lei estadual 1.411/2001 |
| AC | 15/6 | Aniversário do Estado do Acre | Lei estadual 14/1964 |
| AC | 5/9 | Dia da Amazônia | Lei estadual 243/1968; vale desde **2004** (a `holidays` só o lista desde então) |
| AC | 17/11 | Tratado de Petrópolis | Lei estadual 57/1965 |
| AM | 5/9 | Elevação do Amazonas à categoria de Província | Lei (promulgada) 25/1977, art. 1º ([Legisla.AM](https://legisla.imprensaoficial.am.gov.br/diario_am/12/1977/12/8777)) |
| AM | 20/11 | Dia Nacional da Consciência Negra | [Lei 84/2010](https://sapl.al.am.leg.br/norma/2873), feriado estadual desde **2010**; nacional também desde 2024, e então aparece duas vezes |
| BA | 2/7 | Independência da Bahia | Constituição da Bahia, art. 6º, § 3º |
| CE | 25/3 | Data Magna do Ceará | [Emenda Constitucional 73/2011](https://belt.al.ce.gov.br/index.php/constituicao-do-ceara/emendas-a-constituicao-do-ceara/item/5643-emenda-constitucional-n-73-de-1-de-dezembro-de-2011-d-o-06-12-11) (art. 18, parágrafo único), publicada em 6/12/2011; vale desde **2012**. O Decreto 31.168/2013 a chama de feriado civil estadual |
| DF | 30/11 | Dia do Evangélico | Lei distrital 963/1995, citada pelo [TJDFT](https://www.tjdft.jus.br/institucional/imprensa/noticias/2020/novembro/tjdft-tem-funcionamento-normal-no-dia-do-evangelico); o texto da lei **não** foi baixado. Vale para a administração do DF; o TJDFT lembra que **não** é feriado para servidores da União |
| ES | segunda-feira, 8 dias depois da Páscoa | Nossa Senhora da Penha | Lei estadual 11.010/2019 (publicada em 4/7/2019); vale desde **2020**. O texto citado vem da imprensa e da Prefeitura de Aracruz, **não** do texto integral da lei |
| GO | 26/7 | Fundação da Cidade de Goiás | [Lei estadual 20.756/2020](https://goias.gov.br/juceg/wp-content/uploads/sites/42/2025/05/Estatuto-do-Servidor-Publico-Lei-20756-2020.pdf) (Estatuto do Servidor), art. 269, II, "a"; vale desde **2020**. **Sujeito a transferência por decreto** (ver o aviso abaixo) |
| GO | 28/10 | Dia do Servidor Público | Mesma lei, art. 269, II, "c"; vale desde **2020**. Também **sujeito a transferência por decreto** |
| MA | 28/7 | Adesão do Maranhão à Independência do Brasil | Lei estadual 2.457/1964, citada pelas Leis 11.262/2020 e 11.431/2021; o texto original **não** foi baixado |
| MG | 21/4 | Data Magna de Minas Gerais | Constituição de Minas Gerais, art. 256 ([Emenda 22/1997](https://www.almg.gov.br/legislacao-mineira/texto/EMC/22/1997/)) |
| MS | 11/10 | Criação do Estado | Decreto "E" 2/2025 de MS ([LegisWeb](https://www.legisweb.com.br/legislacao/?id=472290)) o lista como feriado estadual; a lei que o instituiu **não** foi achada, então vale desde 2003 pela conferência com a `holidays` |
| SC | domingo seguinte ao 11/8 | Data Magna de Santa Catarina | Lei estadual 17.335/2017, **citada** pelo calendário anual do governo ([Secretaria da Fazenda, 2021](https://www.sef.sc.gov.br/noticias/governo-do-estado-divulga-calendario-de-feriados-e-pontos-facultativos-de-2021)): o feriado de 11/8 "fica transferido para o domingo subsequente". O texto da lei **não** foi baixado. Vale desde **2018** (inferência: a lei é de novembro de 2017) |
| PA | 15/8 | Adesão do Grão-Pará à Independência do Brasil | [Lei estadual 37/1947](https://bancodeleis.alepa.pa.gov.br/arquivos/lei37_1947_31943.pdf), art. 1º; ainda listado no Decreto 4.464/2025 |
| PB | 5/8 | Data Magna da Paraíba | Lei estadual 10.601/2015 (Diário Oficial de 17/12/2015), art. 1º; vale desde **2016** |
| PE | 6/3 | Data Magna de Pernambuco | [Lei estadual 16.241/2017](https://legis.alepe.pe.gov.br/texto.aspx?id=34393), art. 49 (texto anotado da Alepe), com remissão à Lei 9.093/1995; vale desde **2018**, porque a Lei 16.059/2017 (hoje revogada) é de junho de 2017 e o 6/3 de 2017 já tinha passado. O início em 2018 é inferência nossa. A Lei 13.386/2007 (1º domingo de março) foi revogada e não era feriado civil |
| PI | 19/10 | Dia do Piauí | Lei estadual 176/1937, art. 1º, citada pelo Decreto 23.520/2025; o texto original **não** foi baixado |
| RJ | 20/11 | Dia Nacional da Consciência Negra | Lei estadual 4.007/2002, citada em [notícia do STF](https://noticias.stf.jus.br/?p=16819); nacional também desde 2024, e então aparece duas vezes |
| RJ | 23/4 | Dia de São Jorge | Lei estadual 5.198/2008, que o STF manteve em 2023; vale desde **2008** |
| RJ | terça-feira de Carnaval (47 dias antes da Páscoa) | Carnaval | Lei estadual 5.243/2008, citada em [notícia do STF](https://noticias.stf.jus.br/?p=17713) (ADI 4131, cujo resultado não achei); vale desde **2009** |
| RN | 3/10 | Mártires de Cunhaú e Uruaçu | Decreto 34.300/2025 do RN ([LegisWeb](https://www.legisweb.com.br/legislacao/?id=472130)) o lista como feriado estadual; a lei **não** foi achada; vale desde **2007**, como na `holidays`. O 7/8 que a `holidays` traz não consta do decreto e não entra |
| RO | 4/1 | Instalação do Estado de Rondônia | Decreto 31.210/2026 de RO o lista como feriado estadual; a lei **não** foi achada. O 18/6 (Dia do Evangélico) aparece nele só como feriado de alguns municípios e não entra |
| RS | 20/9 | Revolução Farroupilha | Constituição do Rio Grande do Sul, art. 6º, parágrafo único (Emenda 11/1995) |
| SE | 8/7 | Independência de Sergipe | Constituição de Sergipe, art. 269 (redação da EC 20/2000), lida no PDF oficial da Assembleia |
| SP | 9/7 | Revolução Constitucionalista de 1932 | [Lei estadual 9.497/1997](https://www.al.sp.gov.br/repositorio/legislacao/lei/1997/compilacao-lei-9497-05.03.1997.html) |

!!! warning "Acre: só as datas fixas"
    Os feriados do Acre são da lei com data fixa, mas a Lei 2.126/2009 adia os
    que caem no meio da semana (o decreto de 2026 passou o Dia do Católico de
    terça, 20/1, para quinta, 22/1), e os decretos anuais não aplicam isso de
    modo previsível. O módulo **não** modela o adiamento: no Acre, confira o
    decreto do ano. Os textos das leis acreanas não foram baixados; os números
    vêm dos decretos anuais. Por isso o Acre fica fora da conferência com a
    `holidays`.

!!! warning "Goiás: o governador transfere o feriado por decreto"
    O art. 269, § 1º, da Lei 20.756/2020 autoriza o governador a transferir o
    26/7 e o 28/10 "para outro dia útil próximo", e ele o faz todo ano (o
    26/7 foi para 25/7 em 2022, 22/7 em 2024 e 20/7 em 2026). O módulo **não**
    modela a transferência, como no Acre: em Goiás, confira o decreto do ano.
    A regra vale para a administração estadual. A alínea de 24/10 (aniversário
    de Goiânia) não entra, porque não li o texto vigente depois da Lei
    21.682/2022.

!!! warning "Santa Catarina: o feriado cai num domingo"
    A Lei 17.335/2017 move a Data Magna para o domingo seguinte ao 11/8 (ou o
    próprio dia, se for domingo). Por isso ela aparece em `holidays` mas não
    tira nenhum dia útil. A fonte é o calendário anual do governo, que cita a
    lei; o texto da lei não foi baixado (ADR 0030). O 25/11 (Santa Catarina de
    Alexandria), que a `holidays` também move para domingo, fica de fora.

!!! note "Mudanças de um ano só"
    Em 2020, na pandemia de COVID-19, a Bahia
    ([Decreto 19.723/2020](https://www.ba.gov.br/agerba/noticias/162)) e São
    Paulo ([Lei 17.264/2020](https://www.al.sp.gov.br/repositorio/legislacao/lei/2020/lei-17264-22.05.2020.html))
    anteciparam a data magna para 25 de maio, e o módulo segue isso. Também
    anteciparam o Maranhão (28/7 para 15/5 em 2020 e para 26/3 em 2021, Leis
    11.262/2020 e 11.431/2021), Sergipe (8/7 para 22/5, Lei 8.679/2020) e o
    Piauí (19/10 para 15/5, só por notícia da Agência Brasil; o número do
    decreto não foi conferido). Não achei
    mudança parecida no RS nem em MG (em MG o 21 de abril já é nacional).

Em Minas Gerais a data magna cai no mesmo dia de Tiradentes: a lista traz os
dois nomes no 21 de abril. O 16 de julho (Dia do Estado de Minas Gerais) é
comemorativo, não feriado. O São João, na Bahia, é feriado municipal, não
estadual. Os testes conferem as UFs com a biblioteca `holidays` de 2003 a 2100, que
só difere nas mudanças de 2020 e nos anos anteriores à lei de cada feriado estadual (5 de agosto da Paraíba, 25 de março do Ceará, 20 de novembro do Amazonas). Ela também lista, no Ceará, o 19 de março (São José) e o 15 de agosto (Assunção), que o módulo não modela: o 19 de março é ponto facultativo pelo Decreto 31.168/2013, e o 15 de agosto não tem lei estadual conferida.

## O que fica de fora

- **Pontos facultativos:** Carnaval, Quarta-feira de Cinzas, Corpus Christi,
  Dia do Servidor Público e as vésperas de Natal e Ano Novo. A Portaria os
  lista, mas eles não são feriados por lei federal. Se precisar, calcule a
  partir da Páscoa: Carnaval é 47 dias antes (a terça) e Corpus Christi é 60
  dias depois.
- **Feriados estaduais de AL, AP, MT, PR, RR e TO:** só entram com
  lei confirmada em fonte oficial; conferido em 2026-12-17. Cada caso:
    - **PR:** o 19/12 foi feriado pela Lei 4.658/1962, revogada pela Lei
      18.384/2014 ("não se constituindo em feriado civil"; fonte secundária).
    - **TO:** a Lei 960/1998 criou o 18/3 e a Lei 2.013/2009 o tirou do
      calendário de feriados (fonte secundária); não achei lei para 5/10 nem 8/9.
    - **MT:** o decreto de 2024 só lista o 20/11 como feriado estadual, hoje
      nacional; a lei de origem não foi confirmada.
    - **AL, AP e RR:** não achei lei fixa em fonte oficial, só decretos anuais
      e imprensa.
- **Feriados municipais:** são milhares, criados por lei de cada município.

## Como a Páscoa é calculada

A Páscoa é o primeiro domingo depois da primeira lua cheia eclesiástica a
partir de 21 de março. O módulo usa o algoritmo gregoriano "anônimo"
(Meeus/Jones/Butcher, publicado em 1876 na revista *Nature* e em Jean Meeus,
*Astronomical Algorithms*, cap. 8), só com divisões inteiras:

| Passo | Conta | Em 2026 |
|---|---|---|
| Posição no ciclo lunar de 19 anos | `a = ano % 19` | 12 |
| Século e ano no século | `b, c = divmod(ano, 100)` | 20, 26 |
| Correção dos bissextos seculares | `d, e = divmod(b, 4)` | 5, 0 |
| Correção lunar | `f = (b + 8) // 25`; `g = (b - f + 1) // 3` | 1, 6 |
| Epacta | `h = (19a + b - d - g + 15) % 30` | 22 |
| Dias até o domingo | `i, k = divmod(c, 4)`; `l = (32 + 2e + 2i - h - k) % 7` | 6, 2, 4 |
| Lua cheia tardia | `m = (a + 11h + 22l) // 451` | 0 |
| Mês e dia | `mês, dia = divmod(h + l - 7m + 114, 31)` | 4, 4 → **5 de abril** |

A Sexta-feira Santa é a Páscoa menos 2 dias: 3 de abril de 2026, como na
Portaria. Nos testes, a Páscoa é conferida ano a ano, de 2003 a 9999, com a
`python-dateutil`, e a lista inteira de feriados com a biblioteca `holidays`
de 2003 a 2100 (o limite dela). As duas só são usadas nos testes.

## Complexidade

`holidays`, `is_holiday` e `easter` são O(1) em tempo e espaço: a lista tem
no máximo 10 feriados, e a Páscoa são cerca de 20 operações inteiras.
