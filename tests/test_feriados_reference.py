"""Confere os feriados com bibliotecas de terceiros, só como teste (ADR 0020).

``holidays`` e ``python-dateutil`` estão no extra ``dev``. O job do pacote
instalado roda só com pytest e hypothesis, então estes testes são pulados
quando as bibliotecas faltam; os testes de ``test_feriados.py`` seguem
rodando por conta própria.
"""

from datetime import date

import pytest

from pybrdocs import feriados
from pybrdocs.feriados import FIRST_YEAR, LAST_YEAR, easter, holidays

reference = pytest.importorskip("holidays")
dateutil_easter = pytest.importorskip("dateutil.easter").easter


def test_easter_matches_dateutil_for_every_supported_year():
    # Laço de 7.000 anos, O(1) cada: menos de 0,1 s.
    for year in range(FIRST_YEAR, LAST_YEAR + 1):
        assert easter(year) == dateutil_easter(year), year


def test_matches_holidays_library():
    # A biblioteca holidays só vai até 2100.
    for year in range(FIRST_YEAR, 2101):
        ours = {h.date for h in holidays(year)}
        theirs = set(reference.Brazil(years=year, categories=("public",)))
        assert ours == theirs, year


# Mudanças de data de um ano só que a biblioteca holidays não registra:
# (UF, ano) -> (dia de sempre, dia novo). Conferidas no Decreto 19.723/2020 da
# Bahia, na Lei 17.264/2020 de São Paulo, nas Leis 11.262/2020 e 11.431/2021 do
# Maranhão, na Lei 8.679/2020 de Sergipe e, no Piauí, em notícia da Agência
# Brasil de 14/5/2020.
MOVED = {
    ("BA", 2020): (date(2020, 7, 2), date(2020, 5, 25)),
    ("SP", 2020): (date(2020, 7, 9), date(2020, 5, 25)),
    ("MA", 2020): (date(2020, 7, 28), date(2020, 5, 15)),
    ("MA", 2021): (date(2021, 7, 28), date(2021, 3, 26)),
    ("SE", 2020): (date(2020, 7, 8), date(2020, 5, 22)),
    ("PI", 2020): (date(2020, 10, 19), date(2020, 5, 15)),
}

# A holidays põe alguns feriados estaduais em todos os anos; a lei de cada um só
# vale a partir de certo ano: (UF, mês, dia) -> primeiro ano. PB: Lei
# 10.601/2015 (2016). CE: Emenda Constitucional 73/2011 (2012). AM: Lei 84/2010
# (2010).
STATE_SINCE = {
    ("PB", 8, 5): 2016,
    ("CE", 3, 25): 2012,
    ("AM", 11, 20): 2010,
    ("RN", 10, 3): 2007,
    ("RJ", 4, 23): 2008,
}

# O que a holidays lista e o pybrdocs não modela de propósito, por UF.
# CE 19/3 (São José): ponto facultativo pelo Decreto 31.168/2013, art. 1º.
# CE 15/8 (Assunção): sem lei estadual conferida, então não entra.
# RN 7/8: não consta do Decreto 34.300/2025 (feriados estaduais do RN).
# RO 18/6 (Dia do Evangélico): no Decreto 31.210/2026 é só municipal.
# GO 24/10 (Goiânia): texto vigente da lei não conferido.
STATE_OMITTED = {
    "CE": {(3, 19), (8, 15)},
    "GO": {(10, 24)},
    "RN": {(8, 7)},
    "RO": {(6, 18)},
}

# A holidays traz para GO só 26/7 e 24/10; o 28/10 (Dia do Servidor, art. 269,
# II, "c", da Lei 20.756/2020) o módulo traz e ela não: UF -> (mês, dia).
STATE_EXTRA = {"GO": {(10, 28)}}

# SC: a holidays move o 11/8 e também o 25/11 para domingos; só o 11/8 (agosto)
# tem lei achada (17.335/2017), e ele cai sempre num domingo.
STATE_ONLY_MONTH = {"SC": 8}

# AC fica fora desta conferência: a holidays aplica a Lei 2.126/2009 (adia o
# feriado de meio de semana) de um jeito que o módulo, só com datas fixas,
# não reproduz. O Acre tem testes próprios em test_feriados.py.
NOT_COMPARABLE = {"AC"}

# A holidays põe o 1º domingo de março em PE antes de 2018 (Lei 13.386/2007,
# revogada, nunca feriado civil); a lei vigente (16.241/2017, art. 49) vale
# desde 2018: UF -> primeiro ano com feriado estadual.
STATE_FROM_YEAR = {"PE": 2018, "SC": 2018, "GO": 2020}


@pytest.mark.parametrize(
    "uf", [u for u in feriados.SUPPORTED_UFS if u not in NOT_COMPARABLE]
)
def test_states_match_holidays_library(uf):
    for year in range(FIRST_YEAR, 2101):
        ours = {h.date for h in holidays(year, uf=uf)}
        national = set(reference.Brazil(years=year, categories=("public",)))
        state = set(reference.Brazil(years=year, subdiv=uf, categories=("public",)))
        # Só o que é estadual passa pelos filtros; os nacionais ficam sempre
        # (o 25/3 de 2005 é Sexta-feira da Paixão e fica, mesmo antes de 2012).
        state -= national
        if year < STATE_FROM_YEAR.get(uf, FIRST_YEAR):
            state = set()
        state = {d for d in state if (d.month, d.day) not in STATE_OMITTED.get(uf, ())}
        state = {
            d
            for d in state
            if year >= STATE_SINCE.get((uf, d.month, d.day), FIRST_YEAR)
        }
        if uf in STATE_ONLY_MONTH:
            state = {d for d in state if d.month == STATE_ONLY_MONTH[uf]}
        if year >= STATE_FROM_YEAR.get(uf, FIRST_YEAR):
            state |= {date(year, m, d) for m, d in STATE_EXTRA.get(uf, ())}
        theirs = national | state
        if (uf, year) in MOVED:
            usual, moved = MOVED[uf, year]
            theirs = (theirs - {usual}) | {moved}
        assert ours == theirs, (uf, year)
