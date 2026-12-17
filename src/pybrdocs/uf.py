"""Unidades da Federação (UFs): sigla, nome, código IBGE, região e vizinhos.

Não é um documento: é a tabela de referência das 26 UFs e do Distrito
Federal, embutida no pacote (sem rede, ADR 0017). Por isso o módulo não cumpre
o protocolo ``pybrdocs.types.Document``.

Fontes oficiais (conferidas em 2026-12-16):

* Sigla, nome, código e região: API de localidades do IBGE,
  https://servicodados.ibge.gov.br/api/v1/localidades/estados
* Vizinhos (UFs que dividem um trecho de divisa terrestre): calculados a partir
  da malha territorial oficial do IBGE, API de malhas v3,
  https://servicodados.ibge.gov.br/api/v3/malhas/paises/BR?intrarregiao=UF&formato=application/json&qualidade=maxima
  Duas UFs são vizinhas quando os seus polígonos compartilham ao menos um arco
  de divisa (não basta um ponto). Divisas em litígio, como a de PI e CE, não
  mudam quem é vizinho de quem.

Toda UF tem pelo menos um vizinho: não há UF formada só por ilhas. O DF faz
divisa só com GO e MG; AP só com PA; RS só com SC.

Examples:
    >>> from pybrdocs import uf
    >>> uf.get("sp").name
    'São Paulo'
    >>> uf.get("Sao Paulo").ibge_code
    35
    >>> uf.neighbors("DF")
    ('GO', 'MG')
"""

from __future__ import annotations

import unicodedata
from typing import NamedTuple

__all__ = ["ABBREVIATIONS", "UF", "get", "is_valid", "neighbors"]

# Limite de entrada (ADR 0008): o maior nome, "Rio Grande do Norte", tem 19
# caracteres; 64 é o mesmo limite dos documentos.
_MAX_INPUT_LENGTH = 64


class UF(NamedTuple):
    """Uma Unidade da Federação, imutável.

    Attributes:
        abbreviation: Sigla de 2 letras maiúsculas (``"SP"``).
        name: Nome oficial, com acentos (``"São Paulo"``).
        ibge_code: Código de 2 dígitos do IBGE (``35``).
        region: Nome da grande região do IBGE (``"Sudeste"``).

    Examples:
        >>> from pybrdocs import uf
        >>> uf.get("RJ")
        UF(abbreviation='RJ', name='Rio de Janeiro', ibge_code=33, region='Sudeste')
    """

    abbreviation: str
    name: str
    ibge_code: int
    region: str


# Fonte: IBGE, API de localidades (ver o docstring do módulo).
_TABLE = (
    UF("AC", "Acre", 12, "Norte"),
    UF("AL", "Alagoas", 27, "Nordeste"),
    UF("AM", "Amazonas", 13, "Norte"),
    UF("AP", "Amapá", 16, "Norte"),
    UF("BA", "Bahia", 29, "Nordeste"),
    UF("CE", "Ceará", 23, "Nordeste"),
    UF("DF", "Distrito Federal", 53, "Centro-Oeste"),
    UF("ES", "Espírito Santo", 32, "Sudeste"),
    UF("GO", "Goiás", 52, "Centro-Oeste"),
    UF("MA", "Maranhão", 21, "Nordeste"),
    UF("MG", "Minas Gerais", 31, "Sudeste"),
    UF("MS", "Mato Grosso do Sul", 50, "Centro-Oeste"),
    UF("MT", "Mato Grosso", 51, "Centro-Oeste"),
    UF("PA", "Pará", 15, "Norte"),
    UF("PB", "Paraíba", 25, "Nordeste"),
    UF("PE", "Pernambuco", 26, "Nordeste"),
    UF("PI", "Piauí", 22, "Nordeste"),
    UF("PR", "Paraná", 41, "Sul"),
    UF("RJ", "Rio de Janeiro", 33, "Sudeste"),
    UF("RN", "Rio Grande do Norte", 24, "Nordeste"),
    UF("RO", "Rondônia", 11, "Norte"),
    UF("RR", "Roraima", 14, "Norte"),
    UF("RS", "Rio Grande do Sul", 43, "Sul"),
    UF("SC", "Santa Catarina", 42, "Sul"),
    UF("SE", "Sergipe", 28, "Nordeste"),
    UF("SP", "São Paulo", 35, "Sudeste"),
    UF("TO", "Tocantins", 17, "Norte"),
)

