"""DDD (Código Nacional, CN): diz em que UF um código de área é usado.

O DDD é o código de 2 dígitos que vem antes do número de telefone no Brasil
(``(11) 3333-4444``). A Anatel o chama de Código Nacional (CN) e define os
códigos no Plano Geral de Códigos Nacionais (PGCN), que relaciona cada
município ao seu CN. Há 67 códigos, de 11 a 99, e nem todo número nesse
intervalo é usado (não existe DDD 20, 23, 25, 26, 29, 30, 36, 39, 40, 50,
52, 56 a 60, 70, 72, 76, 78, 80 nem 90).

Um DDD pode cobrir mais de uma UF: o 61 é usado em Brasília (DF) e em
municípios de Goiás do entorno do DF, e o 42, o 47 e o 49 têm um município
cada fora da UF principal (Porto União, SC, usa o 42; Rio Negro, PR, o 47;
Barracão, PR, o 49). Por isso :func:`ufs` devolve uma tupla.

Fontes: a tabela foi escrita de memória e depois conferida com o Plano Geral
de Códigos Nacionais (PGCN) anexo à Resolução Anatel nº 749/2022 (texto em
https://informacoes.anatel.gov.br/legislacao/resolucoes/2022/1641-resolucao-749),
município por município: os 67 códigos e as UFs de cada um batem. Essa versão
do PGCN foi revogada pela Resolução 755/2022 e republicada pelo Despacho
Decisório 12/2022/PRRE/SPR (SEI 9490359), que **não** foi conferido; códigos
novos ou mudanças depois de 2022 podem faltar. O caso do 61 está também no
FAQ de Áreas Tarifárias da Anatel (pergunta 9: a Área Local de Brasília
"engloba a cidade de Brasília (DF) e municípios de GO, cujo CN é o 61"):
https://sistemas.anatel.gov.br/anexar-api/publico/anexos/download/a8c6650c72539ff2334c327ab5c169e4
Painel oficial: https://informacoes.anatel.gov.br/paineis/areas-tarifarias/codigos-nacionais

A lista de municípios de cada DDD fica de fora de propósito: são mais de
5.500 municípios, quase dobraria o tamanho do pacote e muda quando a Anatel
revisa o plano. Ver ADR 0017 (dados de referência).

Examples:
    >>> from pybrdocs import ddd
    >>> ddd.is_valid("11")
    True
    >>> ddd.ufs("61")
    ('DF', 'GO')
"""

from __future__ import annotations

from ._utils import check_input, is_well_formed, only_digits
from .exceptions import InvalidFormat, InvalidLength

__all__ = ["is_valid", "ufs", "validate"]

_LENGTH = 2

# DDD -> UFs em que é usado, em ordem alfabética. Fontes no docstring do
# módulo. Consultar um dicionário é O(1); a tabela tem tamanho fixo (67).
_UFS_BY_CODE: dict[str, tuple[str, ...]] = {
    "11": ("SP",),
    "12": ("SP",),
    "13": ("SP",),
    "14": ("SP",),
    "15": ("SP",),
    "16": ("SP",),
    "17": ("SP",),
    "18": ("SP",),
    "19": ("SP",),
    "21": ("RJ",),
    "22": ("RJ",),
    "24": ("RJ",),
    "27": ("ES",),
    "28": ("ES",),
    "31": ("MG",),
    "32": ("MG",),
    "33": ("MG",),
    "34": ("MG",),
    "35": ("MG",),
    "37": ("MG",),
    "38": ("MG",),
    "41": ("PR",),
    "42": ("PR", "SC"),
    "43": ("PR",),
    "44": ("PR",),
    "45": ("PR",),
    "46": ("PR",),
    "47": ("PR", "SC"),
    "48": ("SC",),
    "49": ("PR", "SC"),
    "51": ("RS",),
    "53": ("RS",),
    "54": ("RS",),
    "55": ("RS",),
    # Brasília e municípios goianos do entorno (FAQ da Anatel, pergunta 9).
    "61": ("DF", "GO"),
    "62": ("GO",),
    "63": ("TO",),
    "64": ("GO",),
    "65": ("MT",),
    "66": ("MT",),
    "67": ("MS",),
    "68": ("AC",),
    "69": ("RO",),
    "71": ("BA",),
    "73": ("BA",),
    "74": ("BA",),
    "75": ("BA",),
    "77": ("BA",),
    "79": ("SE",),
    "81": ("PE",),
    "82": ("AL",),
    "83": ("PB",),
    "84": ("RN",),
    "85": ("CE",),
    "86": ("PI",),
    "87": ("PE",),
    "88": ("CE",),
    "89": ("PI",),
    "91": ("PA",),
    "92": ("AM",),
    "93": ("PA",),
    "94": ("PA",),
    "95": ("RR",),
    "96": ("AP",),
    "97": ("AM",),
    "98": ("MA",),
    "99": ("MA",),
}


