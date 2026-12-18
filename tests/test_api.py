"""Trava a API pública e o contrato dos documentos.

Se um destes testes falhar, você mudou a API pública. Isso exige entrada no
CHANGELOG e, se remover ou renomear algo, uma versão major precedida de
``DeprecationWarning`` (ver VERSIONAMENTO.md).
"""

import inspect
import random
import warnings

import pytest

import pybrdocs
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
from pybrdocs._deprecation import deprecated, renamed_parameter
from pybrdocs.types import Document, GeneratableDocument

DOCUMENTS = [
    cpf,
    cnpj,
    cep,
    pis,
    pix_aleatoria,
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
GENERATABLE = [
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

PUBLIC_API = {
    pybrdocs: [
        "__version__",
        "boleto",
        "boleto_arrecadacao",
        "cep",
        "certidao",
        "cnh",
        "cnpj",
        "cns",
        "cpf",
        "ddd",
        "ddi",
        "dias_uteis",
        "exceptions",
        "extrair",
        "feriados",
        "inscricao_estadual",
        "mascara",
        "meses",
        "nome",
        "pis",
        "pix_aleatoria",
        "pix_copia_e_cola",
        "placa",
        "renavam",
        "telefone",
        "titulo_eleitor",
        "types",
        "uf",
    ],
    cpf: ["format", "generate", "is_valid", "validate"],
    cnpj: ["format", "generate", "is_valid", "validate"],
    cep: ["format", "is_valid", "validate"],
    pybrdocs.exceptions: [
        "InvalidChecksum",
        "InvalidFormat",
        "InvalidLength",
        "ValidationError",
    ],
    pis: ["format", "generate", "is_valid", "validate"],
    placa: ["format", "generate", "is_valid", "to_mercosul", "to_old", "validate"],
    renavam: ["format", "generate", "is_valid", "validate"],
    cnh: ["format", "generate", "is_valid", "validate"],
    cns: ["format", "generate", "is_valid", "validate"],
    titulo_eleitor: ["format", "generate", "is_valid", "validate"],
    # Telefone aceita "(", ")" e "+" na entrada, só nele (ADR 0022).
    telefone: ["format", "generate", "is_valid", "to_e164", "validate"],
    certidao: ["format", "generate", "is_valid", "validate"],
    boleto: ["BoletoInfo", "format", "is_valid", "parse", "validate"],
    # Boleto de arrecadação (48 dígitos, começa com 8), ADR 0038.
    boleto_arrecadacao: ["ArrecadacaoInfo", "format", "is_valid", "parse", "validate"],
    pix_aleatoria: ["format", "generate", "is_valid", "validate"],
    # A UF é parâmetro obrigatório: não cumpre o protocolo Document (ADR 0014).
    inscricao_estadual: ["SUPPORTED_UFS", "format", "generate", "is_valid", "validate"],
    # Tabela de consulta, não documento: sem format nem protocolo (ADR 0017).
    ddi: ["countries", "is_valid", "validate"],
    ddd: ["is_valid", "ufs", "validate"],
    # Não é documento: dias úteis a partir dos feriados (ADR 0023).
    dias_uteis: [
        "add_business_days",
        "count_business_days",
        "is_business_day",
        "next_business_day",
    ],
    # Não é documento: acha CPF, CNPJ e CEP em texto livre (ADR 0034).
    extrair: ["MAX_TEXT_LENGTH", "Match", "find"],
    # Não é documento: confere o BR Code (formato e CRC16) do Pix (ADR 0037).
    pix_copia_e_cola: ["MAX_PAYLOAD_LENGTH", "is_valid", "validate"],
    # Não é documento: só esconde parte de CPF e CNPJ (ADR 0033).
    mascara: ["mask"],
    # Dado de referência, não documento: não cumpre Document (ADR 0017).
    meses: ["Language", "abbreviation", "is_valid", "name", "number"],
    # Nome não é documento: só gera, fora do protocolo Document (ADR 0018).
    nome: ["first_name", "full_name", "last_name"],
    # Não é documento: dados de referência calculados por regra (ADR 0020).
    feriados: [
        "FIRST_YEAR",
        "Holiday",
        "LAST_YEAR",
        "SUPPORTED_UFS",
        "easter",
        "holidays",
        "is_holiday",
    ],
    pybrdocs.types: ["Document", "GeneratableDocument"],
    # Dado de referência, não documento: fora do protocolo Document (ADR 0017).
    uf: ["ABBREVIATIONS", "UF", "get", "is_valid", "neighbors"],
}


@pytest.mark.parametrize("module", PUBLIC_API, ids=lambda m: m.__name__)
def test_public_api_is_frozen(module):
    assert sorted(module.__all__) == PUBLIC_API[module]


@pytest.mark.parametrize("module", PUBLIC_API, ids=lambda m: m.__name__)
def test_everything_in_all_exists(module):
    for name in module.__all__:
        assert hasattr(module, name)


@pytest.mark.parametrize("doc", DOCUMENTS, ids=lambda m: m.__name__)
def test_documents_follow_protocol(doc):
    assert isinstance(doc, Document)


@pytest.mark.parametrize("doc", GENERATABLE, ids=lambda m: m.__name__)
def test_generatable_documents_follow_protocol(doc):
    assert isinstance(doc, GeneratableDocument)


@pytest.mark.parametrize("doc", GENERATABLE, ids=lambda m: m.__name__)
def test_generate_accepts_masked_and_rng_by_name(doc):
    params = inspect.signature(doc.generate).parameters
    assert params["masked"].default is False
    assert params["rng"].default is None
    first = doc.generate(masked=True, rng=random.Random(0))
    again = doc.generate(masked=True, rng=random.Random(0))
    assert first == again
    assert doc.is_valid(first)


@pytest.mark.parametrize("doc", DOCUMENTS, ids=lambda m: m.__name__)
@pytest.mark.parametrize("value", [None, 0, 3.14, b"", [], {}, object()])
def test_contract_is_valid_never_raises(doc, value):
    assert doc.is_valid(value) is False


@pytest.mark.parametrize("doc", DOCUMENTS, ids=lambda m: m.__name__)
def test_contract_format_errors(doc):
    with pytest.raises(ValueError):
        doc.format("1")
    with pytest.raises(TypeError):
        doc.format(1)


@pytest.mark.parametrize("doc", DOCUMENTS, ids=lambda m: m.__name__)
def test_contract_validate(doc):
    # validate não está no protocolo Document (acrescentar um método quebraria
    # quem implementa o protocolo; ADR 0012), mas todo documento o tem.
    with pytest.raises(pybrdocs.exceptions.ValidationError):
        doc.validate("1")
    with pytest.raises(TypeError):
        doc.validate(1)


@pytest.mark.parametrize("doc", DOCUMENTS, ids=lambda m: m.__name__)
def test_every_public_function_has_docstring_with_example(doc):
    for name in doc.__all__:
        docstring = inspect.getdoc(getattr(doc, name)) or ""
        assert "Examples:" in docstring, f"{doc.__name__}.{name}"
        assert ">>>" in docstring, f"{doc.__name__}.{name}"


def test_deprecated_warns_and_still_works():
    @deprecated(since="0.3.0", removed_in="1.0.0", alternative="novo()")
    def antigo(x: int) -> int:
        """Função de exemplo."""
        return x * 2

    with pytest.warns(DeprecationWarning, match="removida na 1.0.0") as record:
        assert antigo(2) == 4
    assert record[0].filename == __file__  # aponta para quem chamou
    assert antigo.__name__ == "antigo"
    assert antigo.__doc__ == "Função de exemplo."


def test_library_emits_no_warnings_today():
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        cpf.is_valid(cpf.generate())
        cnpj.is_valid(cnpj.generate(alphanumeric=True))
        cep.format("01001000")


def test_renamed_parameter_accepts_old_name_with_warning():
    @renamed_parameter("masked", "with_mask", since="1.3.0", removed_in="2.0.0")
    def gerar(with_mask: bool = False) -> bool:
        """Função de exemplo."""
        return with_mask

    assert gerar(with_mask=True) is True
    assert gerar(True) is True
    with pytest.warns(DeprecationWarning, match="'masked' de gerar") as record:
        assert gerar(masked=True) is True
    assert record[0].filename == __file__
    with pytest.raises(TypeError, match="use só 'with_mask'"):
        gerar(masked=True, with_mask=False)
    assert gerar.__doc__ == "Função de exemplo."


def test_renamed_parameter_new_name_does_not_warn():
    @renamed_parameter("old", "new", since="1.0.0", removed_in="2.0.0")
    def f(new: int = 0) -> int:
        return new

    with warnings.catch_warnings():
        warnings.simplefilter("error")
        assert f(new=3) == 3
