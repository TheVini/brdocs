"""Nomes, sobrenomes e nomes completos fictícios para dados de teste.

Nome não é documento: não tem dígito verificador nem formato oficial, então
este módulo não tem ``is_valid``, ``format`` nem ``validate``. Ele existe para
completar o ``generate`` dos documentos quando se monta uma pessoa fictícia
para testes (ADR 0018).

Os nomes são sorteados, com a mesma chance para cada um, entre os 200 nomes
femininos, os 200 masculinos e os 200 sobrenomes mais frequentes no Censo
Demográfico 2022 do IBGE ("Nomes no Brasil"). O sorteio é uniforme: o
resultado não reproduz a frequência real (Maria é 1 em 200, não 1 em 17).
Fonte, filtros e o que foi escrito de memória estão em ``_name_data.py`` e no
site, em "Como funciona > Nomes".

Como qualquer nome comum, um nome gerado pode coincidir com o de uma pessoa
real. Isso não identifica ninguém, mas use só em testes e dados fictícios.

Examples:
    >>> import random
    >>> from pybrdocs import nome
    >>> nome.full_name(surnames=3, rng=random.Random(7))
    'Ricardo Faria Vargas do Nascimento'
"""

from __future__ import annotations

import random
from typing import Literal

from ._name_data import FEMALE_FIRST_NAMES, MALE_FIRST_NAMES, PARTICLES, SURNAMES

__all__ = ["first_name", "full_name", "last_name"]

Sex = Literal["F", "M"]

# As três listas têm o mesmo tamanho; é o máximo de nomes distintos num nome
# completo, porque não repetimos nome nem sobrenome ("Silva Silva").
_MAX_PARTS = 200
_SEXES: tuple[Sex, ...] = ("F", "M")


def _pool(sex: object) -> tuple[str, ...]:
    # Confere o parâmetro sex (já sorteado, se veio None) e devolve a lista.
    if not isinstance(sex, str):
        raise TypeError("sex deve ser 'F', 'M' ou None.")
    if sex == "F":
        return FEMALE_FIRST_NAMES
    if sex == "M":
        return MALE_FIRST_NAMES
    raise ValueError("sex deve ser 'F', 'M' ou None.")


def _check_count(value: object, name: str) -> int:
    # bool é subclasse de int em Python; True como quantidade é engano.
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} deve ser int.")
    if not 1 <= value <= _MAX_PARTS:
        raise ValueError(f"{name} deve estar entre 1 e {_MAX_PARTS}.")
    return value


def _with_particle(surname: str, particles: bool) -> str:
    particle = PARTICLES.get(surname) if particles else None
    return f"{particle} {surname}" if particle else surname


def first_name(*, sex: Sex | None = None, rng: random.Random | None = None) -> str:
    """Sorteia um nome (prenome) entre os mais comuns no Brasil.

    Args:
        sex: ``"F"`` para nomes femininos, ``"M"`` para masculinos ou ``None``
            (padrão) para sortear o sexo também.
        rng: Gerador ``random.Random`` opcional, para resultados
            reproduzíveis. Se omitido, usa o gerador global do módulo
            ``random``.

    Returns:
        Um nome, com acentos e a inicial maiúscula (ex.: ``"João"``).

    Raises:
        TypeError: Se ``sex`` não for ``str`` nem ``None``.
        ValueError: Se ``sex`` não for ``"F"``, ``"M"`` ou ``None``.

    Note:
        Complexidade: tempo e espaço O(1): um ou dois sorteios numa lista de
        tamanho fixo (200).

    Examples:
        >>> import random
        >>> first_name(sex="F", rng=random.Random(1))
        'Eliane'
        >>> first_name(sex="M", rng=random.Random(1))
        'Leandro'
        >>> first_name(sex="X")
        Traceback (most recent call last):
            ...
        ValueError: sex deve ser 'F', 'M' ou None.
    """
    source = rng or random
    if sex is None:
        sex = source.choice(_SEXES)
    return source.choice(_pool(sex))


