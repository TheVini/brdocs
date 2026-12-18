"""Teste de tipos: não roda no pytest, é checado pelo mypy e pelo pyright.

Se uma mudança quebrar os tipos públicos (por exemplo, ``is_valid`` deixar de
retornar ``bool``), o CI falha aqui. As linhas com ``type: ignore`` e
``pyright: ignore`` provam que usos errados continuam sendo apontados: se o
erro sumir, o mypy acusa "unused type: ignore" (warn_unused_ignores).
"""

from __future__ import annotations

import random
from datetime import date
from decimal import Decimal

from pybrdocs import (
    boleto,
    boleto_arrecadacao,
    cep,
    certidao,
    cnh,
    cnpj,
    cns,
    cpf,
    ddd,
    ddi,
    dias_uteis,
    extrair,
    feriados,
    inscricao_estadual,
    mascara,
    meses,
    nome,
    pis,
    pix_aleatoria,
    pix_copia_e_cola,
    placa,
    renavam,
    telefone,
    titulo_eleitor,
    uf,
)
from pybrdocs.exceptions import InvalidChecksum, ValidationError
from pybrdocs.types import Document, GeneratableDocument

# Os módulos cumprem os protocolos estaticamente.
documents: list[Document] = [
    cpf,
    cnpj,
    cep,
    pis,
    placa,
    renavam,
    cnh,
    cns,
    titulo_eleitor,
    certidao,
    boleto,
    boleto_arrecadacao,
    telefone,
    pix_aleatoria,
]
generators: list[GeneratableDocument] = [
    cpf,
    cnpj,
    pis,
    placa,
    renavam,
    cnh,
    cns,
    titulo_eleitor,
    certidao,
    telefone,
    pix_aleatoria,
]

ok: bool = cpf.is_valid("158.813.998-03")
masked: str = cnpj.format("12abc34501de35")
compact: str = cpf.validate("158.813.998-03")
error_type: type[ValueError] = ValidationError
checksum_type: type[ValidationError] = InvalidChecksum
only_numeric: bool = cnpj.is_valid("88.447.294/0557-13", alphanumeric=False)
generated: str = cnpj.generate(alphanumeric=True, masked=True, rng=random.Random(1))
mercosul: str = placa.to_mercosul("ABC-1234")
old_plate: str = placa.generate(mercosul=False)
ie_ok: bool = inscricao_estadual.is_valid("110.042.490.114", uf="SP")
ie_masked: str = inscricao_estadual.format("110042490114", uf="SP")
ie_ufs: tuple[str, ...] = inscricao_estadual.SUPPORTED_UFS
ddi_ok: bool = ddi.is_valid("55")
ddi_countries: tuple[str, ...] = ddi.countries("1")
ddd_ok: bool = ddd.is_valid("11")
ddd_ufs: tuple[str, ...] = ddd.ufs("61")
hidden: str = mascara.mask("158.813.998-03")
pix_ok: bool = pix_copia_e_cola.is_valid("00020126")
pix_code: str = pix_copia_e_cola.validate(
    "00020126580014br.gov.bcb.pix0136123e4567-e12b-12d1-a456-426655440000"
    "5204000053039865802BR5913Fulano de Tal6008BRASILIA62070503***63041D3D"
)
pix_limit: int = pix_copia_e_cola.MAX_PAYLOAD_LENGTH
found: tuple[extrair.Match, ...] = extrair.find("CPF 158.813.998-03")
found_kind: str = found[0].kind if found else ""
month_pt: str = meses.name("March")
month_en: str = meses.name(3, lang="en")
month_abbr: str = meses.abbreviation("set", lang="en", abnt=True)
month_number: int = meses.number("dez.")
month_ok: bool = meses.is_valid("fev")
month_lang: meses.Language = "pt"
person: str = nome.full_name(first_names=2, surnames=3, sex="F", rng=random.Random(1))
given: str = nome.first_name(sex="M")
family: str = nome.last_name(particles=False)
state: uf.UF = uf.get("SP")
state_code: int = uf.get(35).ibge_code
state_name: str = state.name
borders: tuple[str, ...] = uf.neighbors("DF")
abbreviations: tuple[str, ...] = uf.ABBREVIATIONS
is_abbreviation: bool = uf.is_valid("SP")
national: list[feriados.Holiday] = feriados.holidays(2026)
first_day: date = national[0].date
is_day_off: bool = feriados.is_holiday(date(2026, 12, 25))
easter_sunday: date = feriados.easter(2026)
is_working_day: bool = dias_uteis.is_business_day(date(2026, 4, 3), uf="SP")
next_working_day: date = dias_uteis.next_business_day(date(2026, 4, 2))
moved_day: date = dias_uteis.add_business_days(date(2026, 4, 2), -3)
working_days: int = dias_uteis.count_business_days(date(2026, 4, 1), date(2026, 5, 1))
bank_day: bool = dias_uteis.is_business_day(date(2026, 6, 4), optional_days=True)
state_day_off: bool = feriados.is_holiday(date(2026, 7, 9), uf="SP")
holiday_ufs: tuple[str, ...] = feriados.SUPPORTED_UFS

