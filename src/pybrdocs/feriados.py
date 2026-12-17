"""Feriados nacionais e estaduais do Brasil, calculados por regra.

Não há tabela de datas: os feriados de data fixa vêm da lei, e a Sexta-feira
Santa (Paixão de Cristo) sai do cálculo da Páscoa no calendário gregoriano.
Por isso o módulo responde para qualquer ano de ``FIRST_YEAR`` (2003) a
``LAST_YEAR`` (9999, o maior ano de :class:`datetime.date`).

**Anos futuros assumem a legislação de hoje.** Se uma lei criar ou mudar um
feriado, a resposta para os anos afetados muda numa versão nova do
``pybrdocs`` (minor, com nota no CHANGELOG; ver ADR 0020).

Fontes oficiais, conferidas em 2026-12-16 no Planalto e na Portaria MGI
11.460/2025, que lista os feriados nacionais de 2026:

- Lei 662/1949, art. 1º, na redação da Lei 10.607/2002: 1º de janeiro,
  21 de abril, 1º de maio, 7 de setembro, 2 de novembro, 15 de novembro e
  25 de dezembro. ``FIRST_YEAR`` é 2003, o primeiro ano inteiro com esta
  lista; antes dela as leis eram outras, e o módulo não as modela.
- Lei 6.802/1980: 12 de outubro (Nossa Senhora Aparecida).
- Lei 9.093/1995, art. 2º: Sexta-feira da Paixão. A lei a põe entre os
  feriados religiosos declarados em lei municipal, mas a Portaria do governo
  federal a trata como feriado nacional todos os anos, e assim faz o módulo.
- Lei 14.759/2023: 20 de novembro (Dia Nacional de Zumbi e da Consciência
  Negra), a partir de 2024.

Feriados estaduais: com ``uf="SP"``, a lista soma os feriados da UF. Pela
Lei 9.093/1995, art. 1º, II, o feriado civil estadual é "a data magna do
Estado fixada em lei estadual"; cada UF tem a sua fonte, citada em
``_STATE``. Goiás e o Acre têm **aviso**: a data da lei é transferida por
decreto, e o módulo não modela isso. UFs suportadas: ``SUPPORTED_UFS`` (as
outras entram aos poucos, em versões minor; uma UF sem regra lança
``ValueError``).

Ficam de fora os **pontos facultativos** (Carnaval, Quarta-feira de Cinzas,
Corpus Christi, Dia do Servidor Público, vésperas de Natal e Ano Novo): a
Portaria MGI os lista, mas eles não são feriados por lei federal. Feriados
municipais também ficam de fora. Para tratar Carnaval e Corpus Christi como
dias sem expediente, veja ``optional_days`` em :mod:`pybrdocs.dias_uteis`.

Examples:
    >>> from datetime import date
    >>> from pybrdocs import feriados
    >>> feriados.is_holiday(date(2026, 4, 3))
    True
    >>> feriados.easter(2026)
    datetime.date(2026, 4, 5)
"""

from __future__ import annotations

import datetime as _datetime
from datetime import date, datetime, timedelta
from typing import NamedTuple

__all__ = [
    "FIRST_YEAR",
    "LAST_YEAR",
    "SUPPORTED_UFS",
    "Holiday",
    "easter",
    "holidays",
    "is_holiday",
]

FIRST_YEAR = 2003
"""Primeiro ano suportado: o primeiro inteiro com a lista da Lei 10.607/2002."""

LAST_YEAR = 9999
"""Último ano suportado: o maior ano que :class:`datetime.date` representa."""


class Holiday(NamedTuple):
    """Um feriado: a data e o nome oficial.

    Examples:
        >>> Holiday(date(2026, 12, 25), "Natal").name
        'Natal'
    """

    # _datetime.date: o campo se chama date e esconderia o tipo de mesmo nome.
    date: _datetime.date
    """Dia do feriado."""
    name: str
    """Nome como aparece na Portaria anual do governo federal."""


