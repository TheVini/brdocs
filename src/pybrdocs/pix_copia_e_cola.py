"""Pix copia e cola (BR Code): confere o formato e o CRC16 do código.

O "Pix copia e cola" é o texto do BR Code, o mesmo que vai dentro do QR Code
do Pix. Ele é uma sequência de campos ``IITT<valor>``: ``II`` é o número do
campo (2 dígitos), ``TT`` o tamanho do valor (2 dígitos) e depois vem o valor.
O último campo é o ``63``, o CRC16, de 4 dígitos hexadecimais.

Este módulo **não é documento** (ADR 0037): não tem ``format`` nem ``generate``
e fica fora do contrato :class:`pybrdocs.types.Document`. Ele também é a
exceção ao limite de 64 caracteres do ADR 0008: o código tem até
``MAX_PAYLOAD_LENGTH`` (512) caracteres, com letras, espaços e símbolos.

Fonte oficial: Banco Central, *Manual de Padrões para Iniciação do Pix*,
versão 2.10.0, seção 2.5 (GUI ``br.gov.bcb.pix``, faixas 26 a 51), 2.6 (QR Code
estático) e 2.7 (QR Code dinâmico). O manual traz o CRC: polinômio 0x1021,
valor inicial 0xFFFF (CRC-16/CCITT-FALSE), calculado sobre o código inteiro,
incluindo o ``6304`` do campo 63. Os exemplos do manual (CRC ``1D3D``, estático,
e ``64E4``, dinâmico) são vetores de teste.
https://www.bcb.gov.br/content/estabilidadefinanceira/pix/Regulamento_Pix/II_ManualdePadroesparaIniciacaodoPix.pdf

**Escrito de memória** (o Manual do BR Code, da EMV, não foi lido): o limite de
512 caracteres do código, os tamanhos máximos do nome (25) e da cidade (15) do
recebedor, o formato do valor do campo 54, os valores ``11`` e ``12`` do campo
01 e a regra de que o campo 00 vem primeiro e o 63 por último.

Só confere o formato e o CRC. Não diz se a chave existe, a quem pertence, nem
se a cobrança existe ou está paga, e não acessa a URL do código dinâmico.

Examples:
    >>> from pybrdocs import pix_copia_e_cola
    >>> codigo = (
    ...     "00020126580014br.gov.bcb.pix0136123e4567-e12b-12d1-a456-426655440000"
    ...     "5204000053039865802BR5913Fulano de Tal6008BRASILIA62070503***63041D3D"
    ... )
    >>> pix_copia_e_cola.is_valid(codigo)
    True
    >>> pix_copia_e_cola.is_valid(codigo[:-4] + "0000")
    False
"""

from __future__ import annotations

import re

from .exceptions import InvalidChecksum, InvalidFormat, InvalidLength

__all__ = ["MAX_PAYLOAD_LENGTH", "is_valid", "validate"]

# Escrito de memória (EMV QRCPS-MPM): o código inteiro tem até 512 caracteres.
MAX_PAYLOAD_LENGTH = 512

# Só ASCII imprimível (espaço a "~"): sem quebra de linha nem caractere de
# controle (segurança, como no ADR 0008) e sem acento (o Pix usa ASCII).
_PRINTABLE = re.compile(r"[ -~]*")
_AMOUNT = re.compile(r"[0-9]+(?:\.[0-9]{1,2})?")
_CRC = re.compile(r"[0-9A-Fa-f]{4}")
_TXID = re.compile(r"[A-Za-z0-9]{1,25}")
_DIGITS4 = re.compile(r"[0-9]{4}")

_GUI = "br.gov.bcb.pix"
_MAX_AMOUNT_LENGTH = 13  # escrito de memória (EMV): valor do campo 54.
_MAX_NAME_LENGTH = 25  # campo 59, escrito de memória (EMV).
_MAX_CITY_LENGTH = 15  # campo 60, escrito de memória (EMV).


def _crc16(text: str) -> str:
    """CRC-16/CCITT-FALSE (polinômio 0x1021, início 0xFFFF) em 4 hex maiúsculos.

    Note:
        Complexidade: tempo O(n) e espaço O(1), com n = ``len(text)`` limitado
        a ``MAX_PAYLOAD_LENGTH`` (512): 8 passos por caractere, sem tabela.

    Examples:
        >>> _crc16("123456789")
        '29B1'
    """
    crc = 0xFFFF
    for byte in text.encode("ascii"):
        crc ^= byte << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) if crc & 0x8000 else crc << 1
            crc &= 0xFFFF
    return f"{crc:04X}"


