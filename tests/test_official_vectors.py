"""Vetores de teste tirados das fontes oficiais.

Cada caso cita a fonte. Se a Receita ou o Serpro publicarem novos exemplos,
acrescente aqui com o link.

- RFB: https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/perguntas-e-respostas/cnpj/cnpj-alfanumerico.pdf
- Serpro: https://serpro.gov.br/menu/noticias/videos/calculodvcnpjalfanaumerico.pdf
- Caixa, especificação do código de barras de cobrança (padrão Febraban):
  https://tdn.totvs.com.br/download/attachments/271849056/EspecificacaoCodBarrasCobranca_11posicoes_NN.pdf
- Febraban, layout de arrecadação com código de barras, versão 8 (seções 04, 07
  e 09): https://cmsarquivos.febraban.org.br/Arquivos/documentos/PDF/Layout%20-%20C%C3%B3digo%20de%20Barras%20-%20Vers%C3%A3o%208%20-%2011_05_2026.pdf
- BCB, Manual Operacional do DICT 8.5 (formato 8-4-4-4-12, RFC 4122) e Manual
  de Padrões para Iniciação do Pix 2.10.0, seção 2.5.1 (exemplo):
  https://www.bcb.gov.br/content/estabilidadefinanceira/pix/Regulamento_Pix/II_ManualdePadroesparaIniciacaodoPix.pdf
- Contran, Resolução 886/2021 (CNH), Art. 4º:
  https://www.gov.br/transportes/pt-br/assuntos/transito/conteudo-contran/resolucoes/Resolucao8862021F.pdf/@@display-file/file
- Contran, Resolução 969/2022 (placas), anexos:
  https://www.gov.br/transportes/pt-br/assuntos/transito/conteudo-contran/resolucoes/resolucao9692022anexos.pdf/@@display-file/file
"""

import pytest

from pybrdocs import (
    boleto,
    boleto_arrecadacao,
    cnh,
    cnpj,
    pix_aleatoria,
    pix_copia_e_cola,
    placa,
    titulo_eleitor,
)
from pybrdocs.cnpj import _FIRST_WEIGHTS, _SECOND_WEIGHTS, _check_digit, _value

# Serpro, tabela de conversão do exemplo: valor = ASCII - 48.
SERPRO_CHAR_VALUES = {
    "0": 0, "1": 1, "2": 2, "3": 3, "4": 4, "5": 5,
    "A": 17, "B": 18, "C": 19, "D": 20, "E": 21, "Z": 42,
}  # fmt: skip


@pytest.mark.parametrize(("char", "expected"), SERPRO_CHAR_VALUES.items())
def test_character_values(char, expected):
    assert _value(char) == expected


def test_weights_match_serpro():
    assert _FIRST_WEIGHTS == (5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2)
    assert _SECOND_WEIGHTS == (6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2)


def test_rfb_worked_example_step_by_step():
    # RFB, pergunta 14: base 12ABC34501DE.
    base = "12ABC34501DE"
    first_sum = sum(_value(c) * w for c, w in zip(base, _FIRST_WEIGHTS, strict=True))
    assert first_sum == 459
    assert first_sum % 11 == 8
    assert _check_digit(base, _FIRST_WEIGHTS) == "3"  # 11 - 8

    second_sum = sum(
        _value(c) * w for c, w in zip(base + "3", _SECOND_WEIGHTS, strict=True)
    )
    assert second_sum == 424
    assert second_sum % 11 == 6
    assert _check_digit(base + "3", _SECOND_WEIGHTS) == "5"  # 11 - 6


def test_rfb_example_is_valid():
    assert cnpj.is_valid("12.ABC.345/01DE-35")


@pytest.mark.parametrize("rest", [0, 1])
def test_serpro_rest_zero_or_one_gives_zero(rest):
    # Serpro: "Se o resto da divisão for igual a 1 ou 0, o dígito será 0".
    # Procura bases cuja soma ponderada deixa esse resto e confere o DV.
    bases = [f"{n:012d}" for n in range(1, 200)]
    matching = [
        b
        for b in bases
        if sum(_value(c) * w for c, w in zip(b, _FIRST_WEIGHTS, strict=True)) % 11
        == rest
    ]
    assert matching
    for base in matching:
        assert _check_digit(base, _FIRST_WEIGHTS) == "0"


def test_contran_plate_conversion_example():
    # Anexo II, item 1: "A placa anterior ABC1234 será substituída pela nova
    # placa com o padrão alfanumérico ABC1C34."
    assert placa.to_mercosul("ABC1234") == "ABC1C34"
    assert placa.to_old("ABC1C34") == "ABC1234"
    assert placa.format("ABC1234") == "ABC-1234"  # Art. 2º, § 3º: "AAA-1111"
    assert placa.format("ABC1C34") == "ABC1C34"  # Anexo I, 1.2: sem separador


CONTRAN_CONVERSION = list(zip("0123456789", "ABCDEFGHIJ", strict=True))


@pytest.mark.parametrize(("digit", "letter"), CONTRAN_CONVERSION)
def test_contran_plate_conversion_table(digit, letter):
    # Anexo II, tabela de conversão do antepenúltimo caractere: 0 -> A ... 9 -> J.
    assert placa.to_mercosul(f"ABC1{digit}34") == f"ABC1{letter}34"
    assert placa.to_old(f"ABC1{letter}34") == f"ABC1{digit}34"


