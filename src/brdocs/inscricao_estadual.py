"""Inscrição estadual (IE): validação, formatação e geração, por UF.

Cada UF tem a sua regra de tamanho, máscara e dígito verificador (DV), então
todas as funções recebem a UF no parâmetro obrigatório ``uf`` (só por nome). Por
isso este módulo **não cumpre** o protocolo ``brdocs.types.Document`` (ADR
0014). UFs suportadas: ``SUPPORTED_UFS`` (SP, MG, RJ, PR e RS por ora). Uma UF
fora dela lança ``ValueError``. Só inscrições numéricas: a de produtor rural de
SP (começa com ``P``) não é suportada.

Fonte de todas as regras: os "roteiros de crítica" das secretarias de fazenda,
publicados pelo Sintegra em ``http://www.sintegra.gov.br/Cad_Estados/cad_UF.html``
(SP, MG, RJ, PR e RS) e, para o PR, também em
https://www.fazenda.pr.gov.br/Pagina/calculo-digito-verificador.

Pontos sem fonte oficial completa (ver o ``README_DETAILED.md``):

* **RJ:** a página do Sintegra traz só a regra do resto (0 ou 1 dá DV 0). Os pesos
  ``2 7 6 5 4 3 2`` vêm de um site independente (Buscador NCM) que diz citá-la, e
  a máscara ``00.000.00-0`` também.
* **MG:** a página não diz o que fazer quando a soma do 1º DV já é múltiplo de
  10; aqui o DV é 0, como nas outras implementações.
* **SP:** o roteiro tem um erro de digitação no exemplo do 2º DV (118 em vez de
  125); vale o cálculo, que bate com o número do exemplo.
* As máscaras são as dos exemplos do Sintegra (SP, MG, PR, RS).

Examples:
    >>> from brdocs import inscricao_estadual as ie
    >>> ie.is_valid("110.042.490.114", uf="SP")
    True
    >>> ie.format("062307904 0081", uf="MG")
    '062.307.904/0081'
    >>> ie.SUPPORTED_UFS
    ('MG', 'PR', 'RJ', 'RS', 'SP')
"""

from __future__ import annotations

import random

from ._utils import check_input, is_well_formed, only_digits
from .exceptions import InvalidChecksum, InvalidLength

__all__ = ["SUPPORTED_UFS", "format", "generate", "is_valid", "validate"]

# Tamanho em dígitos de cada UF.
_LENGTH = {"MG": 13, "PR": 10, "RJ": 8, "RS": 10, "SP": 12}
SUPPORTED_UFS: tuple[str, ...] = tuple(sorted(_LENGTH))

_SP_FIRST = (1, 3, 4, 5, 6, 7, 8, 10)
_SP_SECOND = (3, 2, 10, 9, 8, 7, 6, 5, 4, 3, 2)
_RJ = (2, 7, 6, 5, 4, 3, 2)
_PR_FIRST = (3, 2, 7, 6, 5, 4, 3, 2)
_PR_SECOND = (4, 3, 2, 7, 6, 5, 4, 3, 2)
_RS = (2, 9, 8, 7, 6, 5, 4, 3, 2)


def _weighted(digits: str, weights: tuple[int, ...]) -> int:
    return sum(int(d) * w for d, w in zip(digits, weights, strict=True))


def _zero_if_small(total: int) -> str:
    # Módulo 11 comum (RJ, PR e 2º DV de MG): resto 0 ou 1 dá DV 0; senão,
    # 11 menos o resto.
    rest = total % 11
    return "0" if rest <= 1 else str(11 - rest)


def _fill_sp(digits: str) -> str:
    # 9º e 12º dígitos são DVs; o DV é o algarismo mais à direita do resto
    # da divisão por 11 (resto 10 vira 0).
    first = str(_weighted(digits[:8], _SP_FIRST) % 11 % 10)
    head = digits[:8] + first + digits[9:11]
    return head + str(_weighted(head, _SP_SECOND) % 11 % 10)


def _fill_mg(digits: str) -> str:
    # 1º DV: põe um 0 depois dos 3 dígitos do município, multiplica os 12
    # dígitos (sem os DVs) por 1 e 2 alternados, soma os algarismos de cada
    # produto e subtrai da dezena exata imediatamente superior (soma múltipla
    # de 10: DV 0, o que o roteiro não diz).
    spread = digits[:3] + "0" + digits[3:11]
    total = 0
    for position, char in enumerate(spread):
        product = int(char) * (1 if position % 2 == 0 else 2)
        total += product // 10 + product % 10
    first = str((10 - total % 10) % 10)
    # 2º DV: os 11 dígitos mais o 1º DV, da direita para a esquerda, pesos 2 a
    # 11 (e de novo 2, 3...).
    head = digits[:11] + first
    weights = tuple((i % 10) + 2 for i in range(len(head)))[::-1]
    return head + _zero_if_small(_weighted(head, weights))