def _fields(text: str, where: str) -> dict[str, str]:
    """Lê uma sequência de campos ``IITT<valor>`` e devolve ``{id: valor}``.

    Lança ``InvalidFormat`` se o tamanho de algum campo não bate, se sobrar ou
    faltar texto, ou se um número de campo se repetir. A mensagem diz só onde
    (``where``), nunca o conteúdo (LGPD, ADR 0006).

    Note:
        Complexidade: tempo e espaço O(n), com n = ``len(text)`` (no máximo
        512). Cada campo é lido uma vez, por índice, sem expressão regular.
    """
    found: dict[str, str] = {}
    pos = 0
    while pos < len(text):
        header = text[pos : pos + 4]
        if len(header) < 4 or not header.isascii() or not header.isdigit():
            raise InvalidFormat(
                f"Pix copia e cola inválido: campo mal formado em {where}."
            )
        field_id, size = header[:2], int(header[2:])
        value = text[pos + 4 : pos + 4 + size]
        if len(value) != size:
            raise InvalidFormat(
                f"Pix copia e cola inválido: tamanho do campo {field_id} "
                f"({where}) passa do fim do código."
            )
        if field_id in found:
            raise InvalidFormat(
                f"Pix copia e cola inválido: campo {field_id} repetido ({where})."
            )
        found[field_id] = value
        pos += 4 + size
    return found


def _check_pix_account(fields: dict[str, str]) -> None:
    """Confere o campo 26 a 51 do Pix (GUI e chave ou URL)."""
    accounts = [
        _fields(value, f"campo {field_id}")
        for field_id, value in fields.items()
        if "26" <= field_id <= "51"
        and value[:4] == "0014"
        and value[4:18].lower() == _GUI
    ]
    if not accounts:
        raise InvalidFormat(
            f"Pix copia e cola inválido: falta o campo 26 a 51 com o GUI {_GUI}."
        )
    for account in accounts:
        # Estático traz a chave (01); dinâmico traz a URL (25); um ou outro.
        if ("01" in account) == ("25" in account):
            raise InvalidFormat(
                "Pix copia e cola inválido: o campo do Pix deve ter a chave (01) "
                "ou a URL (25), e só um deles."
            )
        content = account.get("01", account.get("25", ""))
        # O máximo de 77 caracteres (manual do Pix, seções 2.6.1 e 2.7) já
        # decorre do limite de 99 do campo 26 a 51; falta só recusar o vazio.
        if not content:
            raise InvalidFormat("Pix copia e cola inválido: chave ou URL vazia.")


def validate(value: str) -> str:
    """Confere o Pix copia e cola e diz o motivo se for inválido.

    Faz as mesmas checagens de :func:`is_valid`, mas em vez de ``False``
    lança uma exceção que explica o problema. As mensagens nunca repetem o
    valor recebido.

    Confere: só ASCII imprimível e até ``MAX_PAYLOAD_LENGTH`` caracteres; os
    campos ``IITT<valor>`` sem sobra nem repetição; campo 00 primeiro, com
    ``01``; campo 01 (se houver) ``11`` ou ``12``; um campo 26 a 51 do Pix
    (GUI ``br.gov.bcb.pix``, sem diferenciar maiúsculas) com chave (01) ou URL
    (25); 52 com 4 dígitos; 53 igual a ``986``; 54 (se houver) como ``123.45``;
    58 igual a ``BR``; 59 (1 a 25) e 60 (1 a 15) preenchidos; 62 presente, com o
    txid (05) de 1 a 25 letras e dígitos ou ``***``; e o campo 63 por último,
    com o CRC16 certo (4 dígitos hexadecimais, maiúsculos ou minúsculos).

    Args:
        value: O código copiado, como está. Espaços e quebras de linha nas
            pontas são ignorados.

    Returns:
        O código sem os espaços das pontas.

    Raises:
        TypeError: Se ``value`` não for ``str``.
        InvalidLength: Se tiver mais de ``MAX_PAYLOAD_LENGTH`` caracteres.
        InvalidFormat: Se tiver caracteres não permitidos ou a estrutura dos
            campos estiver errada.
        InvalidChecksum: Se a estrutura estiver certa mas o CRC16 não bater.

    Note:
        Complexidade: tempo e espaço O(n) no pior caso, com n = tamanho do
        código, limitado a ``MAX_PAYLOAD_LENGTH`` (512) por ``len`` antes de
        qualquer varredura; logo é O(1) na prática. Os campos são lidos por
        índice (uma passagem) e o CRC faz 8 passos por caractere.

    Examples:
        >>> codigo = (
        ...     "00020126580014br.gov.bcb.pix0136123e4567-e12b-12d1-a456-426655440000"
        ...     "5204000053039865802BR5913Fulano de Tal6008BRASILIA62070503***63041D3D"
        ... )
        >>> validate(codigo) == codigo
        True
        >>> validate("00020163040000")
        Traceback (most recent call last):
            ...
        pybrdocs.exceptions.InvalidFormat: Pix copia e cola inválido: falta o campo 26 a 51 com o GUI br.gov.bcb.pix.
    """  # noqa: E501 - a saída do doctest precisa ficar numa linha.
    if not isinstance(value, str):  # pyright: ignore[reportUnnecessaryIsInstance]
        raise TypeError(
            f"Pix copia e cola deve ser str, mas recebeu {type(value).__name__}."
        )
    # O tamanho é checado antes de copiar ou varrer a entrada (ADR 0008).
    if len(value) > MAX_PAYLOAD_LENGTH + 64:
        raise InvalidLength(
            f"Pix copia e cola deve ter no máximo {MAX_PAYLOAD_LENGTH} caracteres."
        )
    code = value.strip(" \t\r\n")
    if len(code) > MAX_PAYLOAD_LENGTH:
        raise InvalidLength(
            f"Pix copia e cola deve ter no máximo {MAX_PAYLOAD_LENGTH} caracteres."
        )
    if _PRINTABLE.fullmatch(code) is None:
        raise InvalidFormat(
            "Pix copia e cola inválido: só caracteres ASCII imprimíveis."
        )
    fields = _fields(code, "código")
    _check_structure(code, fields)
    if _crc16(code[:-4]) != code[-4:].upper():
        # O CRC calculado e o recebido não são mostrados: o recebido faz parte
        # do código (LGPD, ADR 0006).
        raise InvalidChecksum("Pix copia e cola inválido: o CRC16 não confere.")
    return code


