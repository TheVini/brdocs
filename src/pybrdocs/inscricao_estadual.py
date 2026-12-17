"""Inscrição estadual (IE): validação, formatação e geração, por UF.

Cada UF tem a sua regra de tamanho, máscara e dígito verificador (DV), então
todas as funções recebem a UF no parâmetro obrigatório ``uf`` (só por nome). Por
isso este módulo **não cumpre** o protocolo ``pybrdocs.types.Document`` (ADR
0014). UFs suportadas: ``SUPPORTED_UFS``. Uma UF fora dela lança
``ValueError``. Só inscrições numéricas: a de produtor rural de SP (começa com
``P``) não é suportada.

Fonte de todas as regras: os "roteiros de crítica" das secretarias de fazenda,
publicados pelo Sintegra em ``http://www.sintegra.gov.br/Cad_Estados/cad_UF.html``
(troque ``UF`` pela sigla), conferidos em 2026-12-16. Também: para o PR,
https://www.fazenda.pr.gov.br/Pagina/calculo-digito-verificador, e para GO, o
roteiro da Secretaria da Economia em
https://goias.gov.br/economia/roteiro-de-critica-da-inscricao-estadual-de-goias/.

Pontos sem fonte oficial completa (ver o ``README_DETAILED.md``):

* **RJ:** a página do Sintegra traz só a regra do resto (0 ou 1 dá DV 0). Os pesos
  ``2 7 6 5 4 3 2`` vêm de um site independente (Buscador NCM) que diz citá-la, e
  a máscara ``00.000.00-0`` também.
* **MG:** a página não diz o que fazer quando a soma do 1º DV já é múltiplo de
  10; aqui o DV é 0, como nas outras implementações.
* **SP:** o roteiro tem um erro de digitação no exemplo do 2º DV (118 em vez de
  125); vale o cálculo, que bate com o número do exemplo.
* **BA:** a página só diz o que fazer com resto 0 (e 1, no módulo 11) no 2º DV;
  aqui o 1º DV segue a mesma regra, como nas outras implementações. Não há
  exemplo de módulo 11 com 9 dígitos.
* **GO:** o Sintegra aceita o prefixo 10, 11 ou de 20 a 29 e dá DV 0 para resto
  1; o roteiro da própria secretaria aceita 10, 11 ou 15 e dá DV 1 para resto 1
  entre 10103105 e 10119997, e aceita DV 0 ou 1 em 11094402. Aqui valem os dois
  roteiros juntos: prefixos 10, 11, 15 e 20 a 29, com as exceções da secretaria.
* **PE:** no formato antigo (CACEPE, 14 dígitos), o texto do Sintegra não diz o
  que fazer quando 11 menos o resto passa de 9; aqui se subtrai 10, como no
  programa de exemplo da mesma página.
* **AM:** o roteiro não traz exemplo. A página tem o título "Estado do Acre" e o
  cabeçalho do Amazonas; a regra (pesos 9 a 2) é a mesma de SC.
* **MA:** a página tem o título "Estado do Acre" e o cabeçalho do Maranhão; o
  exemplo não tem pontuação, então ``format`` devolve os 9 dígitos juntos.
* **MT:** o roteiro escreve 10 dígitos e o DV (``0013000001-9``), com zeros à
  esquerda; aqui só valem os 11 dígitos (inscrições antigas mais curtas
  precisam ser completadas com zeros antes).
* **DF:** a página do Sintegra só tem imagens que não consegui ler. Os pesos
  (``4 3 2 9 8 7 6 5 4 3 2`` e ``5 4 3 2 9 8 7 6 5 4 3 2``), a regra do resto e
  a máscara ``00.000000.000-00`` vêm do Buscador NCM, que diz citar o roteiro
  (como no RJ). Nenhum prefixo é conferido.
* **MS:** o roteiro não traz exemplo nem máscara; a máscara ``00.000.000-0`` é
  a de outras bibliotecas.
* **PB:** a página do Sintegra traz o mesmo exemplo do CE (``06000001-5``).
* **RN:** aceita 9 ou 10 dígitos; ``generate`` gera com 10, o formato que o
  roteiro chama de ampliado.
* **RO e TO:** aceitam também o formato antigo (RO: 9 dígitos, até 2000; TO:
  11 dígitos, até 2003), e ``generate`` gera no atual. O formato atual do TO
  (9 dígitos) vem da página da Secretaria da Fazenda do TO
  (http://www2.sefaz.to.gov.br/Servicos/Sintegra/calinse.htm); o Sintegra só
  traz o antigo.
* **RR:** a página não diz com todas as letras que o prefixo 24 é obrigatório,
  mas todos os exemplos começam com ele.
* **AP:** a página não diz que parcela usar abaixo de 03000001; aqui vale a da
  primeira faixa.
* As máscaras dos outros são as dos exemplos do Sintegra; AL, MA, PI e AP não
  têm pontuação no exemplo, então ``format`` devolve os dígitos juntos, e as
  do TO usam espaços.

Examples:
    >>> from pybrdocs import inscricao_estadual as ie
    >>> ie.is_valid("110.042.490.114", uf="SP")
    True
    >>> ie.format("062307904 0081", uf="MG")
    '062.307.904/0081'
    >>> "BA" in ie.SUPPORTED_UFS
    True
"""

