"""Placa de veículo: padrão antigo e Mercosul.

A placa tem 7 caracteres e existe em dois padrões, que convivem nas ruas:

- **Antigo** (placa cinza, PNU): 3 letras e 4 números, escrito ``ABC-1234``.
- **Mercosul** (PIV): sequência ``LLLNLNN`` (L = letra, N = número), escrita
  sem separador, como ``ABC1C34``.

A placa não tem dígito verificador: a biblioteca só confere o formato. Não
diz se a placa existe nem a que veículo pertence (não faz consultas).

Fonte oficial: Resolução Contran nº 969/2022.
    - Art. 2º, § 3º: placa antiga com "três caracteres alfabéticos e quatro
      caracteres numéricos no padrão AAA-1111".
    - Anexo I, item 1.2: placa Mercosul com "7 (sete) caracteres
      alfanuméricos [...] na sequência LLLNLNN".
    - Anexo II: na troca da placa antiga pela Mercosul, o antepenúltimo
      caractere passa de número para letra (0 vira A, 1 vira B, ..., 9 vira
      J), e a faixa de A a J nessa posição é usada só para essa conversão.
    - Resolução: https://www.gov.br/transportes/pt-br/assuntos/transito/conteudo-contran/resolucoes/resolucao9692022.pdf/@@display-file/file
    - Anexos: https://www.gov.br/transportes/pt-br/assuntos/transito/conteudo-contran/resolucoes/resolucao9692022anexos.pdf/@@display-file/file

Examples:
    >>> from pybrdocs import placa
    >>> placa.is_valid("ABC-1234")  # padrão antigo
    True
    >>> placa.is_valid("ABC1C34")  # Mercosul
    True
    >>> placa.to_mercosul("ABC-1234")  # exemplo do Anexo II
    'ABC1C34'
"""

from __future__ import annotations

import random
import re

from ._utils import check_input, is_well_formed, only_alnum
from .exceptions import InvalidFormat, InvalidLength

__all__ = ["format", "generate", "is_valid", "to_mercosul", "to_old", "validate"]

_LENGTH = 7
_DIGITS = "0123456789"
_LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
# Anexo II da Resolução Contran 969/2022: o algarismo d vira a letra
# _CONVERSION[d] (0 -> A, ..., 9 -> J).
_CONVERSION = "ABCDEFGHIJ"
# Os dois padrões só diferem no 5º caractere (índice 4): número no antigo,
# letra no Mercosul. Por isso uma expressão cobre os dois. Só classes de
# caracteres simples, sem grupos repetidos (não há risco de ReDoS).
_PATTERN = re.compile(r"[A-Z]{3}[0-9][0-9A-Z][0-9]{2}")


def _is_old(plate: str) -> bool:
    # Recebe a placa já compacta e conferida: o 5º caractere decide o padrão.
    return plate[4] in _DIGITS


def _compact(value: str) -> str:
    # Parte comum de format, validate e das conversões: confere tipo, tamanho
    # e caracteres (ADR 0008), a quantidade de caracteres e a sequência.
    plate = only_alnum(check_input(value, "Placa", letters=True))
    if len(plate) != _LENGTH:
        # A mensagem não repete o valor recebido (LGPD, ADR 0006).
        raise InvalidLength(
            f"Placa deve ter {_LENGTH} caracteres, mas a entrada tem {len(plate)}."
        )
    if _PATTERN.fullmatch(plate) is None:
        raise InvalidFormat(
            "Placa fora do padrão: use 3 letras e 4 números (ABC-1234) ou a "
            "sequência Mercosul letra, letra, letra, número, letra, número, "
            "número (ABC1D23)."
        )
    return plate


def validate(value: str) -> str:
    """Confere a placa, antiga ou Mercosul, e diz o motivo se for inválida.

    Faz as mesmas checagens de :func:`is_valid`, mas em vez de ``False``
    lança uma exceção que explica o problema. As mensagens nunca repetem o
    valor recebido.

    Args:
        value: Placa com ou sem hífen, com letras maiúsculas ou minúsculas.

    Returns:
        Os 7 caracteres da placa, sem separador e em maiúsculas.

    Raises:
        TypeError: Se ``value`` não for ``str``.
        InvalidFormat: Se tiver caracteres não permitidos, mais de 64
            caracteres ou não seguir nenhum dos dois padrões.
        InvalidLength: Se não tiver exatamente 7 letras e números.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso, pelo mesmo motivo de
        :func:`is_valid`: o tamanho é limitado a ``MAX_INPUT_LENGTH`` (64)
        antes de qualquer varredura e a sequência tem 7 caracteres.

    Examples:
        >>> validate("abc-1234")
        'ABC1234'
        >>> validate("ABC1C34")
        'ABC1C34'
        >>> validate("1BC1234")
        Traceback (most recent call last):
            ...
        pybrdocs.exceptions.InvalidFormat: Placa fora do padrão: use 3 letras e 4 números (ABC-1234) ou a sequência Mercosul letra, letra, letra, número, letra, número, número (ABC1D23).
    """  # noqa: E501 - a saída do doctest precisa ficar numa linha.
    return _compact(value)


