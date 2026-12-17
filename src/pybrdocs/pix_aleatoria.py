"""Chave Pix aleatória (EVP): validação, formatação e geração.

A chave aleatória do Pix é um UUID gerado pelo DICT, o diretório de chaves do
Banco Central: 32 dígitos hexadecimais em cinco grupos separados por hífen
(``8-4-4-4-12``), 36 caracteres no total. As outras chaves (CPF, CNPJ,
telefone e e-mail) ficam de fora: CPF e CNPJ têm módulo próprio, e telefone e
e-mail não têm regra única.

Fonte oficial: Manual Operacional do DICT, versão 8.5, seção "Chaves Pix": o
formato é ``XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX``, "UUID gerado pelo DICT,
conforme formato especificado na RFC4122".
https://www.bcb.gov.br/content/estabilidadefinanceira/pix/Regulamento_Pix/versoes_futuras/X_ManualOperacionaldoDICT-versao8-5.pdf
O Manual de Padrões para Iniciação do Pix (versão 2.10.0, seção 2.5.1) traz o
exemplo ``123e4567-e12b-12d1-a456-426655440000`` (letras minúsculas, versão 1).

O manual não exige a versão 4 nem diz se as letras são minúsculas ou
maiúsculas. Por isso o módulo aceita qualquer UUID bem formado, em qualquer
caixa, e devolve sempre minúsculas, como pede a RFC 4122 (seção 3). O
``generate`` produz UUIDs da versão 4, a mais comum. Só confere o formato: não
diz se a chave existe, a quem pertence nem se está ativa (isso é com o DICT).

Examples:
    >>> from pybrdocs import pix_aleatoria
    >>> pix_aleatoria.is_valid("123e4567-e12b-12d1-a456-426655440000")
    True
    >>> pix_aleatoria.format("123E4567E12B12D1A456426655440000")
    '123e4567-e12b-12d1-a456-426655440000'
"""

from __future__ import annotations

import random
import uuid

from ._utils import check_input, is_well_formed, only_alnum
from .exceptions import InvalidFormat, InvalidLength

__all__ = ["format", "generate", "is_valid", "validate"]

_LENGTH = 32
_HEX = frozenset("0123456789abcdef")


def _compact(value: str) -> str:
    # Parte comum de format e validate: confere tipo, tamanho e caracteres
    # (ADR 0008), tira a pontuação e põe em minúsculas.
    chars = only_alnum(check_input(value, "Chave Pix aleatória", letters=True)).lower()
    if len(chars) != _LENGTH:
        # A mensagem não repete o valor recebido (LGPD, ADR 0006).
        raise InvalidLength(
            f"Chave Pix aleatória deve ter {_LENGTH} dígitos hexadecimais, "
            f"mas a entrada tem {len(chars)} caracteres."
        )
    return chars


def _is_hex(chars: str) -> bool:
    return _HEX.issuperset(chars)


def validate(value: str) -> str:
    """Confere a chave Pix aleatória e diz o motivo se for inválida.

    Faz as mesmas checagens de :func:`is_valid`, mas em vez de ``False``
    lança uma exceção que explica o problema. As mensagens nunca repetem o
    valor recebido.

    Args:
        value: Chave, com ou sem hífens, em maiúsculas ou minúsculas.

    Returns:
        Os 32 dígitos hexadecimais em minúsculas, sem hífens (a forma que se
        guarda no banco). Para a forma com hífens, use :func:`format`.

    Raises:
        TypeError: Se ``value`` não for ``str``.
        InvalidFormat: Se tiver caracteres não permitidos, mais de 64
            caracteres ou letras fora de ``a`` a ``f``.
        InvalidLength: Se não tiver exatamente 32 dígitos hexadecimais.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso, pelo mesmo motivo de
        :func:`is_valid`: o tamanho é limitado a ``MAX_INPUT_LENGTH`` (64)
        antes de qualquer varredura e a conferência percorre 32 caracteres.

    Examples:
        >>> validate("123E4567-E12B-12D1-A456-426655440000")
        '123e4567e12b12d1a456426655440000'
        >>> validate("123e4567-e12b-12d1-a456-42665544000g")
        Traceback (most recent call last):
            ...
        pybrdocs.exceptions.InvalidFormat: Chave Pix aleatória inválida: só dígitos hexadecimais (0 a 9, a a f).
    """  # noqa: E501 - a saída do doctest precisa ficar numa linha.
    chars = _compact(value)
    if not _is_hex(chars):
        raise InvalidFormat(
            "Chave Pix aleatória inválida: só dígitos hexadecimais (0 a 9, a a f)."
        )
    return chars