def _fill_rj(digits: str) -> str:
    return digits[:7] + _zero_if_small(_weighted(digits[:7], _RJ))


def _fill_pr(digits: str) -> str:
    first = _zero_if_small(_weighted(digits[:8], _PR_FIRST))
    return (
        digits[:8] + first + _zero_if_small(_weighted(digits[:8] + first, _PR_SECOND))
    )


def _fill_rs(digits: str) -> str:
    # Diferença 10 ou 11 dá DV 0.
    dv = 11 - _weighted(digits[:9], _RS) % 11
    return digits[:9] + str(0 if dv > 9 else dv)


_FILL = {"MG": _fill_mg, "PR": _fill_pr, "RJ": _fill_rj, "RS": _fill_rs, "SP": _fill_sp}
_NAME = "Inscrição estadual"


def _uf(uf: object) -> str:
    # A UF errada é erro de uso, não de valor (ADR 0014): lança até em is_valid.
    if not isinstance(uf, str):
        raise TypeError(f"uf deve ser informado como str, não {type(uf).__name__}")
    code = uf.strip().upper()
    if code not in _LENGTH:
        raise ValueError(
            f"UF sem regra suportada; as UFs suportadas são {', '.join(SUPPORTED_UFS)}."
        )
    return code


def _digits(value: str, code: str) -> str:
    digits = only_digits(check_input(value, _NAME))
    if len(digits) != _LENGTH[code]:
        # A mensagem não repete o valor recebido (LGPD, ADR 0006).
        raise InvalidLength(
            f"{_NAME} de {code} deve ter {_LENGTH[code]} dígitos, "
            f"mas a entrada tem {len(digits)}."
        )
    return digits


def _mask(digits: str, code: str) -> str:
    d = digits
    if code == "SP":
        return f"{d[:3]}.{d[3:6]}.{d[6:9]}.{d[9:]}"
    if code == "MG":
        return f"{d[:3]}.{d[3:6]}.{d[6:9]}/{d[9:]}"
    if code == "RJ":
        return f"{d[:2]}.{d[2:5]}.{d[5:7]}-{d[7]}"
    if code == "PR":
        return f"{d[:3]}.{d[3:8]}-{d[8:]}"
    return f"{d[:3]}/{d[3:]}"  # RS


def validate(value: str, *, uf: str) -> str:
    """Confere a inscrição estadual e diz o motivo se for inválida.

    Faz as mesmas checagens de :func:`is_valid`, mas em vez de ``False``
    lança uma exceção que explica o problema. As mensagens nunca repetem o
    valor recebido.

    Args:
        value: Inscrição estadual, com ou sem pontuação.
        uf: Sigla da UF (``"SP"``, ``"MG"``, ``"RJ"``, ``"PR"`` ou ``"RS"``),
            em maiúsculas ou minúsculas.

    Returns:
        Os dígitos, sem pontuação.

    Raises:
        TypeError: Se ``value`` ou ``uf`` não for ``str``.
        ValueError: Se ``uf`` não estiver em ``SUPPORTED_UFS``.
        InvalidFormat: Se ``value`` tiver caracteres não permitidos ou mais de
            64 caracteres.
        InvalidLength: Se não tiver o número de dígitos da UF.
        InvalidChecksum: Se os dígitos verificadores não conferirem.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso, pelo mesmo motivo de
        :func:`is_valid`: o tamanho é limitado a ``MAX_INPUT_LENGTH`` (64)
        antes de qualquer varredura e o cálculo percorre no máximo 13 dígitos.

    Examples:
        >>> validate("110.042.490.114", uf="SP")
        '110042490114'
        >>> validate("110.042.490.115", uf="SP")
        Traceback (most recent call last):
            ...
        brdocs.exceptions.InvalidChecksum: Inscrição estadual de SP com dígito verificador incorreto.
    """  # noqa: E501 - a saída do doctest precisa ficar numa linha.
    code = _uf(uf)
    digits = _digits(value, code)
    if _FILL[code](digits) != digits:
        raise InvalidChecksum(f"{_NAME} de {code} com dígito verificador incorreto.")
    return digits