# Feriados de data fixa: (mês, dia, nome, primeiro ano). Nomes da Portaria MGI
# 11.460/2025. O primeiro ano vem da lei que criou o feriado; os da Lei
# 662/1949 (redação da Lei 10.607/2002) valem desde FIRST_YEAR.
_FIXED: tuple[tuple[int, int, str, int], ...] = (
    (1, 1, "Confraternização Universal", FIRST_YEAR),  # Lei 662/1949
    (4, 21, "Tiradentes", FIRST_YEAR),  # Lei 662/1949
    (5, 1, "Dia Mundial do Trabalho", FIRST_YEAR),  # Lei 662/1949
    (9, 7, "Independência do Brasil", FIRST_YEAR),  # Lei 662/1949
    (10, 12, "Nossa Senhora Aparecida", FIRST_YEAR),  # Lei 6.802/1980
    (11, 2, "Finados", FIRST_YEAR),  # Lei 662/1949
    (11, 15, "Proclamação da República", FIRST_YEAR),  # Lei 662/1949
    # Lei 14.759/2023, publicada em 22/12/2023: o primeiro 20 de novembro
    # feriado foi o de 2024.
    (11, 20, "Dia Nacional de Zumbi e da Consciência Negra", 2024),
    (12, 25, "Natal", FIRST_YEAR),  # Lei 662/1949
)