ABBREVIATIONS: tuple[str, ...] = tuple(item.abbreviation for item in _TABLE)

# Fonte: malha de UFs do IBGE (API de malhas v3), arcos de divisa
# compartilhados. Cada par aparece nas duas pontas; tests/test_uf.py confere a
# simetria.
_NEIGHBORS = {
    "AC": ("AM", "RO"),
    "AL": ("BA", "PE", "SE"),
    "AM": ("AC", "MT", "PA", "RO", "RR"),
    "AP": ("PA",),
    "BA": ("AL", "ES", "GO", "MG", "PE", "PI", "SE", "TO"),
    "CE": ("PB", "PE", "PI", "RN"),
    "DF": ("GO", "MG"),
    "ES": ("BA", "MG", "RJ"),
    "GO": ("BA", "DF", "MG", "MS", "MT", "TO"),
    "MA": ("PA", "PI", "TO"),
    "MG": ("BA", "DF", "ES", "GO", "MS", "RJ", "SP"),
    "MS": ("GO", "MG", "MT", "PR", "SP"),
    "MT": ("AM", "GO", "MS", "PA", "RO", "TO"),
    "PA": ("AM", "AP", "MA", "MT", "RR", "TO"),
    "PB": ("CE", "PE", "RN"),
    "PE": ("AL", "BA", "CE", "PB", "PI"),
    "PI": ("BA", "CE", "MA", "PE", "TO"),
    "PR": ("MS", "SC", "SP"),
    "RJ": ("ES", "MG", "SP"),
    "RN": ("CE", "PB"),
    "RO": ("AC", "AM", "MT"),
    "RR": ("AM", "PA"),
    "RS": ("SC",),
    "SC": ("PR", "RS"),
    "SE": ("AL", "BA"),
    "SP": ("MG", "MS", "PR", "RJ"),
    "TO": ("BA", "GO", "MA", "MT", "PA", "PI"),
}


def _normalize(text: str) -> str:
    # Complexidade: tempo e espaço O(n), com n = len(text); quem chama já
    # limitou n a 64 (ADR 0008), então o custo real é O(1).
    # Sem acentos, sem diferença de maiúsculas e com espaços simples, para que
    # "SAO  paulo" e "São Paulo" deem a mesma chave.
    decomposed = unicodedata.normalize("NFKD", text)
    plain = "".join(c for c in decomposed if not unicodedata.combining(c))
    return " ".join(plain.casefold().split())


# Índice de busca: sigla, nome sem acento e código IBGE (em texto) -> UF.
_INDEX = {
    key: item
    for item in _TABLE
    for key in (
        item.abbreviation.casefold(),
        _normalize(item.name),
        str(item.ibge_code),
    )
}


def _ensure_key(value: object) -> str | int:
    # Complexidade: O(1) (duas checagens de tipo).
    # Recebe object porque quem chama sem type checker pode mandar qualquer
    # coisa. bool é subclasse de int, mas True não é um código de UF.
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        raise TypeError(
            f"a UF deve ser informada como str ou int, não {type(value).__name__}"
        )
    return value


_BY_CODE = {item.ibge_code: item for item in _TABLE}