def is_valid(value: object) -> bool:
    """Diz se a placa tem formato válido, no padrão antigo ou no Mercosul.

    Aceita letras maiúsculas ou minúsculas, com ou sem hífen e com espaços.
    Só confere o formato: não diz se a placa existe. Por segurança, recusa
    outros caracteres e entradas com mais de 64. Nunca lança exceção:
    qualquer entrada inválida, inclusive de outro tipo, retorna ``False``.

    Args:
        value: Placa, por exemplo ``"ABC-1234"`` ou ``"ABC1C34"``.

    Returns:
        ``True`` se a placa tem 3 letras e 4 números (antiga) ou segue a
        sequência ``LLLNLNN`` (Mercosul).

    Note:
        Complexidade: tempo e espaço O(1) no pior caso. O tamanho da entrada
        é limitado a ``MAX_INPUT_LENGTH`` (64) antes de qualquer
        processamento, e a expressão regular (só classes de caracteres
        simples) percorre 7 caracteres.

    Examples:
        >>> is_valid("ABC-1234")
        True
        >>> is_valid("abc1c34")
        True
        >>> is_valid("ABC-12345")
        False
        >>> is_valid("AB1C234")
        False
        >>> is_valid(None)
        False
    """
    if not isinstance(value, str) or not is_well_formed(value, letters=True):
        return False
    plate = only_alnum(value)
    return len(plate) == _LENGTH and _PATTERN.fullmatch(plate) is not None


def format(value: str) -> str:  # noqa: A001 - nome escolhido para a API.
    """Formata a placa: ``ABC-1234`` no padrão antigo, ``ABC1D23`` no Mercosul.

    A placa antiga ganha o hífen (Art. 2º, § 3º da Resolução Contran
    969/2022). A Mercosul não tem separador (Anexo I, item 1.2) e só passa
    para maiúsculas. Não converte entre os padrões: para isso, use
    :func:`to_mercosul` ou :func:`to_old`.

    Args:
        value: Placa com ou sem hífen, com letras maiúsculas ou minúsculas.

    Returns:
        A placa em maiúsculas, com hífen se for do padrão antigo.

    Raises:
        TypeError: Se ``value`` não for ``str``.
        ValueError: Se a entrada não tiver 7 letras e números, não seguir
            nenhum dos dois padrões, tiver caracteres além de letras,
            dígitos, espaços, ``.``, ``-`` e ``/``, ou mais de 64 caracteres.
            Na prática é uma subclasse
            (:class:`~pybrdocs.exceptions.InvalidLength` ou
            :class:`~pybrdocs.exceptions.InvalidFormat`).

    Note:
        Complexidade: tempo e espaço O(1) no pior caso. O tamanho da entrada
        é limitado a ``MAX_INPUT_LENGTH`` (64) antes de qualquer
        processamento.

    Examples:
        >>> format("abc1234")
        'ABC-1234'
        >>> format("abc1c34")
        'ABC1C34'
        >>> format("ABC123")
        Traceback (most recent call last):
            ...
        pybrdocs.exceptions.InvalidLength: Placa deve ter 7 caracteres, mas a entrada tem 6.
    """  # noqa: E501 - a saída do doctest precisa ficar numa linha.
    plate = _compact(value)
    return f"{plate[:3]}-{plate[3:]}" if _is_old(plate) else plate