# Feriados estaduais de data fixa, por UF: (mês, dia, nome, primeiro ano),
# como em _FIXED. Conferidos nas fontes citadas, de 2026-12-16 a 2026-12-17.
_STATE: dict[str, tuple[tuple[int, int, str, int], ...]] = {
    # Lei (promulgada pela Assembleia) nº 25/1977 do Amazonas, de 9/12/1977
    # (DOE de 21/12/1977), art. 1º: "É feriado estadual o dia 05 de setembro,
    # data em que se comemora a elevação do Amazonas à categoria de
    # Província." E Lei nº 84, de 8/7/2010 (ementa no SAPL da Aleam):
    # "INSTITUI no Calendário Oficial do Estado do Amazonas o dia 20 de
    # novembro, data de aniversário da morte de Zumbi dos Palmares e Dia
    # Nacional da Consciência Negra, como feriado estadual". Desde 2024 o 20 de
    # novembro também é nacional e aparece duas vezes, como o 21/4 de MG.
    "AM": (
        (9, 5, "Elevação do Amazonas à categoria de Província", FIRST_YEAR),
        (11, 20, "Dia Nacional da Consciência Negra", 2010),
    ),
    # Constituição da Bahia, art. 6º, § 3º: "O Dois de Julho, data magna da
    # Bahia e da consolidação da Independência do Brasil, é feriado em todo
    # território do Estado." (Em 2020, ver _MOVED.)
    "BA": ((7, 2, "Independência da Bahia", FIRST_YEAR),),
    # Emenda Constitucional nº 73, de 1º/12/2011 (DOE de 6/12/2011), do Ceará:
    # acrescenta ao art. 18 da Constituição Estadual o parágrafo único "O dia
    # 25 de março fica estabelecido como data magna do Estado do Ceará". O
    # Decreto 31.168/2013 a trata como feriado civil estadual. O primeiro 25
    # de março depois da publicação é o de 2012. O 19 de março (São José) é
    # ponto facultativo pelo mesmo decreto, e por isso não entra.
    "CE": ((3, 25, "Data Magna do Ceará", 2012),),
    # Lei estadual 2.457, de 2/10/1964, do Maranhão, que institui o feriado
    # estadual de 28 de julho, "Data Magna do Estado", em que se comemora "a
    # Adesão do Maranhão à Independência do Brasil". Fonte: a Lei 11.262/2020 e
    # a Lei 11.431/2021, que a citam ao antecipar a data (ver _MOVED); o texto
    # da Lei 2.457/1964 não foi baixado.
    # Acre: o calendário anual do Executivo (Decreto 11.809/2025, para 2026,
    # e os anteriores) lista cada feriado estadual com a lei: 20/1 Dia do
    # Católico (Lei 3.137/2016), 23/1 Dia do Evangélico (Lei 1.538/2004), 8/3
    # Dia Internacional da Mulher (Lei 1.411/2001), 15/6 Aniversário do Estado
    # (Lei 14/1964), 5/9 Dia da Amazônia (Lei 243/1968) e 17/11 Tratado de
    # Petrópolis (Lei 57/1965). Os textos das leis não foram baixados. A Lei
    # 2.126/2009 adia feriados que caem no meio da semana (ex.: 20/1/2026 foi
    # para 22/1), mas os decretos não aplicam a regra de modo previsível, então
    # o módulo usa só as datas fixas e NÃO modela o adiamento. Os primeiros
    # anos seguem a biblioteca `holidays` (a lei de 1968 do 5/9 vale antes,
    # mas ela só o lista desde 2004).
    "AC": (
        (1, 20, "Dia do Católico", 2017),
        (1, 23, "Dia do Evangélico", 2005),
        (3, 8, "Dia Internacional da Mulher", FIRST_YEAR),
        (6, 15, "Aniversário do Acre", FIRST_YEAR),
        (9, 5, "Dia da Amazônia", 2004),
        (11, 17, "Tratado de Petrópolis", FIRST_YEAR),
    ),
    # Lei distrital 963/1995 instituiu o 30 de novembro (Dia do Evangélico)
    # como feriado na administração do DF; o TJDFT cita a lei e lembra que a
    # data não é feriado para servidores da União (Lei 9.093/1995, art. 1º).
    # Não achei o texto da lei: número e efeito conferidos só nessa nota.
    "DF": ((11, 30, "Dia do Evangélico", FIRST_YEAR),),
    "MA": ((7, 28, "Adesão do Maranhão à Independência do Brasil", FIRST_YEAR),),
    # Constituição de Minas Gerais, art. 256 (Emenda 22/1997): "É considerado
    # data magna do Estado o dia 21 de abril, Dia de Tiradentes". Cai no mesmo
    # dia do feriado nacional; o 16 de julho (Dia do Estado) não é feriado.
    # O Decreto "E" 2/2025 de MS (calendário anual do Executivo) lista o 11 de
    # outubro, "Criação do Estado", como feriado estadual. Não achei a lei que
    # o instituiu, então vale desde FIRST_YEAR por conferência com `holidays`.
    # Goiás: art. 269, II, da Lei estadual 20.756, de 28/1/2020 (Estatuto do
    # Servidor), lido no PDF do Estatuto no site do governo: "não haverá
    # expediente em nenhuma repartição ou serviço do Estado [...] nos seguintes
    # feriados: [...] II - estaduais: a) 26 de julho, consagrado à fundação da
    # cidade de Goiás; [...] c) 28 de outubro, consagrado ao servidor público".
    # AVISO, como no Acre: o § 1º autoriza o governador a transferir esses dois
    # para "outro dia útil próximo", e ele o faz por decreto todo ano (o de
    # 26/7 foi para 25/7 em 2022, 22/7 em 2024 e 20/7 em 2026). O módulo **não**
    # modela a transferência: em Goiás, confira o decreto do ano. A regra vale
    # para a administração estadual. A alínea de 24/10 (Goiânia), que a
    # `holidays` traz, não entra: não li o texto vigente depois da Lei
    # 21.682/2022. Valem desde 2020, o ano da lei lida (antes valia o Estatuto
    # anterior, que não li).
    "GO": (
        (7, 26, "Fundação da Cidade de Goiás", 2020),
        (10, 28, "Dia do Servidor Público", 2020),
    ),
    "MS": ((10, 11, "Criação do Estado de Mato Grosso do Sul", FIRST_YEAR),),
    "MG": ((4, 21, "Data Magna de Minas Gerais", FIRST_YEAR),),
    # Lei estadual 176, de 30/8/1937, do Piauí, art. 1º: "será feriado
    # estadual o dia 19 de outubro". Fonte: o Decreto 23.520/2025 do Piauí, que
    # a cita e lista o feriado do ano; o texto da lei de 1937 não foi baixado.
    "PI": ((10, 19, "Dia do Piauí", FIRST_YEAR),),
    # Lei estadual 37/1947 do Pará, art. 1º: "É considerado feriado estadual
    # o dia 15 de agôsto, consagrado à comemoração da adesão do Pará à
    # Independência do Brasil." Nome do Decreto estadual 4.464/2025, art. 1º,
    # XI, que a lista entre os feriados de 2025.
    # RN: o Decreto 34.300/2025 (calendário do Executivo) lista o 3 de outubro,
    # "Dia dos Santos Mártires de Cunhaú e Uruaçu", como feriado estadual. Não
    # achei a lei; vale desde 2007, primeiro ano em que a `holidays` o lista.
    # O 7/8 (Dia do RN), que a `holidays` traz, não consta desse decreto.
    # Rio de Janeiro: três leis estaduais, citadas nas notícias do STF sobre as
    # ADIs 4091, 4092 e 4131 (textos das leis não baixados). Lei 4.007/2002:
    # 20/11, Dia Nacional da Consciência Negra (desde 2024 também é nacional e
    # então aparece duas vezes). Lei 5.198/2008: 23/4, São Jorge; o STF a
    # manteve em 2023 (voto do relator, Min. Alexandre de Moraes). A terça de
    # Carnaval é a Lei 5.243/2008 (em _STATE_EASTER); não achei o resultado da
    # ADI 4131 contra ela.
    "RJ": (
        (4, 23, "Dia de São Jorge", 2008),
        (11, 20, "Dia Nacional da Consciência Negra", FIRST_YEAR),
    ),
    "RN": ((10, 3, "Mártires de Cunhaú e Uruaçu", 2007),),
    # RO: o Decreto 31.210/2026 lista o 4 de janeiro, "Instalação do Estado de
    # Rondônia", como feriado estadual. Não achei a lei. O 18/6 (Dia do
    # Evangélico) aparece nele só como feriado de alguns municípios.
    "RO": ((1, 4, "Instalação do Estado de Rondônia", FIRST_YEAR),),
    "PA": ((8, 15, "Adesão do Grão-Pará à Independência do Brasil", FIRST_YEAR),),
    # Pernambuco: art. 49 da Lei estadual 16.241, de 14/12/2017 (texto anotado
    # da Alepe): "Dia 6 de março: Data Magna do Estado de Pernambuco e feriado
    # civil no âmbito do Estado de Pernambuco", com remissão ao art. 1º, II, da
    # Lei 9.093/1995. Antes, a Lei 16.059, de 8/6/2017 (já revogada), instituiu
    # o 6/3; e a Lei 13.386/2007 (1º domingo de março, revogada pela 16.059)
    # nunca foi feriado civil. O 6/3 de 2017 já tinha passado, então o primeiro
    # feriado é o de 2018 (a biblioteca holidays e a imprensa de 2018 também).
    # O início em 2018 é inferência nossa, não uma frase da lei.
    "PE": ((3, 6, "Data Magna de Pernambuco", 2018),),
    # Lei estadual 10.601/2015 da Paraíba (Diário Oficial de 17/12/2015), art.
    # 1º: "Fica instituído, como feriado civil, o dia 5 (cinco) de agosto,
    # data magna do Estado da Paraíba". Em vigor desde a publicação, então o
    # primeiro 5 de agosto feriado foi o de 2016 (a biblioteca holidays o põe
    # em todos os anos).
    "PB": ((8, 5, "Data Magna da Paraíba", 2016),),
    # Constituição de Sergipe, art. 269 (redação da Emenda Constitucional 20,
    # de 31/5/2000): "Será feriado estadual o dia 08 de julho, data consagrada à
    # Independência de Sergipe." (Em 2020, ver _MOVED.)
    "SE": ((7, 8, "Independência de Sergipe", FIRST_YEAR),),
    # Constituição do Rio Grande do Sul, art. 6º, parágrafo único (Emenda
    # 11/1995): "O dia 20 de setembro é a data magna, sendo considerada
    # feriado no Estado." Nome do Decreto estadual 36.180/1995.
    "RS": ((9, 20, "Revolução Farroupilha", FIRST_YEAR),),
    # Lei estadual 9.497/1997, art. 1º: "Fica instituído, como feriado civil,
    # o dia 9 (nove) de julho, data magna do Estado de São Paulo". (Em 2020,
    # ver _MOVED.)
    "SP": ((7, 9, "Revolução Constitucionalista de 1932", FIRST_YEAR),),
}

