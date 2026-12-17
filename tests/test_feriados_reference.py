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


# Mudanças de 2020 que a biblioteca holidays não registra; conferidas no
# Decreto 19.723/2020 da Bahia e na Lei 17.264/2020 de São Paulo.
MOVED_2020 = {
    "BA": (date(2020, 7, 2), date(2020, 5, 25)),
    "SP": (date(2020, 7, 9), date(2020, 5, 25)),
}

# A holidays põe o 5 de agosto da PB em todos os anos; a Lei 10.601/2015 só
# vale a partir de 2016.
STATE_SINCE = {"PB": 2016}
STATE_DAY = {"PB": (8, 5)}


@pytest.mark.parametrize("uf", feriados.SUPPORTED_UFS)
def test_states_match_holidays_library(uf):
    for year in range(FIRST_YEAR, 2101):
        ours = {h.date for h in holidays(year, uf=uf)}
        theirs = set(reference.Brazil(years=year, subdiv=uf, categories=("public",)))
        if year < STATE_SINCE.get(uf, FIRST_YEAR):
            theirs = {d for d in theirs if (d.month, d.day) != STATE_DAY[uf]}
        if year == 2020 and uf in MOVED_2020:
            usual, moved = MOVED_2020[uf]
            theirs = (theirs - {usual}) | {moved}
        assert ours == theirs, (uf, year)