def is_valid(value: object, *, uf: str) -> bool:
    """Diz se a inscrição estadual é válida na UF informada.

    Aceita o número com ou sem pontuação. Por segurança, recusa entradas com
    outros caracteres (letras, HTML, quebras de linha) ou com mais de 64
    caracteres. Nunca lança exceção por causa do ``value``: qualquer entrada
    inválida, inclusive de outro tipo, retorna ``False``. A UF errada é erro de
    uso e lança (ADR 0014). Não diz se a inscrição existe ou está ativa.

    Args:
        value: Inscrição estadual, por exemplo ``"110.042.490.114"``.
        uf: Sigla da UF (``"SP"``, ``"MG"``, ``"RJ"``, ``"PR"`` ou ``"RS"``),
            em maiúsculas ou minúsculas.

    Returns:
        ``True`` se o número tem o tamanho da UF e os dígitos verificadores
        conferem.

    Raises:
        TypeError: Se ``uf`` não for ``str``.
        ValueError: Se ``uf`` não estiver em ``SUPPORTED_UFS``.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso. O tamanho da entrada
        é limitado a ``MAX_INPUT_LENGTH`` (64) antes de qualquer processamento,
        e o cálculo percorre no máximo 13 dígitos (quantidade fixa).

    Examples:
        >>> is_valid("110.042.490.114", uf="SP")
        True
        >>> is_valid("110.042.490.114", uf="RJ")
        False
        >>> is_valid(None, uf="SP")
        False
        >>> is_valid("1", uf="BA")
        Traceback (most recent call last):
            ...
        ValueError: UF sem regra suportada; as UFs suportadas são MG, PR, RJ, RS, SP.
    """
    code = _uf(uf)
    if not isinstance(value, str) or not is_well_formed(value):
        return False
    digits = only_digits(value)
    return len(digits) == _LENGTH[code] and _FILL[code](digits) == digits


def format(value: str, *, uf: str) -> str:  # noqa: A001 - nome escolhido para a API.
    """Formata a inscrição estadual com a máscara da UF.

    Máscaras: SP ``000.000.000.000``, MG ``000.000.000/0000``, RJ
    ``00.000.00-0``, PR ``000.00000-00`` e RS ``000/0000000``. Só confere a
    quantidade de dígitos; não confere os dígitos verificadores. Use
    :func:`is_valid` antes se precisar dessa garantia.

    Args:
        value: Inscrição com ou sem pontuação.
        uf: Sigla da UF.

    Returns:
        A inscrição com a máscara da UF.

    Raises:
        TypeError: Se ``value`` ou ``uf`` não for ``str``.
        ValueError: Se ``uf`` não estiver em ``SUPPORTED_UFS``, ou se a
            entrada não tiver o número de dígitos da UF, tiver caracteres
            além de dígitos, espaços, ``.``, ``-`` e ``/``, ou mais de 64
            caracteres. Na prática é uma subclasse
            (:class:`~brdocs.exceptions.InvalidLength` ou
            :class:`~brdocs.exceptions.InvalidFormat`).

    Note:
        Complexidade: tempo e espaço O(1) no pior caso. O tamanho da entrada
        é limitado a ``MAX_INPUT_LENGTH`` (64) antes de qualquer
        processamento.

    Examples:
        >>> format("110042490114", uf="SP")
        '110.042.490.114'
        >>> format("2243658792", uf="RS")
        '224/3658792'
        >>> format("123", uf="SP")
        Traceback (most recent call last):
            ...
        brdocs.exceptions.InvalidLength: Inscrição estadual de SP deve ter 12 dígitos, mas a entrada tem 3.
    """  # noqa: E501 - a saída do doctest precisa ficar numa linha.
    code = _uf(uf)
    return _mask(_digits(value, code), code)


def generate(masked: bool = False, rng: random.Random | None = None, *, uf: str) -> str:
    """Gera uma inscrição estadual válida para testes, na UF informada.

    O número é matematicamente válido, mas é aleatório: pode, por acaso,
    coincidir com o de um contribuinte real. Use só em testes e dados fictícios.

    Args:
        masked: Se ``True``, devolve com a máscara da UF.
        rng: Gerador ``random.Random`` opcional, para resultados
            reproduzíveis. Se omitido, usa o gerador global do módulo
            ``random``.
        uf: Sigla da UF.

    Returns:
        Uma inscrição válida na UF.

    Raises:
        TypeError: Se ``uf`` não for ``str``.
        ValueError: Se ``uf`` não estiver em ``SUPPORTED_UFS``.

    Note:
        Complexidade: tempo e espaço O(1), sem nova tentativa: até 13 sorteios
        e o cálculo dos dígitos verificadores (quantidade fixa).

    Examples:
        >>> import random
        >>> generate(rng=random.Random(2026), uf="RS")
        '1588139988'
        >>> is_valid(generate(uf="SP"), uf="SP")
        True
    """
    code = _uf(uf)
    source = rng or random
    # Os dígitos nas posições dos DVs são sobrescritos por _fill.
    raw = "".join(str(source.randint(0, 9)) for _ in range(_LENGTH[code]))
    number = _FILL[code](raw)
    return _mask(number, code) if masked else number