# Feriados estaduais que andam com a Páscoa, por UF: (dias depois do domingo
# de Páscoa, nome, primeiro ano).
_STATE_EASTER: dict[str, tuple[tuple[int, str, int], ...]] = {
    # Lei estadual 11.010, de 3/7/2019, do Espírito Santo (DOE de 4/7/2019):
    # "Data Magna do Estado do Espírito Santo o dia dedicado à Padroeira do
    # Estado, Nossa Senhora da Penha, sendo considerado feriado estadual", a
    # ser comemorada "sempre na segunda-feira, oitavo dia posterior ao domingo
    # de Páscoa" (o texto citado vem da imprensa, Folha da Vila e A Gazeta, e
    # da Prefeitura de Aracruz; o texto integral da lei não foi baixado). A lei
    # saiu depois da Páscoa de 2019, então o primeiro é o de 2020.
    "ES": ((8, "Nossa Senhora da Penha", 2020),),
    # Lei 5.243/2008 do RJ: a terça-feira de Carnaval, 47 dias antes da
    # Páscoa, é feriado estadual. Vale desde 2009, o primeiro Carnaval depois
    # da lei (o de 2008 foi em 5/2), como na `holidays`.
    "RJ": ((-47, "Carnaval", 2009),),
}

# Mudanças de data num ano só, por lei ou decreto: (UF, ano, mês, dia
# original) -> (mês, dia) novo. Em 2020, na pandemia de COVID-19, vários
# estados anteciparam feriados para maio.
_MOVED: dict[tuple[str, int, int, int], tuple[int, int]] = {
    # Decreto estadual 19.723/2020 da Bahia, art. 1º: o 2 de Julho de 2020
    # passou para 25 de maio.
    ("BA", 2020, 7, 2): (5, 25),
    # Lei estadual 17.264/2020 de São Paulo, art. 1º: o 9 de julho "será
    # comemorado, excepcionalmente no exercício de 2020, em 25 de maio".
    ("SP", 2020, 7, 9): (5, 25),
    # Lei estadual 11.262/2020 do Maranhão (MP 313/2020): o 28 de julho de 2020
    # "fica antecipado para 15 de maio". Lei 11.431/2021 (MP 343/2021): o de
    # 2021 "fica antecipado para 26 de março".
    ("MA", 2020, 7, 28): (5, 15),
    ("MA", 2021, 7, 28): (3, 26),
    # Lei estadual 8.679/2020 de Sergipe: o feriado de 8 de julho de 2020
    # antecipado "para 22 de maio".
    ("SE", 2020, 7, 8): (5, 22),
    # Piauí: o feriado de 19 de outubro de 2020 foi antecipado para 15 de maio
    # (noticiado pela Agência Brasil em 14/5/2020; o número do decreto não foi
    # conferido).
    ("PI", 2020, 10, 19): (5, 15),
}