def _check_structure(code: str, fields: dict[str, str]) -> None:
    """Confere os campos obrigatórios e seus formatos (tudo menos o CRC)."""
    if not code.startswith("000201") or fields.get("00") != "01":
        raise InvalidFormat(
            "Pix copia e cola inválido: o código deve começar com 000201."
        )
    if next(reversed(fields)) != "63" or len(fields["63"]) != 4:
        raise InvalidFormat(
            "Pix copia e cola inválido: o campo 63 (CRC16) deve ser o último."
        )
    if _CRC.fullmatch(fields["63"]) is None:
        raise InvalidFormat(
            "Pix copia e cola inválido: o CRC16 deve ter 4 dígitos hexadecimais."
        )
    if fields.get("01", "11") not in {"11", "12"}:
        raise InvalidFormat("Pix copia e cola inválido: o campo 01 deve ser 11 ou 12.")
    _check_pix_account(fields)
    if _DIGITS4.fullmatch(fields.get("52", "")) is None:
        raise InvalidFormat("Pix copia e cola inválido: o campo 52 deve ter 4 dígitos.")
    if fields.get("53") != "986":
        raise InvalidFormat(
            "Pix copia e cola inválido: o campo 53 deve ser 986 (real)."
        )
    amount = fields.get("54")
    if amount is not None and (
        len(amount) > _MAX_AMOUNT_LENGTH or _AMOUNT.fullmatch(amount) is None
    ):
        raise InvalidFormat(
            "Pix copia e cola inválido: o campo 54 (valor) está mal formado."
        )
    if fields.get("58") != "BR":
        raise InvalidFormat("Pix copia e cola inválido: o campo 58 deve ser BR.")
    if not 1 <= len(fields.get("59", "")) <= _MAX_NAME_LENGTH:
        raise InvalidFormat(
            "Pix copia e cola inválido: o campo 59 (nome) deve ter 1 a 25 caracteres."
        )
    if not 1 <= len(fields.get("60", "")) <= _MAX_CITY_LENGTH:
        raise InvalidFormat(
            "Pix copia e cola inválido: o campo 60 (cidade) deve ter 1 a 15 caracteres."
        )
    if "62" not in fields:
        raise InvalidFormat(
            "Pix copia e cola inválido: falta o campo 62 (dados adicionais)."
        )
    extra = _fields(fields["62"], "campo 62")
    txid = extra.get("05")
    if txid is None or (txid != "***" and _TXID.fullmatch(txid) is None):
        raise InvalidFormat(
            "Pix copia e cola inválido: o txid (62-05) deve ter 1 a 25 letras "
            "e dígitos, ou ***."
        )


def is_valid(value: object) -> bool:
    """Diz se o Pix copia e cola tem formato e CRC16 corretos.

    Nunca lança exceção: qualquer entrada inválida, inclusive de outro tipo,
    retorna ``False``. Só confere o código: não diz se a chave existe, se a
    cobrança existe ou está paga, e não acessa a URL do código dinâmico. Use
    :func:`validate` para saber o motivo.

    Args:
        value: O código copiado, por exemplo ``"00020126..."``.

    Returns:
        ``True`` se ``validate`` aceitaria o código.

    Note:
        Complexidade: tempo e espaço O(1) na prática; é O(n) com n limitado a
        ``MAX_PAYLOAD_LENGTH`` (512), como :func:`validate`.

    Examples:
        >>> is_valid("00020126")
        False
        >>> is_valid(None)
        False
    """
    if not isinstance(value, str):
        return False
    try:
        validate(value)
    except ValueError:
        return False
    return True