def to_mercosul(value: str) -> str:
    """Converte uma placa do padrão antigo para o Mercosul.

    Segue o Anexo II da Resolução Contran 969/2022: o antepenúltimo caractere
    (o 5º) passa de número para letra, com 0 virando A, 1 virando B e assim
    por diante até 9, que vira J. Uma placa que já é Mercosul volta como
    está, então dá para converter uma coluna inteira sem separar os padrões.

    Args:
        value: Placa com ou sem hífen, com letras maiúsculas ou minúsculas.

    Returns:
        A placa no padrão Mercosul, sem separador e em maiúsculas.

    Raises:
        TypeError: Se ``value`` não for ``str``.
        ValueError: Nos mesmos casos de :func:`format`.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso: a entrada é limitada
        a ``MAX_INPUT_LENGTH`` (64) e a troca é uma consulta direta numa
        tabela de 10 letras.

    Examples:
        >>> to_mercosul("ABC-1234")  # exemplo do Anexo II
        'ABC1C34'
        >>> to_mercosul("ABC1C34")
        'ABC1C34'
    """
    plate = _compact(value)
    if not _is_old(plate):
        return plate
    return plate[:4] + _CONVERSION[int(plate[4])] + plate[5:]


def to_old(value: str) -> str:
    """Converte uma placa Mercosul de volta para o padrão antigo.

    Faz o caminho inverso de :func:`to_mercosul` e serve para achar o mesmo
    veículo em sistemas que só guardam a placa antiga. Só existe volta quando
    o 5º caractere está entre A e J, a faixa que o Anexo II da Resolução
    Contran 969/2022 reserva para a conversão. Uma placa que já é do padrão
    antigo volta como está.

    Args:
        value: Placa com ou sem hífen, com letras maiúsculas ou minúsculas.

    Returns:
        A placa no padrão antigo, sem hífen e em maiúsculas. Use
        :func:`format` para acrescentar o hífen.

    Raises:
        TypeError: Se ``value`` não for ``str``.
        ValueError: Nos mesmos casos de :func:`format` e também quando a
            placa Mercosul tem do K ao Z no 5º caractere, porque então ela
            não veio de uma placa antiga
            (:class:`~pybrdocs.exceptions.InvalidFormat`).

    Note:
        Complexidade: tempo e espaço O(1) no pior caso: a entrada é limitada
        a ``MAX_INPUT_LENGTH`` (64) e a busca percorre uma tabela de 10
        letras.

    Examples:
        >>> to_old("ABC1C34")
        'ABC1234'
        >>> format(to_old("abc1c34"))
        'ABC-1234'
        >>> to_old("ABC1K34")
        Traceback (most recent call last):
            ...
        pybrdocs.exceptions.InvalidFormat: Placa Mercosul sem equivalente no padrão antigo: o 5º caractere precisa estar entre A e J.
    """  # noqa: E501 - a saída do doctest precisa ficar numa linha.
    plate = _compact(value)
    if _is_old(plate):
        return plate
    if plate[4] not in _CONVERSION:
        raise InvalidFormat(
            "Placa Mercosul sem equivalente no padrão antigo: o 5º caractere "
            "precisa estar entre A e J."
        )
    return plate[:4] + str(_CONVERSION.index(plate[4])) + plate[5:]


def generate(
    masked: bool = False,
    rng: random.Random | None = None,
    *,
    mercosul: bool = True,
) -> str:
    """Gera uma placa com formato válido para testes.

    A placa é aleatória e pode, por acaso, coincidir com a de um veículo de
    verdade. Use só em testes e dados fictícios.

    Args:
        masked: Se ``True``, devolve a placa antiga com hífen
            (``ABC-1234``). A Mercosul não tem separador, então sai igual.
        rng: Gerador ``random.Random`` opcional, para resultados
            reproduzíveis. Se omitido, usa o gerador global do módulo
            ``random``.
        mercosul: Se ``True`` (padrão), gera no padrão Mercosul, o único
            emitido hoje; se ``False``, no padrão antigo.

    Returns:
        Uma placa com formato válido.

    Note:
        Complexidade: tempo e espaço O(1). São 7 sorteios, sem repetição:
        toda combinação sorteada já é uma placa com formato válido.

    Examples:
        >>> import random
        >>> generate(rng=random.Random(2026))
        'DKQ8U13'
        >>> generate(masked=True, rng=random.Random(2026), mercosul=False)
        'DKQ-8139'
        >>> is_valid(generate())
        True
    """
    source = rng or random
    letters = "".join(source.choice(_LETTERS) for _ in range(3))
    first = source.choice(_DIGITS)
    middle = source.choice(_LETTERS if mercosul else _DIGITS)
    last = "".join(source.choice(_DIGITS) for _ in range(2))
    plate = letters + first + middle + last
    return format(plate) if masked else plate