from __future__ import annotations

import random
from collections.abc import Callable

from ._utils import check_input, is_well_formed, only_digits
from .exceptions import InvalidChecksum, InvalidFormat, InvalidLength

__all__ = ["SUPPORTED_UFS", "format", "generate", "is_valid", "validate"]

# Máscara de cada UF e tamanho: cada "0" é um dígito. Quando a UF aceita mais
# de um tamanho, generate usa o primeiro da lista (o formato atual).
_MASKS: dict[str, dict[int, str]] = {
    "AC": {13: "00.000.000/000-00"},
    "AL": {9: "000000000"},
    "AM": {9: "00.000.000-0"},
    "AP": {9: "000000000"},
    "BA": {9: "0000000-00", 8: "000000-00"},
    "CE": {9: "00000000-0"},
    "DF": {13: "00.000000.000-00"},
    "ES": {9: "00000000-0"},
    "GO": {9: "00.000.000-0"},
    "MA": {9: "000000000"},
    "MG": {13: "000.000.000/0000"},
    "MS": {9: "00.000.000-0"},
    "MT": {11: "0000000000-0"},
    "PA": {9: "00000000-0"},
    "PB": {9: "00000000-0"},
    "PE": {9: "0000000-00", 14: "00.0.000.0000000-0"},
    "PI": {9: "000000000"},
    "PR": {10: "000.00000-00"},
    "RJ": {8: "00.000.00-0"},
    "RN": {10: "00.0.000.000-0", 9: "00.000.000-0"},
    "RO": {14: "0000000000000-0", 9: "000.00000-0"},
    "RR": {9: "00000000-0"},
    "RS": {10: "000/0000000"},
    "SC": {9: "000.000.000"},
    "SE": {9: "00000000-0"},
    "SP": {12: "000.000.000.000"},
    "TO": {9: "00 000000 0", 11: "00 00 000000 0"},
}
SUPPORTED_UFS: tuple[str, ...] = tuple(sorted(_MASKS))

# Prefixos exigidos (dois primeiros dígitos), quando o roteiro exige algum.
# Em AL o 3º dígito também é conferido (tipo de empresa: 0 normal, 3 produtor
# rural, 5 substituta, 7 microempresa ambulante e 8 microempresa).
_PREFIXES: dict[str, tuple[str, ...]] = {
    "AC": ("01",),
    "AL": ("240", "243", "245", "247", "248"),
    "AP": ("03",),
    "GO": ("10", "11", "15", *(str(n) for n in range(20, 30))),
    "MA": ("12",),
    "MS": ("28", "50"),
    "PA": ("15", "75", "76", "77", "78", "79"),
    "RN": ("20",),
    "RR": ("24",),
}
# No TO antigo (11 dígitos), o 3º e o 4º dígitos são o tipo de empresa: 01
# produtor rural, 02 indústria e comércio, 03 empresa rudimentar e 99 cadastro
# antigo. Não entram no cálculo do DV.
_TO_TYPES = ("01", "02", "03", "99")