# Feriados estaduais transferidos por lei para o domingo seguinte (ou o próprio
# dia, se já for domingo), por UF: (mês, dia de origem, nome, primeiro ano).
_STATE_SUNDAY: dict[str, tuple[tuple[int, int, str, int], ...]] = {
    # Santa Catarina: segundo o calendário anual do governo (notícias da
    # Secretaria da Fazenda de 2020 e 2021, que citam a Lei estadual
    # 17.335/2017, de 30/11/2017), "o feriado de 11 de agosto, Dia do Estado de
    # Santa Catarina (Data Magna) e os eventos alusivos à data ficam
    # transferidos para o domingo subsequente". O texto da Lei 17.335 **não**
    # foi baixado: a regra vem dessas notícias oficiais. A lei saiu em
    # novembro, depois do 11/8 de 2017, então vale desde 2018 (inferência). Como
    # cai sempre num domingo, o feriado não tira nenhum dia útil. O 25/11 (Dia
    # de Santa Catarina de Alexandria), que a `holidays` também move para o
    # domingo, não entra: não achei a lei.
    "SC": ((8, 11, "Data Magna de Santa Catarina", 2018),),
}

SUPPORTED_UFS: tuple[str, ...] = tuple(
    sorted({*_STATE, *_STATE_EASTER, *_STATE_SUNDAY})
)
"""Siglas das UFs com feriados estaduais modelados, em ordem alfabética."""


