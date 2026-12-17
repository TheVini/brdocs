"""Confere os feriados com bibliotecas de terceiros, só como teste (ADR 0020).

``holidays`` e ``python-dateutil`` estão no extra ``dev``. O job do pacote
instalado roda só com pytest e hypothesis, então estes testes são pulados
quando as bibliotecas faltam; os testes de ``test_feriados.py`` seguem
rodando por conta própria.
"""

import pytest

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