_SP_FIRST = (1, 3, 4, 5, 6, 7, 8, 10)
_SP_SECOND = (3, 2, 10, 9, 8, 7, 6, 5, 4, 3, 2)
_RJ = (2, 7, 6, 5, 4, 3, 2)
_PR_FIRST = (3, 2, 7, 6, 5, 4, 3, 2)
_PR_SECOND = (4, 3, 2, 7, 6, 5, 4, 3, 2)
_RS = (2, 9, 8, 7, 6, 5, 4, 3, 2)
_PE_OLD = (5, 4, 3, 2, 1, 9, 8, 7, 6, 5, 4, 3, 2)
_MT = (3, 2, 9, 8, 7, 6, 5, 4, 3, 2)
_DF_FIRST = (4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2)
_DF_SECOND = (5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2)
_RO_NEW = (6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2)


def _weighted(digits: str, weights: tuple[int, ...]) -> int:
    return sum(int(d) * w for d, w in zip(digits, weights, strict=True))


def _down_to_two(size: int) -> tuple[int, ...]:
    # Pesos decrescentes que terminam em 2: _down_to_two(3) == (4, 3, 2).
    return tuple(range(size + 1, 1, -1))


def _zero_if_small(total: int) -> str:
    # Módulo 11 comum (quase todas as UFs): resto 0 ou 1 dá DV 0; senão, 11
    # menos o resto.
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


def _last_digit_mod11(digits: str) -> str:
    # SC, CE, ES, AM, PA, MA, MS, PB, PI, SE e base de GO: os 8 primeiros dígitos
    # pelos pesos 9 a 2, módulo 11 comum, DV no 9º dígito. No AM o roteiro diz
    # "soma menor que 11: DV = 11 - soma", que dá o mesmo, salvo a base toda
    # zero (DV 11, que não é dígito; aqui 0).
    return digits[:8] + _zero_if_small(_weighted(digits[:8], _down_to_two(8)))


def _fill_ba(digits: str) -> str:
    # Dois DVs no fim, mas o 2º é calculado antes, e o 1º usa o 2º. Com 8
    # dígitos o módulo depende do 1º dígito; com 9, do 2º: 0 a 5 e 8 usam
    # módulo 10, e 6, 7 e 9 usam módulo 11. DV = módulo menos o resto; resto 0
    # (e 1, no módulo 11) dá DV 0.
    base = digits[:-2]
    modulus = 11 if int(digits[len(digits) - 8]) in (6, 7, 9) else 10

    def check(total: int) -> str:
        rest = total % modulus
        small = rest == 0 or (modulus == 11 and rest == 1)
        return "0" if small else str(modulus - rest)

    second = check(_weighted(base, _down_to_two(len(base))))
    first = check(_weighted(base + second, _down_to_two(len(base) + 1)))
    return base + first + second


def _fill_go(digits: str) -> str:
    # Como SC, mas resto 1 dá DV 1 entre 10103105 e 10119997 (roteiro da
    # secretaria; o Sintegra não traz a exceção).
    base = digits[:8]
    if _weighted(base, _down_to_two(8)) % 11 == 1 and 10103105 <= int(base) <= 10119997:
        return base + "1"
    return _last_digit_mod11(digits)


def _fill_pe(digits: str) -> str:
    if len(digits) == 9:
        # e-Fisco: 7 dígitos e 2 DVs, pesos 8 a 2 e depois 9 a 2.
        first = _zero_if_small(_weighted(digits[:7], _down_to_two(7)))
        head = digits[:7] + first
        return head + _zero_if_small(_weighted(head, _down_to_two(8)))
    # CACEPE (antigo, 14 dígitos): 11 menos o resto; acima de 9, menos 10.
    dv = 11 - _weighted(digits[:13], _PE_OLD) % 11
    return digits[:13] + str(dv - 10 if dv > 9 else dv)


def _fill_mt(digits: str) -> str:
    # 10 dígitos pelos pesos 3 2 9 8 7 6 5 4 3 2, módulo 11 comum.
    return digits[:10] + _zero_if_small(_weighted(digits[:10], _MT))