def validate(value: str) -> str:
    """Confere se o DDD existe e diz o motivo se não existir.

    Faz as mesmas checagens de :func:`is_valid`, mas em vez de ``False``
    lança uma exceção que explica o problema. As mensagens nunca repetem o
    valor recebido.

    Args:
        value: DDD de 2 dígitos, por exemplo ``"11"``. Espaços são aceitos;
            parênteses e o zero de discagem (``"011"``), não.

    Returns:
        Os 2 dígitos do DDD.

    Raises:
        TypeError: Se ``value`` não for ``str``.
        InvalidFormat: Se tiver caracteres não permitidos, mais de 64
            caracteres ou não for um DDD usado no Brasil.
        InvalidLength: Se não tiver exatamente 2 dígitos.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso. O tamanho da entrada
        é limitado a ``MAX_INPUT_LENGTH`` (64) antes de qualquer varredura, e
        a busca na tabela (dicionário de 67 entradas) é O(1).

    Examples:
        >>> validate(" 11 ")
        '11'
        >>> validate("20")
        Traceback (most recent call last):
            ...
        pybrdocs.exceptions.InvalidFormat: DDD inválido: o código não é usado no Brasil.
    """
    digits = only_digits(check_input(value, "DDD"))
    if len(digits) != _LENGTH:
        raise InvalidLength(
            f"DDD deve ter {_LENGTH} dígitos, mas a entrada tem {len(digits)}."
        )
    if digits not in _UFS_BY_CODE:
        raise InvalidFormat("DDD inválido: o código não é usado no Brasil.")
    return digits


def is_valid(value: object) -> bool:
    """Diz se o DDD é um código de área usado no Brasil.

    Aceita espaços em volta. Nunca lança exceção: qualquer entrada inválida,
    inclusive de outro tipo, retorna ``False``.

    Args:
        value: DDD de 2 dígitos, por exemplo ``"11"``.

    Returns:
        ``True`` se a entrada é um dos 67 DDDs do plano da Anatel.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso. O tamanho da entrada
        é limitado a ``MAX_INPUT_LENGTH`` (64) antes de qualquer varredura, e
        a busca na tabela é O(1).

    Examples:
        >>> is_valid("21")
        True
        >>> is_valid("20")
        False
        >>> is_valid(11)
        False
    """
    if not isinstance(value, str) or not is_well_formed(value):
        return False
    return only_digits(value) in _UFS_BY_CODE


def ufs(value: str) -> tuple[str, ...]:
    """Diz em que UFs o DDD é usado.

    Args:
        value: DDD de 2 dígitos, por exemplo ``"11"``.

    Returns:
        As siglas das UFs, em ordem alfabética. Quase sempre é uma só; o 61
        é usado no DF e em Goiás.

    Raises:
        TypeError: Se ``value`` não for ``str``.
        ValueError: Se não for um DDD usado no Brasil, pelos mesmos motivos de
            :func:`validate` (é uma subclasse:
            :class:`~pybrdocs.exceptions.InvalidLength` ou
            :class:`~pybrdocs.exceptions.InvalidFormat`).

    Note:
        Complexidade: tempo e espaço O(1) no pior caso, como em
        :func:`validate`.

    Examples:
        >>> ufs("11")
        ('SP',)
        >>> ufs("61")
        ('DF', 'GO')
    """
    return _UFS_BY_CODE[validate(value)]