def _check_year(year: object) -> int:
    # bool é subclasse de int, mas True como ano é quase certamente um erro.
    if not isinstance(year, int) or isinstance(year, bool):
        raise TypeError("O ano deve ser int.")
    if not FIRST_YEAR <= year <= LAST_YEAR:
        raise ValueError(
            f"Ano fora do intervalo suportado ({FIRST_YEAR} a {LAST_YEAR})."
        )
    return year


def _check_uf(uf: object) -> str | None:
    # Mesma regra da inscrição estadual (ADR 0014): UF sem regra é erro de
    # uso e lança, em vez de devolver só os nacionais em silêncio.
    if uf is None:
        return None
    if not isinstance(uf, str):
        raise TypeError(f"uf deve ser str ou None, não {type(uf).__name__}.")
    code = uf.strip().upper()
    if code not in SUPPORTED_UFS:
        raise ValueError(
            "UF sem feriados estaduais modelados; as UFs suportadas são "
            f"{', '.join(SUPPORTED_UFS)}."
        )
    return code


def _check_day(day: object) -> date:
    # Recebe object porque a checagem existe justamente para quem passa outro
    # tipo sem type checker (o mesmo motivo de _utils.ensure_str).
    if not isinstance(day, date):
        raise TypeError("O dia deve ser datetime.date ou datetime.datetime.")
    if isinstance(day, datetime):
        # datetime é subclasse de date, mas datetime(2026, 12, 25) não é igual
        # a date(2026, 12, 25); compara-se só a data.
        return day.date()
    return day


def easter(year: int) -> date:
    """Calcula o domingo de Páscoa no calendário gregoriano.

    Usa o algoritmo "anônimo" gregoriano (Meeus/Jones/Butcher, publicado em
    *Nature* em 1876 e em Jean Meeus, *Astronomical Algorithms*, cap. 8), que
    reproduz a regra eclesiástica da Igreja Católica para qualquer ano do
    calendário gregoriano. O passo a passo está no site, em "Como funciona".

    Args:
        year: Ano de ``FIRST_YEAR`` a ``LAST_YEAR``.

    Returns:
        A data do domingo de Páscoa.

    Raises:
        TypeError: Se ``year`` não for ``int``.
        ValueError: Se ``year`` estiver fora de ``FIRST_YEAR`` a ``LAST_YEAR``.

    Note:
        Complexidade: tempo e espaço O(1). São cerca de 20 operações
        inteiras, sem laço; o ano tem no máximo 4 dígitos.

    Examples:
        >>> easter(2026)
        datetime.date(2026, 4, 5)
        >>> easter(2038)
        datetime.date(2038, 4, 25)
    """
    _check_year(year)
    # Nomes das variáveis como em Meeus. a: posição no ciclo lunar de 19
    # anos (número áureo - 1); b, c: século e ano no século; d, e: correção
    # dos bissextos seculares; f, g: correção lunar; h: epacta (idade da Lua
    # em 22 de março, ajustada); i, k: ano no século dividido por 4 e resto;
    # l: dias até o domingo; m: correção para luas cheias tardias.
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7  # noqa: E741 - nome do algoritmo.
    m = (a + 11 * h + 22 * l) // 451
    month, day = divmod(h + l - 7 * m + 114, 31)
    return date(year, month, day + 1)