def _fill_times_ten(digits: str) -> str:
    # AL e RN: a soma (pesos decrescentes até 2) vezes 10, módulo 11; o resto é
    # o DV, e resto 10 dá DV 0. No RN, 9 ou 10 dígitos.
    base = digits[:-1]
    rest = _weighted(base, _down_to_two(len(base))) * 10 % 11
    return base + str(rest % 10)


def _fill_df(digits: str) -> str:
    # DF (pesos e máscara do Buscador NCM; o roteiro do Sintegra é só imagem) e
    # AC (roteiro do Sintegra): 11 dígitos e 2 DVs, módulo 11 comum.
    first = _zero_if_small(_weighted(digits[:11], _DF_FIRST))
    head = digits[:11] + first
    return head + _zero_if_small(_weighted(head, _DF_SECOND))


def _fill_ro(digits: str) -> str:
    # DV = 11 - resto; se der 10 ou 11, menos 10. Formato novo (desde
    # 01/08/2000): os 13 primeiros dígitos. Antigo (9 dígitos): só os 5 da
    # empresa, sem os 3 do município, pelos pesos 6 a 2.
    if len(digits) == 14:
        head, total = digits[:13], _weighted(digits[:13], _RO_NEW)
    else:
        head, total = digits[:8], _weighted(digits[3:8], _down_to_two(5))
    dv = 11 - total % 11
    return head + str(dv - 10 if dv > 9 else dv)


def _fill_ap(digits: str) -> str:
    # Soma com uma parcela p que depende da faixa (os 8 primeiros dígitos):
    # até 03017000, p = 5 e d = 0; até 03019022, p = 9 e d = 1; depois, p = 0
    # e d = 0. DV = 11 - resto; 10 dá 0 e 11 dá d.
    base = digits[:8]
    if int(base) <= 3017000:
        extra, d = 5, "0"
    elif int(base) <= 3019022:
        extra, d = 9, "1"
    else:
        extra, d = 0, "0"
    dv = 11 - (extra + _weighted(base, _down_to_two(8))) % 11
    return base + {10: "0", 11: d}.get(dv, str(dv))


def _fill_rr(digits: str) -> str:
    # Pesos 1 a 8, módulo 9: o DV é o próprio resto.
    return digits[:8] + str(_weighted(digits[:8], tuple(range(1, 9))) % 9)


def _fill_to(digits: str) -> str:
    # Formato atual (desde junho de 2002), 9 dígitos: como SC. Antigo (11
    # dígitos): tira o 3º e o 4º (tipo de empresa) e faz a mesma conta.
    if len(digits) == 9:
        return _last_digit_mod11(digits)
    return digits[:4] + _last_digit_mod11(digits[:2] + digits[4:])[2:]


_FILL: dict[str, Callable[[str], str]] = {
    "AC": _fill_df,
    "AL": _fill_times_ten,
    "AM": _last_digit_mod11,
    "AP": _fill_ap,
    "BA": _fill_ba,
    "CE": _last_digit_mod11,
    "DF": _fill_df,
    "ES": _last_digit_mod11,
    "GO": _fill_go,
    "MA": _last_digit_mod11,
    "MG": _fill_mg,
    "MS": _last_digit_mod11,
    "MT": _fill_mt,
    "PA": _last_digit_mod11,
    "PB": _last_digit_mod11,
    "PE": _fill_pe,
    "PI": _last_digit_mod11,
    "PR": _fill_pr,
    "RJ": _fill_rj,
    "RN": _fill_times_ten,
    "RO": _fill_ro,
    "RR": _fill_rr,
    "RS": _fill_rs,
    "SC": _last_digit_mod11,
    "SE": _last_digit_mod11,
    "SP": _fill_sp,
    "TO": _fill_to,
}
# Inscrições que o roteiro aceita fora da regra: em GO, 11094402 vale com DV 0
# (o da regra) ou 1.
_ALSO_VALID: dict[str, tuple[str, ...]] = {"GO": ("110944021",)}
_NAME = "Inscrição estadual"


def _uf(uf: object) -> str:
    # A UF errada é erro de uso, não de valor (ADR 0014): lança até em is_valid.
    if not isinstance(uf, str):
        raise TypeError(f"uf deve ser informado como str, não {type(uf).__name__}")
    code = uf.strip().upper()
    if code not in _MASKS:
        raise ValueError(
            f"UF sem regra suportada; as UFs suportadas são {', '.join(SUPPORTED_UFS)}."
        )
    return code


