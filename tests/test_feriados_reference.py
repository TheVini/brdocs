"""Confere os feriados com bibliotecas de terceiros, só como teste (ADR 0020).

``holidays`` e ``python-dateutil`` estão no extra ``dev``. O job do pacote
instalado roda só com pytest e hypothesis, então estes testes são pulados
quando as bibliotecas faltam; os testes de ``test_feriados.py`` seguem
rodando por conta própria.
"""

from datetime import date

import pytest

from brdocs import feriados
from brdocs.feriados import FIRST_YEAR, LAST_YEAR, easter, holidays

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
}

# O que a holidays lista e o brdocs não modela de propósito, por UF.
# CE 19/3 (São José): ponto facultativo pelo Decreto 31.168/2013, art. 1º.
# CE 15/8 (Assunção): sem lei estadual conferida, então não entra.
STATE_OMITTED = {"CE": {(3, 19), (8, 15)}}


@pytest.mark.parametrize("uf", feriados.SUPPORTED_UFS)
def test_states_match_holidays_library(uf):
    for year in range(FIRST_YEAR, 2101):
        ours = {h.date for h in holidays(year, uf=uf)}
        national = set(reference.Brazil(years=year, categories=("public",)))
        state = set(reference.Brazil(years=year, subdiv=uf, categories=("public",)))
        # Só o que é estadual passa pelos filtros; os nacionais ficam sempre
        # (o 25/3 de 2005 é Sexta-feira da Paixão e fica, mesmo antes de 2012).
        state -= national
        state = {d for d in state if (d.month, d.day) not in STATE_OMITTED.get(uf, ())}
        state = {
            d
            for d in state
            if year >= STATE_SINCE.get((uf, d.month, d.day), FIRST_YEAR)
        }
        theirs = national | state
        if (uf, year) in MOVED:
            usual, moved = MOVED[uf, year]
            theirs = (theirs - {usual}) | {moved}
        assert ours == theirs, (uf, year)
