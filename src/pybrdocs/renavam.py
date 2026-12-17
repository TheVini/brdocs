"""RENAVAM (Registro Nacional de Veículos Automotores): validação, formatação e geração.

O código RENAVAM identifica o veículo e não muda na venda nem na troca de
cidade. Desde abril de 2013 tem 11 dígitos: 10 de base e 1 dígito verificador
(DV), calculado pelo módulo 11.

Fonte oficial: Portaria Denatran nº 27/2013, que alterou o Art. 3º da
Portaria Denatran nº 3/1986: o código "possui 10 dígitos e um dígito
verificador, calculado através do módulo 11, peso 9", e vale para os
registros feitos a partir de 1º de abril de 2013.
https://www.normasbrasil.com.br/norma/portaria-27-2013_250594.html

A portaria não diz o sentido dos pesos nem o que fazer com os restos 0 e 1.
"Peso 9" é lido aqui como os pesos de 2 a 9, aplicados da direita para a
esquerda e reiniciando depois do 9 (o mesmo esquema do CNPJ); DV = 11 - resto,
e 0 quando o resto é 0 ou 1. Essa parte foi escrita de memória e conferida
contra o ``validate-docbr`` (``RENAVAM.py``) e o ``brutils`` (``renavam.py``),
que dão o mesmo resultado. Ver o ``README_DETAILED.md``.

Códigos antigos, de 9 dígitos, não são aceitos diretamente: complete com
zeros à esquerda (``codigo.zfill(11)``). Zeros à esquerda não mudam a soma
ponderada, então o DV continua o mesmo.

Examples:
    >>> from pybrdocs import renavam
    >>> renavam.is_valid("52601815907")
    True
    >>> renavam.format(" 5260181590-7 ")
    '52601815907'
"""

from __future__ import annotations

import random

from ._utils import check_input, is_well_formed, only_digits
from .exceptions import InvalidChecksum, InvalidFormat, InvalidLength

__all__ = ["format", "generate", "is_valid", "validate"]

_LENGTH = 11
_BASE_LENGTH = 10
# Pesos de 2 a 9 da direita para a esquerda, reiniciando depois do 9 ("peso
# 9" da Portaria Denatran 27/2013), escritos aqui da esquerda para a direita.
# Por coincidência, são os mesmos pesos do PIS.
_WEIGHTS = (3, 2, 9, 8, 7, 6, 5, 4, 3, 2)


def _check_digit(base: str) -> str:
    total = sum(int(d) * w for d, w in zip(base, _WEIGHTS, strict=True))
    rest = total % 11
    # Resto 0 ou 1 daria DV 11 ou 10: nesses casos o DV é 0 (de memória,
    # conferido contra validate-docbr e brutils; a portaria não diz).
    return str(0 if rest < 2 else 11 - rest)


def _digits(value: str) -> str:
    # Parte comum de format e validate: confere tipo, tamanho e caracteres
    # (ADR 0008) e a quantidade de dígitos.
    digits = only_digits(check_input(value, "RENAVAM"))
    if len(digits) != _LENGTH:
        # A mensagem não repete o valor recebido (LGPD, ADR 0006).
        raise InvalidLength(
            f"RENAVAM deve ter {_LENGTH} dígitos, mas a entrada tem {len(digits)}."
            " Código antigo, de 9 dígitos? Complete com zeros à esquerda."
        )
    return digits


def validate(value: str) -> str:
    """Confere o RENAVAM e diz o motivo se for inválido.

    Faz as mesmas checagens de :func:`is_valid`, mas em vez de ``False``
    lança uma exceção que explica o problema. As mensagens nunca repetem o
    valor recebido.

    Args:
        value: Código RENAVAM, com ou sem espaços e hífen.

    Returns:
        Os 11 dígitos, sem separadores (a forma que se guarda no banco).

    Raises:
        TypeError: Se ``value`` não for ``str``.
        InvalidFormat: Se tiver caracteres não permitidos, mais de 64
            caracteres ou todos os dígitos iguais.
        InvalidLength: Se não tiver exatamente 11 dígitos.
        InvalidChecksum: Se o dígito verificador não conferir.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso, pelo mesmo motivo de
        :func:`is_valid`: o tamanho é limitado a ``MAX_INPUT_LENGTH`` (64)
        antes de qualquer varredura e o cálculo percorre 10 dígitos.

    Examples:
        >>> validate("5260181590-7")
        '52601815907'
        >>> validate("52601815908")
        Traceback (most recent call last):
            ...
        pybrdocs.exceptions.InvalidChecksum: RENAVAM com dígito verificador incorreto.
    """
    digits = _digits(value)
    if digits == digits[0] * _LENGTH:
        raise InvalidFormat("RENAVAM inválido: todos os dígitos são iguais.")
    if digits[_BASE_LENGTH:] != _check_digit(digits[:_BASE_LENGTH]):
        raise InvalidChecksum("RENAVAM com dígito verificador incorreto.")
    return digits