def holidays(year: int, *, uf: str | None = None) -> list[Holiday]:
    """Lista os feriados nacionais (e os da UF, se pedida) de um ano.

    Anos futuros assumem a legislação de hoje (ver o docstring do módulo).
    Pontos facultativos (Carnaval, Corpus Christi) e feriados municipais não
    entram. Um feriado estadual no mesmo dia de um nacional (como o 21 de
    abril em Minas Gerais) aparece duas vezes, uma com cada nome.

    Args:
        year: Ano de ``FIRST_YEAR`` (2003) a ``LAST_YEAR`` (9999).
        uf: Sigla da UF (``"SP"``, maiúsculas ou minúsculas), só por nome.
            ``None`` (padrão) devolve só os nacionais.

    Returns:
        Os feriados do ano, do mais cedo ao mais tarde.

    Raises:
        TypeError: Se ``year`` não for ``int`` ou ``uf`` não for ``str``.
        ValueError: Se ``year`` estiver fora de ``FIRST_YEAR`` a ``LAST_YEAR``
            ou ``uf`` não estiver em ``SUPPORTED_UFS``.

    Note:
        Complexidade: tempo e espaço O(1). A lista tem no máximo 10 feriados
        nacionais e alguns da UF (um número fixo por UF), e o cálculo da
        Páscoa é O(1).

    Examples:
        >>> [h.date.isoformat() for h in holidays(2026)][:3]
        ['2026-01-01', '2026-04-03', '2026-04-21']
        >>> holidays(2026)[1].name
        'Paixão de Cristo'
        >>> len(holidays(2023)), len(holidays(2024))
        (9, 10)
        >>> [h for h in holidays(2026, uf="SP") if h.date.month == 7]
        [Holiday(date=datetime.date(2026, 7, 9), name='Revolução Constitucionalista de 1932')]
    """  # noqa: E501 - a saída do doctest precisa ficar numa linha.
    _check_year(year)
    code = _check_uf(uf)
    result = [
        Holiday(date(year, month, day), name)
        for month, day, name, since in _FIXED
        if year >= since
    ]
    sunday = easter(year)
    if code is not None:
        for month, day, name, since in _STATE.get(code, ()):
            if year >= since:
                month, day = _MOVED.get((code, year, month, day), (month, day))
                result.append(Holiday(date(year, month, day), name))
        for offset, name, since in _STATE_EASTER.get(code, ()):
            if year >= since:
                result.append(Holiday(sunday + timedelta(days=offset), name))
        for month, day, name, since in _STATE_SUNDAY.get(code, ()):
            if year >= since:
                origin = date(year, month, day)
                # weekday(): segunda = 0 e domingo = 6.
                origin += timedelta(days=(6 - origin.weekday()) % 7)
                result.append(Holiday(origin, name))
    # Sexta-feira da Paixão: dois dias antes do domingo de Páscoa (Lei
    # 9.093/1995, art. 2º; nome da Portaria MGI 11.460/2025).
    result.append(Holiday(sunday - timedelta(days=2), "Paixão de Cristo"))
    # A Sexta-feira Santa cai entre 20/3 e 23/4, então às vezes coincide com
    # Tiradentes (21/4, como em 2079 e 2152). Os dois ficam na lista, como
    # dois feriados no mesmo dia; ordenar põe cada um no seu lugar.
    result.sort()
    return result


def is_holiday(day: date, *, uf: str | None = None) -> bool:
    """Diz se o dia é feriado nacional (ou da UF, se pedida).

    Aceita :class:`datetime.date` e :class:`datetime.datetime` (só a data
    conta). Fins de semana não são feriados por si: ``is_holiday`` só diz
    ``True`` para os dias de :func:`holidays`.

    Args:
        day: O dia a conferir.
        uf: Sigla da UF, só por nome. ``None`` (padrão) confere só os
            nacionais.

    Returns:
        ``True`` se o dia é feriado nacional ou, com ``uf``, estadual.

    Raises:
        TypeError: Se ``day`` não for ``date`` nem ``datetime``, ou ``uf``
            não for ``str``.
        ValueError: Se o ano estiver fora de ``FIRST_YEAR`` a ``LAST_YEAR``
            (fora do intervalo a lista não é conhecida, e ``False`` diria uma
            coisa que o módulo não sabe) ou ``uf`` não estiver em
            ``SUPPORTED_UFS``.

    Note:
        Complexidade: tempo e espaço O(1): monta a lista do ano (no máximo
        10 itens) e a percorre.

    Examples:
        >>> is_holiday(date(2026, 11, 20))
        True
        >>> is_holiday(date(2023, 11, 20))
        False
        >>> is_holiday(datetime(2026, 12, 25, 18, 30))
        True
        >>> is_holiday(date(2026, 9, 20)), is_holiday(date(2026, 9, 20), uf="rs")
        (False, True)
    """
    day = _check_day(day)
    return any(holiday.date == day for holiday in holidays(day.year, uf=uf))
