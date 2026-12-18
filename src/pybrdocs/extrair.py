"""Extração de CPF, CNPJ e CEP de dentro de um texto livre (ADR 0034).

Não é um documento: o módulo não valida um número isolado nem gera, e por isso
não segue o protocolo :class:`~pybrdocs.types.Document`. Procura candidatos no
texto, confere cada um com o módulo do documento e devolve só os que passam,
com a posição no texto original. Serve para limpeza de dados (achar CPF num
campo de observações, por exemplo).

O que conta como documento:

- **CPF**: com pontuação (``158.813.998-03``) ou só dígitos (11), com os dois
  dígitos verificadores corretos (:func:`pybrdocs.cpf.is_valid`).
- **CNPJ**: com pontuação (``12.ABC.345/01DE-35``) ou sem (14 caracteres,
  letras em maiúsculas), numérico ou alfanumérico, com os dígitos
  verificadores corretos (:func:`pybrdocs.cnpj.is_valid`).
- **CEP**: **só com hífen** (``01001-000``). O CEP não tem dígito verificador e
  qualquer número de 8 dígitos seria candidato, então sem o hífen o número
  seria confundido com outros (matrículas, valores, datas).

Para não achar documento no meio de outro número, o candidato não pode ter
letra ou dígito colado antes ou depois, nem fazer parte de uma sequência maior
ligada por ``.``, ``-`` ou ``/`` (``1.158.813.998-03`` não tem CPF).

Esta é a única função do pacote que recebe texto sem o limite de 64 caracteres
do ADR 0008: o limite aqui é :data:`MAX_TEXT_LENGTH`. Os módulos dos
documentos continuam com o limite de 64.

Fonte: as regras de cada documento estão nos módulos ``cpf``, ``cnpj`` e
``cep``. Os limites de palavra e a exigência do hífen no CEP são decisões do
projeto, sem fonte oficial (ADR 0034).

Examples:
    >>> from pybrdocs import extrair
    >>> extrair.find("CPF 158.813.998-03, CEP 01001-000.")
    (Match(kind='cpf', value='158.813.998-03', start=4, end=18), Match(kind='cep', value='01001-000', start=24, end=33))
"""  # noqa: E501 - a saída do doctest precisa ficar numa linha.

from __future__ import annotations

import re
from collections.abc import Callable
from typing import Literal, NamedTuple

from . import cep, cnpj, cpf
from ._utils import ensure_str
from .exceptions import InvalidLength

__all__ = ["MAX_TEXT_LENGTH", "Match", "find"]

# Segurança (ADR 0034): um milhão de caracteres leva alguns milissegundos e
# cabe em qualquer campo de formulário, planilha ou linha de log razoável.
# Textos maiores devem ser lidos em pedaços (por linha, por exemplo).
MAX_TEXT_LENGTH = 1_000_000

# Fronteiras: nada alfanumérico ASCII colado e nada ligado por ".", "-" ou "/"
# a outro caractere alfanumérico (evita achar um CPF dentro de um número maior).
# Só classes de caracteres simples e lookarounds de largura fixa: sem retrocesso
# exponencial (ReDoS).
_START = r"(?<![0-9A-Za-z])(?<![0-9A-Za-z][.\-/])"
_END = r"(?![0-9A-Za-z])(?![.\-/][0-9A-Za-z])"

_CPF = re.compile(
    _START + r"(?:[0-9]{3}\.[0-9]{3}\.[0-9]{3}-[0-9]{2}|[0-9]{11})" + _END
)
_CNPJ = re.compile(
    _START
    + r"(?:[0-9A-Z]{2}\.[0-9A-Z]{3}\.[0-9A-Z]{3}/[0-9A-Z]{4}-[0-9]{2}"
    + r"|[0-9A-Z]{12}[0-9]{2})"
    + _END
)
_CEP = re.compile(_START + r"[0-9]{5}-[0-9]{3}" + _END)

Kind = Literal["cpf", "cnpj", "cep"]

_PATTERNS: tuple[tuple[Kind, re.Pattern[str], Callable[[str], bool]], ...] = (
    ("cpf", _CPF, cpf.is_valid),
    ("cnpj", _CNPJ, cnpj.is_valid),
    ("cep", _CEP, cep.is_valid),
)


class Match(NamedTuple):
    """Um documento achado no texto.

    Attributes:
        kind: ``"cpf"``, ``"cnpj"`` ou ``"cep"``.
        value: O trecho como está no texto (com ou sem pontuação). Use o
            ``format`` do módulo para padronizar.
        start: Posição do primeiro caractere em ``text``.
        end: Posição logo depois do último caractere (``text[start:end] == value``).

    Note:
        Complexidade: criar uma ``Match`` é O(1) em tempo e espaço.
    """

    kind: Kind
    value: str
    start: int
    end: int


def find(text: str) -> tuple[Match, ...]:
    """Acha CPF, CNPJ e CEP válidos dentro de um texto livre.

    Só devolve candidatos que passam em ``is_valid`` do documento (dígitos
    verificadores conferidos; o CEP, só o formato) e que não estão colados em
    outros caracteres ou números. Os resultados vêm em ordem de posição.

    Args:
        text: Texto qualquer, com no máximo :data:`MAX_TEXT_LENGTH` caracteres.

    Returns:
        Tupla de :class:`Match`, vazia se não houver nada.

    Raises:
        TypeError: Se ``text`` não for ``str``.
        InvalidLength: Se ``text`` passar de :data:`MAX_TEXT_LENGTH` caracteres
            (é um ``ValueError``). A mensagem não repete o texto (ADR 0006).

    Note:
        Complexidade: tempo O(n) e espaço O(m) no pior caso, com n =
        ``len(text)``, limitado a ``MAX_TEXT_LENGTH`` (1.000.000), e m = número
        de documentos achados (no máximo n / 9). São 3 varreduras da regex, sem
        retrocesso (classes de caracteres e lookarounds de largura fixa), e cada
        candidato custa O(1) em ``is_valid``, pois tem tamanho fixo (11, 14 ou 9
        caracteres). O tamanho do texto é checado antes de qualquer varredura.

    Examples:
        >>> [m.value for m in find("a 15881399803 b 12ABC34501DE35 c")]
        ['15881399803', '12ABC34501DE35']
        >>> find("matrícula 1.158.813.998-03")
        ()
        >>> find("158.813.998-04")
        ()
    """
    ensure_str(text, "Texto")
    if len(text) > MAX_TEXT_LENGTH:
        raise InvalidLength(
            f"Texto longo demais: pode ter no máximo {MAX_TEXT_LENGTH} caracteres."
        )
    found: list[Match] = []
    for kind, pattern, is_valid in _PATTERNS:
        for hit in pattern.finditer(text):
            if is_valid(hit.group()):
                found.append(Match(kind, hit.group(), hit.start(), hit.end()))
    found.sort(key=lambda m: m.start)
    return tuple(found)