def last_name(*, particles: bool = True, rng: random.Random | None = None) -> str:
    """Sorteia um sobrenome entre os mais comuns no Brasil.

    Args:
        particles: Se ``True`` (padrão), põe a partícula de costume antes dos
            sobrenomes que quase sempre a têm (``"dos Santos"``,
            ``"da Silva"``, ``"das Graças"``). Os outros vêm sem partícula.
        rng: Gerador ``random.Random`` opcional, para resultados
            reproduzíveis. Se omitido, usa o gerador global do módulo
            ``random``.

    Returns:
        Um sobrenome, com a partícula se for o caso (ex.: ``"dos Santos"``).

    Note:
        Complexidade: tempo e espaço O(1): um sorteio numa lista de tamanho
        fixo (200) e uma consulta a um ``dict``.

    Examples:
        >>> import random
        >>> last_name(rng=random.Random(1))
        'Moreira'
        >>> last_name(rng=random.Random(174))
        'dos Santos'
        >>> last_name(particles=False, rng=random.Random(174))
        'Santos'
    """
    source = rng or random
    return _with_particle(source.choice(SURNAMES), particles)


def full_name(
    *,
    first_names: int = 1,
    surnames: int = 2,
    sex: Sex | None = None,
    particles: bool = True,
    rng: random.Random | None = None,
) -> str:
    """Sorteia um nome completo, com quantos nomes e sobrenomes você quiser.

    Nomes e sobrenomes não se repetem dentro do mesmo nome completo. Num nome
    composto (``first_names=2``), todos os nomes são do mesmo sexo.

    Args:
        first_names: Quantos nomes antes dos sobrenomes, de 1 a 200. O
            padrão, 1, dá ``"Ana Souza Lima"``; 2 dá um nome composto, como
            ``"Ana Clara Souza Lima"``.
        surnames: Quantos sobrenomes, de 1 a 200. O padrão é 2, o mais comum
            no Brasil (um da mãe e um do pai).
        sex: ``"F"``, ``"M"`` ou ``None`` (padrão) para sortear o sexo.
        particles: Se ``True`` (padrão), usa a partícula de costume em alguns
            sobrenomes (``"dos Santos"``). Ver :func:`last_name`.
        rng: Gerador ``random.Random`` opcional, para resultados
            reproduzíveis. Se omitido, usa o gerador global do módulo
            ``random``.

    Returns:
        O nome completo, com as partes separadas por um espaço.

    Raises:
        TypeError: Se ``first_names`` ou ``surnames`` não for ``int`` (ou for
            ``bool``), ou se ``sex`` não for ``str`` nem ``None``.
        ValueError: Se ``first_names`` ou ``surnames`` estiver fora de 1 a
            200, ou se ``sex`` não for ``"F"``, ``"M"`` ou ``None``.

    Note:
        Complexidade: tempo e espaço O(k) no pior caso, com
        k = ``first_names + surnames``. Como as listas têm tamanho fixo (200)
        e k <= 400, o custo é limitado: ``random.sample`` copia no máximo uma
        lista de 200 nomes.

    Examples:
        >>> import random
        >>> full_name(rng=random.Random(2026))
        'Érica da Trindade Diniz'
        >>> full_name(first_names=2, surnames=3, sex="F", rng=random.Random(2026))
        'Cláudia Érica da Trindade Diniz Ferraz'
        >>> full_name(surnames=0)
        Traceback (most recent call last):
            ...
        ValueError: surnames deve estar entre 1 e 200.
    """
    _check_count(first_names, "first_names")
    _check_count(surnames, "surnames")
    source = rng or random
    if sex is None:
        # Um sexo para o nome inteiro: não mistura "Maria" e "José".
        sex = source.choice(_SEXES)
    names = source.sample(_pool(sex), first_names)
    last = source.sample(SURNAMES, surnames)
    return " ".join(names + [_with_particle(s, particles) for s in last])