def is_valid(value: object) -> bool:
    """Diz se a chave Pix aleatória (UUID) está bem formada.

    Aceita a chave com ou sem hífens, em maiúsculas ou minúsculas. Por
    segurança, recusa entradas com outros caracteres (HTML, quebras de linha)
    ou com mais de 64 caracteres. Nunca lança exceção: qualquer entrada
    inválida, inclusive de outro tipo, retorna ``False``. Só confere o formato:
    não diz se a chave existe ou está ativa.

    Args:
        value: Chave Pix aleatória, por exemplo
            ``"123e4567-e12b-12d1-a456-426655440000"``.

    Returns:
        ``True`` se a entrada tem 32 dígitos hexadecimais (fora hífens e
        espaços).

    Note:
        Complexidade: tempo e espaço O(1) no pior caso. O tamanho da entrada
        é limitado a ``MAX_INPUT_LENGTH`` (64) antes de qualquer processamento,
        e a conferência percorre no máximo 64 caracteres.

    Examples:
        >>> is_valid("123e4567-e12b-12d1-a456-426655440000")
        True
        >>> is_valid("123E4567E12B12D1A456426655440000")
        True
        >>> is_valid("123e4567-e12b-12d1-a456-42665544000")
        False
        >>> is_valid(None)
        False
    """
    if not isinstance(value, str) or not is_well_formed(value, letters=True):
        return False
    chars = only_alnum(value).lower()
    return len(chars) == _LENGTH and _is_hex(chars)


def format(value: str) -> str:  # noqa: A001 - nome escolhido para a API.
    """Formata a chave no padrão ``8-4-4-4-12``, em minúsculas.

    Só confere a quantidade de caracteres e que sejam hexadecimais.

    Args:
        value: Chave com ou sem hífens, em maiúsculas ou minúsculas.

    Returns:
        A chave no formato ``xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx``.

    Raises:
        TypeError: Se ``value`` não for ``str``.
        ValueError: Se a entrada não tiver 32 dígitos hexadecimais, tiver
            caracteres além de letras, dígitos, espaços, ``.``, ``-`` e ``/``,
            ou mais de 64 caracteres. Na prática é uma subclasse
            (:class:`~pybrdocs.exceptions.InvalidLength` ou
            :class:`~pybrdocs.exceptions.InvalidFormat`).

    Note:
        Complexidade: tempo e espaço O(1) no pior caso. O tamanho da entrada
        é limitado a ``MAX_INPUT_LENGTH`` (64) antes de qualquer
        processamento.

    Examples:
        >>> format("123E4567E12B12D1A456426655440000")
        '123e4567-e12b-12d1-a456-426655440000'
        >>> format("123")
        Traceback (most recent call last):
            ...
        pybrdocs.exceptions.InvalidLength: Chave Pix aleatória deve ter 32 dígitos hexadecimais, mas a entrada tem 3 caracteres.
    """  # noqa: E501 - a saída do doctest precisa ficar numa linha.
    chars = validate(value)
    return f"{chars[:8]}-{chars[8:12]}-{chars[12:16]}-{chars[16:20]}-{chars[20:]}"


def generate(masked: bool = False, rng: random.Random | None = None) -> str:
    """Gera uma chave Pix aleatória (UUID versão 4) para testes.

    A chave é bem formada, mas é aleatória: pode, por acaso, coincidir com a de
    uma conta real. Use só em testes e dados fictícios.

    Args:
        masked: Se ``True``, devolve com hífens (``8-4-4-4-12``); senão, os 32
            dígitos hexadecimais juntos, como os outros documentos.
        rng: Gerador ``random.Random`` opcional, para resultados
            reproduzíveis. Se omitido, usa o gerador global do módulo
            ``random``.

    Returns:
        Um UUID da versão 4, em minúsculas: 32 caracteres (ou 36, se
        ``masked``).

    Note:
        Complexidade: tempo e espaço O(1), sem nova tentativa: um sorteio de
        128 bits, em que a versão (4) e a variante (RFC 4122) sobrescrevem 6
        bits.

    Examples:
        >>> import random
        >>> generate(masked=True, rng=random.Random(2026))
        'f38b2ffc-80a4-4f5a-91c9-bc701e7ea419'
        >>> is_valid(generate())
        True
    """
    source = rng or random
    key = uuid.UUID(int=source.getrandbits(128), version=4)
    return str(key) if masked else key.hex