# Usos errados que o type checker precisa rejeitar.
not_a_str: int = cpf.format("15881399803")  # type: ignore[assignment]  # pyright: ignore[reportAssignmentType]


def ie_needs_a_uf() -> bool:
    # Nunca chamada: só o type checker olha. A UF é obrigatória.
    return inscricao_estadual.is_valid("110.042.490.114")  # type: ignore[call-arg]  # pyright: ignore[reportCallIssue, reportUnknownVariableType]


uf_not_a_document: Document = uf  # type: ignore[assignment]  # pyright: ignore[reportAssignmentType]


def year_must_be_int() -> list[feriados.Holiday]:
    # Nunca chamada: só o type checker olha. O ano é int, não str.
    return feriados.holidays("2026")  # type: ignore[arg-type]  # pyright: ignore[reportArgumentType]


cep_cannot_generate: GeneratableDocument = cep  # type: ignore[assignment]  # pyright: ignore[reportAssignmentType]


def month_language_is_checked() -> str:
    # Nunca chamada: só o type checker olha. Só "pt" e "en" valem.
    return meses.name(1, lang="es")  # type: ignore[arg-type]  # pyright: ignore[reportArgumentType]


def name_sex_is_checked() -> str:
    # Nunca chamada: o sexo só aceita "F", "M" ou None.
    return nome.first_name(sex="X")  # type: ignore[arg-type]  # pyright: ignore[reportArgumentType]


def name_params_are_keyword_only() -> str:
    # Nunca chamada: os parâmetros de nome são só por nome (ADR 0018).
    return nome.full_name(2)  # type: ignore[call-arg]  # pyright: ignore[reportCallIssue, reportUnknownVariableType]


name_is_not_a_document: Document = nome  # type: ignore[assignment]  # pyright: ignore[reportAssignmentType]


# Boleto: ``parse`` pede a data de referência só por nome e devolve BoletoInfo.
info: boleto.BoletoInfo = boleto.parse(
    "10499001270020000128770000000128110990000016000", reference=date(2026, 12, 18)
)
info_due: date | None = info.due_date
info_bank: str = info.bank


def boleto_reference_by_name() -> boleto.BoletoInfo:
    # Nunca chamada: só o type checker olha. A referência é só por nome.
    return boleto.parse("1", date(2026, 12, 18))  # type: ignore[call-arg]  # pyright: ignore[reportCallIssue, reportUnknownVariableType]


# Boleto de arrecadação: ``parse`` devolve ArrecadacaoInfo (ADR 0039).
collection: boleto_arrecadacao.ArrecadacaoInfo = boleto_arrecadacao.parse(
    "84670000000109910422023123100000000000054321"
)
collection_segment: str = collection.segment
collection_amount: Decimal | None = collection.amount