def is_valid(value: object) -> bool:
    """Diz se o código RENAVAM é válido.

    Aceita o código com ou sem espaços e hífen. Por segurança, recusa
    entradas com outros caracteres (letras, HTML, quebras de linha) ou com
    mais de 64 caracteres. Nunca lança exceção: qualquer entrada inválida,
    inclusive de outro tipo, retorna ``False``. Não diz se o veículo existe.

    Args:
        value: Código, por exemplo ``"52601815907"``.

    Returns:
        ``True`` se o código tem 11 dígitos, não tem todos os dígitos iguais
        e o dígito verificador confere.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso. O tamanho da entrada
        é limitado a ``MAX_INPUT_LENGTH`` (64) antes de qualquer processamento,
        e o cálculo do dígito verificador percorre 10 dígitos (quantidade
        fixa).

    Examples:
        >>> is_valid("52601815907")
        True
        >>> is_valid("5260181590-7")
        True
        >>> is_valid("52601815908")
        False
        >>> is_valid("609142720")  # código antigo: faltam os zeros
        False
        >>> is_valid("609142720".zfill(11))
        True
        >>> is_valid("00000000000")
        False
        >>> is_valid(None)
        False
    """
    if not isinstance(value, str) or not is_well_formed(value):
        return False
    digits = only_digits(value)
    # 00000000000 passa no cálculo (DV 0), mas não identifica veículo
    # nenhum. Decisão minha, sem fonte oficial; o brutils também recusa, o
    # validate-docbr aceita.
    if len(digits) != _LENGTH or digits == digits[0] * _LENGTH:
        return False
    return digits[_BASE_LENGTH:] == _check_digit(digits[:_BASE_LENGTH])


def format(value: str) -> str:  # noqa: A001 - nome escolhido para a API.
    """Devolve os 11 dígitos do RENAVAM, sem espaços nem hífen.

    Não encontrei máscara oficial para o RENAVAM, então a forma padrão são os
    11 dígitos juntos. Só confere a quantidade de dígitos; não confere o
    dígito verificador. Use :func:`is_valid` antes se precisar dessa garantia.

    Args:
        value: Código com ou sem espaços e hífen.

    Returns:
        Os 11 dígitos do código.

    Raises:
        TypeError: Se ``value`` não for ``str``.
        ValueError: Se a entrada não tiver exatamente 11 dígitos, tiver
            caracteres além de dígitos, espaços, ``.``, ``-`` e ``/``, ou
            mais de 64 caracteres. Na prática é uma subclasse
            (:class:`~pybrdocs.exceptions.InvalidLength` ou
            :class:`~pybrdocs.exceptions.InvalidFormat`).

    Note:
        Complexidade: tempo e espaço O(1) no pior caso. O tamanho da entrada
        é limitado a ``MAX_INPUT_LENGTH`` (64) antes de qualquer
        processamento.

    Examples:
        >>> format("5260181590-7")
        '52601815907'
        >>> format("123")
        Traceback (most recent call last):
            ...
        pybrdocs.exceptions.InvalidLength: RENAVAM deve ter 11 dígitos, mas a entrada tem 3. Código antigo, de 9 dígitos? Complete com zeros à esquerda.
    """  # noqa: E501 - a saída do doctest precisa ficar numa linha.
    return _digits(value)


def generate(masked: bool = False, rng: random.Random | None = None) -> str:
    """Gera um código RENAVAM válido para testes.

    O código é matematicamente válido, mas é aleatório: pode, por acaso,
    coincidir com o de um veículo real. Use só em testes e dados fictícios.

    Args:
        masked: Aceito para seguir o contrato dos outros documentos. Como o
            RENAVAM não tem máscara oficial, o resultado é o mesmo.
        rng: Gerador ``random.Random`` opcional, para resultados
            reproduzíveis. Se omitido, usa o gerador global do módulo
            ``random``.

    Returns:
        Um código válido, com 11 dígitos.

    Note:
        Complexidade: tempo esperado e espaço O(1). Cada tentativa faz 10
        sorteios e 1 cálculo de dígito verificador (quantidade fixa). Só se
        repete quando a base tem os 10 dígitos iguais, com probabilidade de
        10^-9; o número esperado de tentativas é praticamente 1 (distribuição
        geométrica, sem limite superior no pior caso).

    Examples:
        >>> import random
        >>> generate(rng=random.Random(7))
        '52601815907'
        >>> is_valid(generate())
        True
    """
    source = rng or random
    while True:
        base = "".join(str(source.randint(0, 9)) for _ in range(_BASE_LENGTH))
        if base == base[0] * _BASE_LENGTH:
            continue
        # Sem máscara oficial, ``masked`` não muda nada: a forma é a mesma.
        return base + _check_digit(base)