@pytest.mark.parametrize("rest", [0, 1])
def test_contran_cnh_rest_zero_or_one_gives_zero(rest):
    # Resolução Contran 886/2021, Art. 4º, § 1º: "sempre que o resto da divisão
    # for 0 (zero) ou 1 (um), o dígito verificador será 0 (zero)". Vale para o
    # 1º DV, calculado com os pesos 2 a 10 (complementares aos 9 a 1).
    bases = [f"{n:09d}" for n in range(1, 400)]
    matching = [
        b
        for b in bases
        if sum(int(d) * w for d, w in zip(b, range(2, 11), strict=True)) % 11 == rest
    ]
    assert matching
    for base in matching:
        assert cnh._first_check_digit(base) == "0"


def test_contran_cnh_length():
    # Art. 4º, I: "9 (nove) caracteres mais 2 (dois) dígitos verificadores".
    assert cnh._BASE_LENGTH == 9
    assert cnh._LENGTH == 11


def test_tse_titulo_eleitor_structure():
    # Resolução TSE 23.659/2021, Art. 36, parágrafo único: até 12 algarismos;
    # 8 sequenciais, 2 da UF (01 a 27 e 28 para o exterior) e 2 verificadores.
    # https://www.tse.jus.br/legislacao/compilada/res/2021/resolucao-no-23-659-de-26-de-outubro-de-2021
    assert titulo_eleitor._LENGTH == 12
    assert titulo_eleitor._SEQUENCE_LENGTH == 8
    assert titulo_eleitor._UF_END - titulo_eleitor._SEQUENCE_LENGTH == 2
    assert (titulo_eleitor._MIN_UF, titulo_eleitor._MAX_UF) == (1, 28)


def test_caixa_boleto_example():
    # Exemplo da especificação da Caixa (padrão Febraban): linha digitável com
    # os DVs 7, 7 e 8 nos campos 1 a 3 (módulo 10), DV geral 1 (módulo 11,
    # soma 362, resto 10) e o campo 3 de outro exemplo, "3200000010", com DV 2.
    linha = "10499.00127 00200.001287 70000.000128 1 10990000016000"
    assert boleto.is_valid(linha)
    assert [boleto._mod10(f) for f in ("104990012", "0020000128", "7000000012")] == [
        7,
        7,
        8,
    ]
    assert boleto._mod10("3200000010") == 2
    # Os quatro primeiros e os 39 últimos dígitos do código de barras.
    barcode = "10491109900000160009001200200001287000000012"
    assert boleto._mod11(barcode[:4] + barcode[5:]) == 1


def test_bcb_pix_random_key_example():
    # Manual de Padrões para Iniciação do Pix, seção 2.5.1: a chave aleatória
    # é codificada com pontuação, "123e4567-e12b-12d1-a456-426655440000".
    example = "123e4567-e12b-12d1-a456-426655440000"
    assert pix_aleatoria.is_valid(example)
    assert pix_aleatoria.format(example) == example
    assert len(example) == 36


def test_bcb_pix_copia_e_cola_examples():
    # BCB, Manual de Padrões para Iniciação do Pix 2.10.0 (link no topo): o QR
    # Code estático da seção 2.6.3 (CRC 1D3D) e o dinâmico da seção 2.7 (CRC
    # 64E4). A URL do segundo vem partida em duas linhas no PDF.
    static = (
        "00020126580014br.gov.bcb.pix0136123e4567-e12b-12d1-a456-426655440000"
        "5204000053039865802BR5913Fulano de Tal6008BRASILIA62070503***63041D3D"
    )
    dynamic = (
        "00020101021226700014br.gov.bcb.pix2548pix.example.com/"
        "8b3da2f39a4140d1a91abd93113bd4415204000053039865802BR5913Fulano de Tal"
        "6008BRASILIA62070503***630464E4"
    )
    assert pix_copia_e_cola.is_valid(static)
    assert pix_copia_e_cola.is_valid(dynamic)
    # A chave do exemplo estático também é uma chave Pix aleatória válida.
    assert pix_aleatoria.is_valid("123e4567-e12b-12d1-a456-426655440000")


def test_febraban_collection_dv_examples():
    # Layout de arrecadação da Febraban, versão 8: o número "01230067896" tem DV
    # 3 pelo módulo 10 (seção 07: soma 37, resto 7) e DV 0 pelo módulo 11 (seção
    # 09: soma 176, resto 0).
    assert boleto_arrecadacao._mod10("01230067896") == 3
    assert boleto_arrecadacao._mod11("01230067896") == 0


def test_collection_slip_example_of_another_implementation():
    # Exemplo do README do pacote ``febraban-barcode`` (PyPI): a Febraban não
    # publica um exemplo completo confiável, então é a conferência com outra
    # implementação. DVs dos blocos 9, 0, 4 e 5 (módulo 10) e DV geral 7.
    # https://pypi.org/project/febraban-barcode/0.3.5/
    barcode = "84670000000109910422023123100000000000054321"
    linha = "84670000000 9 10991042202 0 31231000000 4 00000054321 5"
    assert boleto_arrecadacao.is_valid(barcode)
    assert boleto_arrecadacao.is_valid(linha)
    assert [
        boleto_arrecadacao._mod10(barcode[i : i + 11]) for i in range(0, 44, 11)
    ] == [
        9,
        0,
        4,
        5,
    ]
    assert boleto_arrecadacao._mod10(barcode[:3] + barcode[4:]) == 7