def _digits(value: str, code: str) -> str:
    digits = only_digits(check_input(value, _NAME))
    if len(digits) not in _MASKS[code]:
        sizes = " ou ".join(str(size) for size in sorted(_MASKS[code]))
        # A mensagem não repete o valor recebido (LGPD, ADR 0006).
        raise InvalidLength(
            f"{_NAME} de {code} deve ter {sizes} dígitos, "
            f"mas a entrada tem {len(digits)}."
        )
    return digits


def _has_prefix(digits: str, code: str) -> bool:
    if code == "TO" and len(digits) == 11 and digits[2:4] not in _TO_TYPES:
        return False
    return digits.startswith(_PREFIXES.get(code, ("",)))


def _checks(digits: str, code: str) -> bool:
    return _FILL[code](digits) == digits or digits in _ALSO_VALID.get(code, ())


def _mask(digits: str, code: str) -> str:
    # Troca cada "0" da máscara pelo próximo dígito.
    position = iter(digits)
    return "".join(next(position) if c == "0" else c for c in _MASKS[code][len(digits)])


def validate(value: str, *, uf: str) -> str:
    """Confere a inscrição estadual e diz o motivo se for inválida.

    Faz as mesmas checagens de :func:`is_valid`, mas em vez de ``False``
    lança uma exceção que explica o problema. As mensagens nunca repetem o
    valor recebido.

    Args:
        value: Inscrição estadual, com ou sem pontuação.
        uf: Sigla da UF (uma de ``SUPPORTED_UFS``), em maiúsculas ou
            minúsculas.

    Returns:
        Os dígitos, sem pontuação.

    Raises:
        TypeError: Se ``value`` ou ``uf`` não for ``str``.
        ValueError: Se ``uf`` não estiver em ``SUPPORTED_UFS``.
        InvalidFormat: Se ``value`` tiver caracteres não permitidos, mais de
            64 caracteres ou um prefixo que a UF não usa (AC, AL, AP, GO,
            MA, MS, PA, RN, RR e o tipo de empresa do TO antigo).
        InvalidLength: Se não tiver o número de dígitos da UF.
        InvalidChecksum: Se os dígitos verificadores não conferirem.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso, pelo mesmo motivo de
        :func:`is_valid`: o tamanho é limitado a ``MAX_INPUT_LENGTH`` (64)
        antes de qualquer varredura e o cálculo percorre no máximo 14 dígitos.

    Examples:
        >>> validate("110.042.490.114", uf="SP")
        '110042490114'
        >>> validate("110.042.490.115", uf="SP")
        Traceback (most recent call last):
            ...
        pybrdocs.exceptions.InvalidChecksum: Inscrição estadual de SP com dígito verificador incorreto.
    """  # noqa: E501 - a saída do doctest precisa ficar numa linha.
    code = _uf(uf)
    digits = _digits(value, code)
    if not _has_prefix(digits, code):
        raise InvalidFormat(f"{_NAME} de {code} com prefixo que a UF não usa.")
    if not _checks(digits, code):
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
        uf: Sigla da UF (uma de ``SUPPORTED_UFS``), em maiúsculas ou
            minúsculas.

    Returns:
        ``True`` se o número tem um tamanho aceito na UF, o prefixo exigido
        (AC, AL, AP, GO, MA, MS, PA, RN e RR exigem) e os dígitos
        verificadores conferem.

    Raises:
        TypeError: Se ``uf`` não for ``str``.
        ValueError: Se ``uf`` não estiver em ``SUPPORTED_UFS``.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso. O tamanho da entrada
        é limitado a ``MAX_INPUT_LENGTH`` (64) antes de qualquer processamento,
        e o cálculo percorre no máximo 14 dígitos (quantidade fixa).

    Examples:
        >>> is_valid("110.042.490.114", uf="SP")
        True
        >>> is_valid("110.042.490.114", uf="RJ")
        False
        >>> is_valid(None, uf="SP")
        False
        >>> is_valid("1", uf="XX")
        Traceback (most recent call last):
            ...
        ValueError: UF sem regra suportada; as UFs suportadas são AC, AL, AM, AP, BA, CE, DF, ES, GO, MA, MG, MS, MT, PA, PB, PE, PI, PR, RJ, RN, RO, RR, RS, SC, SE, SP, TO.
    """  # noqa: E501 - a saída do doctest precisa ficar numa linha.
    code = _uf(uf)
    if not isinstance(value, str) or not is_well_formed(value):
        return False
    digits = only_digits(value)
    return (
        len(digits) in _MASKS[code]
        and _has_prefix(digits, code)
        and _checks(digits, code)
    )


def format(value: str, *, uf: str) -> str:  # noqa: A001 - nome escolhido para a API.
    """Formata a inscrição estadual com a máscara da UF.

    Máscaras: SP ``000.000.000.000``, MG ``000.000.000/0000``, RJ
    ``00.000.00-0``, PR ``000.00000-00``, RS ``000/0000000``, BA
    ``0000000-00`` (ou ``000000-00``, com 8 dígitos), SC ``000.000.000``, GO
    ``00.000.000-0``, PE ``0000000-00`` (ou ``00.0.000.0000000-0``, no formato
    antigo de 14 dígitos), CE, PA, ES e PB ``00000000-0``, AM e MS
    ``00.000.000-0``, MT ``0000000000-0``, DF ``00.000000.000-00``, RN
    ``00.0.000.000-0`` (ou ``00.000.000-0``, com 9 dígitos) e AL, MA e PI sem
    pontuação (``000000000``), AC ``00.000.000/000-00``, AP ``000000000``, RO
    ``0000000000000-0`` (ou ``000.00000-0``, no antigo de 9 dígitos), RR e SE
    ``00000000-0`` e TO ``00 000000 0`` (ou ``00 00 000000 0``, no antigo de
    11 dígitos). Só confere a quantidade de
    dígitos; não confere o prefixo nem os dígitos verificadores. Use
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
            (:class:`~pybrdocs.exceptions.InvalidLength` ou
            :class:`~pybrdocs.exceptions.InvalidFormat`).

    Note:
        Complexidade: tempo e espaço O(1) no pior caso. O tamanho da entrada
        é limitado a ``MAX_INPUT_LENGTH`` (64) antes de qualquer
        processamento.

    Examples:
        >>> format("110042490114", uf="SP")
        '110.042.490.114'
        >>> format("2243658792", uf="RS")
        '224/3658792'
        >>> format("12345663", uf="BA")
        '123456-63'
        >>> format("123", uf="SP")
        Traceback (most recent call last):
            ...
        pybrdocs.exceptions.InvalidLength: Inscrição estadual de SP deve ter 12 dígitos, mas a entrada tem 3.
    """  # noqa: E501 - a saída do doctest precisa ficar numa linha.
    code = _uf(uf)
    return _mask(_digits(value, code), code)


def generate(masked: bool = False, rng: random.Random | None = None, *, uf: str) -> str:
    """Gera uma inscrição estadual válida para testes, na UF informada.

    O número é matematicamente válido, mas é aleatório: pode, por acaso,
    coincidir com o de um contribuinte real. Use só em testes e dados fictícios.
    Na UF com mais de um tamanho, gera no formato atual: 9 dígitos na BA, o
    e-Fisco de 9 dígitos em PE, 10 dígitos no RN, 14 em RO e 9 no TO.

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
        Complexidade: tempo e espaço O(1), sem nova tentativa: um sorteio de
        prefixo (nas UFs que exigem), até 14 sorteios de dígito e o
        cálculo dos dígitos verificadores (quantidade fixa).

    Examples:
        >>> import random
        >>> generate(rng=random.Random(2026), uf="RS")
        '1588139988'
        >>> is_valid(generate(uf="SP"), uf="SP")
        True
    """
    code = _uf(uf)
    source = rng or random
    size = next(iter(_MASKS[code]))
    prefix = source.choice(_PREFIXES[code]) if code in _PREFIXES else ""
    # Os dígitos nas posições dos DVs são sobrescritos por _fill.
    raw = prefix + "".join(str(source.randint(0, 9)) for _ in range(size - len(prefix)))
    number = _FILL[code](raw)
    return _mask(number, code) if masked else number