def get(value: str | int) -> UF:
    """Busca uma UF pela sigla, pelo nome ou pelo código do IBGE.

    A sigla e o nome não diferenciam maiúsculas, acentos nem espaços extras
    (quebras de linha, tabulações e caracteres de controle não são aceitos):
    ``"sp"``, ``"Sao Paulo"`` e ``" SÃO PAULO "`` dão o mesmo resultado. O
    código pode vir como ``int`` (``35``) ou ``str`` (``"35"``).

    Args:
        value: Sigla, nome ou código IBGE da UF.

    Returns:
        A UF encontrada.

    Raises:
        TypeError: Se ``value`` não for ``str`` nem ``int`` (``bool`` também é
            recusado).
        ValueError: Se nenhuma UF corresponder. A mensagem não repete o valor
            recebido.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso. Entradas acima de 64
        caracteres são recusadas por ``len`` antes de qualquer varredura; a
        normalização percorre no máximo esses 64 caracteres, e a busca é num
        dicionário de tamanho fixo (81 chaves).

    Examples:
        >>> from pybrdocs import uf
        >>> uf.get("df").name
        'Distrito Federal'
        >>> uf.get("ESPIRITO SANTO").abbreviation
        'ES'
        >>> uf.get(53).abbreviation
        'DF'
        >>> uf.get("XX")
        Traceback (most recent call last):
            ...
        ValueError: UF não encontrada; use a sigla, o nome ou o código do IBGE.
    """
    value = _ensure_key(value)
    if isinstance(value, int):
        # Busca direta, sem converter para texto: str() de um int gigante
        # custaria caro.
        found = _BY_CODE.get(value)
    elif len(value) > _MAX_INPUT_LENGTH or not value.isprintable():
        # Segurança (ADR 0008): quebras de linha, tabulações e caracteres de
        # controle tornam a entrada inválida, como nos documentos.
        found = None
    else:
        found = _INDEX.get(_normalize(value))
    if found is None:
        raise ValueError("UF não encontrada; use a sigla, o nome ou o código do IBGE.")
    return found


def is_valid(value: object) -> bool:
    """Diz se o valor é a sigla de uma UF.

    Só a sigla conta (``"SP"``, ``"sp"``, ``" sp "``); nome e código não. Para
    aceitar os três, use :func:`get`.

    Args:
        value: Qualquer valor. Nunca lança exceção.

    Returns:
        ``True`` se ``value`` for uma das 27 siglas de ``ABBREVIATIONS``,
        sem diferenciar maiúsculas e ignorando espaços nas pontas (quebras
        de linha e tabulações tornam a entrada inválida).

    Note:
        Complexidade: tempo e espaço O(1) no pior caso: ``len`` recusa
        entradas acima de 64 caracteres antes de ``strip`` e ``upper``, e a
        busca é numa tupla de 27 itens.

    Examples:
        >>> from pybrdocs import uf
        >>> uf.is_valid("sp")
        True
        >>> uf.is_valid("São Paulo")
        False
        >>> uf.is_valid(None)
        False
    """
    if not isinstance(value, str) or len(value) > _MAX_INPUT_LENGTH:
        return False
    # Só espaços comuns nas pontas; quebra de linha torna a entrada inválida.
    return value.strip(" ").upper() in ABBREVIATIONS


def neighbors(value: str | int) -> tuple[str, ...]:
    """Lista as UFs que fazem divisa terrestre com a UF informada.

    Args:
        value: Sigla, nome ou código IBGE da UF (o mesmo que :func:`get`
            aceita).

    Returns:
        As siglas das UFs vizinhas, em ordem alfabética. Toda UF tem pelo
        menos uma.

    Raises:
        TypeError: Se ``value`` não for ``str`` nem ``int``.
        ValueError: Se nenhuma UF corresponder.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso: a busca de
        :func:`get` e um acesso a dicionário; a tupla devolvida já está
        pronta (no máximo 8 siglas, as da Bahia).

    Examples:
        >>> from pybrdocs import uf
        >>> uf.neighbors("SP")
        ('MG', 'MS', 'PR', 'RJ')
        >>> uf.neighbors("Rio Grande do Sul")
        ('SC',)
        >>> "TO" in uf.neighbors(29)
        True
    """
    return _NEIGHBORS[get(value).abbreviation]
