"""Testes de exemplo (casos fixos) para CPF, CNPJ, CEP, PIS, placa, RENAVAM e CNH.

Todos os números usados aqui foram gerados pela própria biblioteca com
semente fixa (ou são o exemplo oficial da Receita). Nenhum é de pessoa
ou empresa real conhecida (LGPD).
"""

import random
from datetime import date, timedelta
from decimal import Decimal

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
    pis,
    pix_aleatoria,
    placa,
    renavam,
    titulo_eleitor,
)
from pybrdocs.exceptions import InvalidFormat

NOT_STRINGS = [None, 15881399803, 1.5, b"15881399803", ["158.813.998-03"]]


class TestCPF:
    @pytest.mark.parametrize(
        "value",
        [
            "158.813.998-03",
            "15881399803",
            " 158 813 998 03 ",
            "158.813.998/03",
            "\t158.813.998-03\t",
            "698.797.309-17",
            "114.170.753-50",
        ],
    )
    def test_valid(self, value):
        assert cpf.is_valid(value)

    @pytest.mark.parametrize(
        "value",
        [
            "158.813.998-04",  # 2º DV errado
            "158.813.998-13",  # 1º DV errado
            "111.111.111-11",  # todos iguais: passa no cálculo, mas é inválido
            "000.000.000-00",
            "1588139980",  # 10 dígitos
            "158813998033",  # 12 dígitos
            "",
            "abc",
            "١٥٨٨١٣٩٩٨٠٣",  # dígitos arábicos não são aceitos
        ],
    )
    def test_invalid(self, value):
        assert not cpf.is_valid(value)

    @pytest.mark.parametrize("value", NOT_STRINGS)
    def test_is_valid_never_raises(self, value):
        assert cpf.is_valid(value) is False

    def test_format(self):
        assert cpf.format("15881399803") == "158.813.998-03"
        assert cpf.format("158.813.998-03") == "158.813.998-03"

    def test_format_does_not_check_digits(self):
        # Documentado: format só confere o tamanho.
        assert cpf.format("15881399804") == "158.813.998-04"

    @pytest.mark.parametrize("value", ["123", "", "158813998033"])
    def test_format_wrong_length(self, value):
        with pytest.raises(ValueError, match="CPF deve ter 11 dígitos"):
            cpf.format(value)

    def test_format_error_does_not_leak_value(self):
        with pytest.raises(ValueError) as exc:
            cpf.format("1588139980")
        assert "1588139980" not in str(exc.value)

    def test_format_type_error(self):
        with pytest.raises(
            TypeError, match=r"^CPF deve ser informado como str, não int$"
        ):
            cpf.format(15881399803)  # type: ignore[arg-type]

    def test_generate_is_reproducible(self):
        assert cpf.generate(rng=random.Random(2026)) == "15881399803"

    def test_generate_masked(self):
        value = cpf.generate(masked=True, rng=random.Random(2026))
        assert value == "158.813.998-03"

    def test_generate_skips_repeated_base(self):
        class FakeRandom(random.Random):
            """Devolve 9 zeros (base repetida) e depois a base de 2026."""

            def __init__(self):
                super().__init__()
                self.values = iter([0] * 9 + [int(c) for c in "158813998"])

            def randint(self, a, b):
                return next(self.values)

        assert cpf.generate(rng=FakeRandom()) == "15881399803"

    def test_generate_without_rng(self):
        assert cpf.is_valid(cpf.generate())


class TestCNPJ:
    @pytest.mark.parametrize(
        "value",
        [
            "12.ABC.345/01DE-35",  # exemplo oficial da Receita Federal
            "12ABC34501DE35",
            "12.abc.345/01de-35",  # minúsculas são aceitas
            "88.447.294/0557-13",
            "88447294055713",
            "X6.RU9.UE7/TUYG-08",
            "ZP.JZW.UPR/CIH0-69",
        ],
    )
    def test_valid(self, value):
        assert cnpj.is_valid(value)

    @pytest.mark.parametrize(
        "value",
        [
            "12.ABC.345/01DE-36",  # 2º DV errado
            "12.ABC.345/01DE-3A",  # DV com letra
            "12.ABC.345/01DE-A5",
            "88.447.294/0557-12",
            "00.000.000/0000-00",
            "AA.AAA.AAA/AAAA-AA",
            "1234567800019",  # 13 caracteres
            "",
            "12.ÁBC.345/01DE-35",  # letra acentuada não é aceita
        ],
    )
    def test_invalid(self, value):
        assert not cnpj.is_valid(value)

    @pytest.mark.parametrize("value", NOT_STRINGS)
    def test_is_valid_never_raises(self, value):
        assert cnpj.is_valid(value) is False

    def test_alphanumeric_default_accepts_both_formats(self):
        assert cnpj.is_valid("12.ABC.345/01DE-35")
        assert cnpj.is_valid("12.ABC.345/01DE-35", alphanumeric=True)
        assert cnpj.is_valid("88.447.294/0557-13")

    @pytest.mark.parametrize(
        "value", ["12.ABC.345/01DE-35", "12abc34501de35", " 12ABC34501DE35 "]
    )
    def test_alphanumeric_false_rejects_letters(self, value):
        assert cnpj.is_valid(value)
        assert not cnpj.is_valid(value, alphanumeric=False)

    @pytest.mark.parametrize("value", ["88.447.294/0557-13", "88447294055713"])
    def test_alphanumeric_false_accepts_numeric(self, value):
        assert cnpj.is_valid(value, alphanumeric=False)

    @pytest.mark.parametrize(
        "value", ["88.447.294/0557-14", "00000000000000", "", "<b>88447294055713</b>"]
    )
    def test_alphanumeric_false_still_rejects_invalid(self, value):
        assert not cnpj.is_valid(value, alphanumeric=False)

    @pytest.mark.parametrize("value", NOT_STRINGS)
    def test_alphanumeric_false_never_raises(self, value):
        assert cnpj.is_valid(value, alphanumeric=False) is False

    def test_alphanumeric_is_keyword_only(self):
        with pytest.raises(TypeError):
            cnpj.is_valid("88447294055713", False)  # type: ignore[misc]

    def test_format(self):
        assert cnpj.format("88447294055713") == "88.447.294/0557-13"
        assert cnpj.format("12abc34501de35") == "12.ABC.345/01DE-35"

    @pytest.mark.parametrize("value", ["123", "", "884472940557133"])
    def test_format_wrong_length(self, value):
        with pytest.raises(ValueError, match="CNPJ deve ter 14 caracteres"):
            cnpj.format(value)

    def test_format_type_error(self):
        with pytest.raises(TypeError, match=r"^CNPJ deve ser .* str, não NoneType$"):
            cnpj.format(None)  # type: ignore[arg-type]

    @pytest.mark.parametrize(
        "value", ["GMX1TF3A7NUFA1", "gmx1tf3a7nuf1a", "12ABC34501DEAB"]
    )
    def test_format_letters_in_check_digits_raises(self, value):
        # Valor sem sentido, só para o formato; os DV não podem ter letra.
        with pytest.raises(InvalidFormat, match="dígitos verificadores") as exc:
            cnpj.format(value)
        # A mensagem não repete o valor recebido (LGPD, ADR 0006).
        assert value not in str(exc.value)

    def test_format_numeric_check_digits_is_accepted(self):
        assert cnpj.format("GMX1TF3A7NUF19") == "GM.X1T.F3A/7NUF-19"

    def test_generate_is_reproducible(self):
        value = cnpj.generate(masked=True, rng=random.Random(7))
        assert value == "52.601.815/9083-69"

    def test_generate_numeric_has_only_digits(self):
        rng = random.Random(1)
        for _ in range(50):
            assert cnpj.generate(rng=rng).isdigit()

    def test_generate_alphanumeric_has_letters(self):
        rng = random.Random(1)
        values = [cnpj.generate(alphanumeric=True, rng=rng) for _ in range(50)]
        assert any(not v[:12].isdigit() for v in values)
        assert all(v[12:].isdigit() for v in values)

    def test_generate_skips_repeated_base(self):
        class FakeRandom(random.Random):
            """Devolve uma base repetida e depois uma base qualquer."""

            def __init__(self):
                super().__init__()
                self.values = iter("0" * 12 + "526018159083")

            def choice(self, seq):
                return next(self.values)

        assert cnpj.generate(rng=FakeRandom()) == "52601815908369"

    def test_generate_without_rng(self):
        assert cnpj.is_valid(cnpj.generate(alphanumeric=True))


class TestCEP:
    @pytest.mark.parametrize("value", ["01001-000", "01001000", " 01001 000 "])
    def test_valid(self, value):
        assert cep.is_valid(value)

    @pytest.mark.parametrize("value", ["0100", "010010000", "00000-000", "", "abc"])
    def test_invalid(self, value):
        assert not cep.is_valid(value)

    @pytest.mark.parametrize("value", NOT_STRINGS)
    def test_is_valid_never_raises(self, value):
        assert cep.is_valid(value) is False

    def test_format(self):
        assert cep.format("01001000") == "01001-000"

    def test_format_wrong_length(self):
        with pytest.raises(ValueError, match="CEP deve ter 8 dígitos"):
            cep.format("0100")

    def test_format_type_error(self):
        with pytest.raises(
            TypeError, match=r"^CEP deve ser informado como str, não int$"
        ):
            cep.format(1001000)  # type: ignore[arg-type]


# Números gerados pela biblioteca (random.Random(2026) e Random(1)).
PIS_VALID = ["158.81399.86-6", "15881399866", "291.41777.63-8", " 158 81399 86 6 "]


class TestPIS:
    @pytest.mark.parametrize("value", PIS_VALID)
    def test_valid(self, value):
        assert pis.is_valid(value)

    @pytest.mark.parametrize(
        "value",
        [
            "158.81399.86-7",  # DV errado
            "158.81399.87-6",  # dígito da base errado
            "111.11111.11-1",  # todos iguais
            "000.00000.00-0",  # passa no cálculo (DV 0), mas é recusado
            "1588139986",  # 10 dígitos
            "158813998666",  # 12 dígitos
            "",
            "abc",
            "١٥٨٨١٣٩٩٨٦٦",  # dígitos arábicos não são aceitos
            "<b>158.81399.86-6</b>",
        ],
    )
    def test_invalid(self, value):
        assert not pis.is_valid(value)

    @pytest.mark.parametrize("value", NOT_STRINGS)
    def test_is_valid_never_raises(self, value):
        assert pis.is_valid(value) is False

    def test_worked_example(self):
        # Soma ponderada de 1588139986 com os pesos 3 2 9 8 7 6 5 4 3 2:
        # 3 + 10 + 72 + 64 + 7 + 18 + 45 + 36 + 24 + 12 = 291; 291 % 11 = 5 e
        # 11 - 5 = 6, que é o DV. Conferido contra validate-docbr e brutils.
        digits = [1, 5, 8, 8, 1, 3, 9, 9, 8, 6]
        weights = [3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
        total = sum(d * w for d, w in zip(digits, weights, strict=True))
        assert total == 291
        assert 11 - total % 11 == 6
        assert pis._check_digit("1588139986") == "6"

    @pytest.mark.parametrize("rest", [0, 1])
    def test_rest_zero_or_one_gives_digit_zero(self, rest):
        bases = [f"{n:010d}" for n in range(1, 500)]
        matching = [
            b
            for b in bases
            if sum(int(d) * w for d, w in zip(b, pis._WEIGHTS, strict=True)) % 11
            == rest
        ]
        assert matching
        for base in matching[:5]:
            assert pis._check_digit(base) == "0"
            assert pis.is_valid(base + "0") or len(set(base)) == 1

    def test_format(self):
        assert pis.format("15881399866") == "158.81399.86-6"
        assert pis.format("158.81399.86-6") == "158.81399.86-6"
        assert pis.format("158 81399 86 6") == "158.81399.86-6"

    def test_format_does_not_check_digits(self):
        assert pis.format("15881399867") == "158.81399.86-7"

    @pytest.mark.parametrize("value", ["123", "", "158813998666"])
    def test_format_wrong_length(self, value):
        with pytest.raises(ValueError, match="PIS deve ter 11 dígitos"):
            pis.format(value)

    def test_format_error_does_not_leak_value(self):
        with pytest.raises(ValueError) as exc:
            pis.format("1588139986")
        assert "1588139986" not in str(exc.value)

    def test_format_type_error(self):
        with pytest.raises(
            TypeError, match=r"^PIS deve ser informado como str, não int$"
        ):
            pis.format(15881399866)  # type: ignore[arg-type]

    def test_generate_is_reproducible(self):
        assert pis.generate(rng=random.Random(2026)) == "15881399866"
        assert pis.generate(masked=True, rng=random.Random(1)) == "291.41777.63-8"

    def test_generate_never_returns_repeated_digits(self):
        rng = random.Random(0)
        for _ in range(200):
            number = pis.generate(rng=rng)
            assert len(set(number)) > 1


# Placas geradas pela biblioteca (random.Random(2026) e Random(7)) e o exemplo
# do Anexo II da Resolução Contran 969/2022 (ABC1234 -> ABC1C34).
PLACA_OLD = ["DKQ-8139", "dkq8139", "KEM 0181", "ABC-1234"]
PLACA_MERCOSUL = ["DKQ8U13", "dkq8u13", "KEM0C81", "ABC1C34", " ABC 1C34 "]


class TestPlaca:
    @pytest.mark.parametrize("value", PLACA_OLD + PLACA_MERCOSUL)
    def test_valid(self, value):
        assert placa.is_valid(value)

    @pytest.mark.parametrize(
        "value",
        [
            "DKQ-813",  # 6 caracteres
            "DKQ-81399",  # 8 caracteres
            "1KQ-8139",  # número onde vai letra
            "DK1-8139",
            "DKQA139",  # letra no 4º caractere
            "DKQ8U1A",  # letra no fim
            "DKQ81U3",  # letra no 6º caractere
            "DKQ8UU3",
            "1234567",
            "ABCDEFG",
            "",
            "ÁBC1234",  # letra acentuada não é ASCII
            "DKQ-8139\n",
            "<b>DKQ8U13</b>",
        ],
    )
    def test_invalid(self, value):
        assert not placa.is_valid(value)

    @pytest.mark.parametrize("value", NOT_STRINGS)
    def test_is_valid_never_raises(self, value):
        assert placa.is_valid(value) is False

    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            ("dkq8139", "DKQ-8139"),
            ("DKQ-8139", "DKQ-8139"),
            ("DKQ 8139", "DKQ-8139"),
            ("dkq8u13", "DKQ8U13"),
            ("DKQ-8U13", "DKQ8U13"),  # Mercosul não tem separador
        ],
    )
    def test_format(self, value, expected):
        assert placa.format(value) == expected

    @pytest.mark.parametrize("value", ["123", "", "DKQ81390"])
    def test_format_wrong_length(self, value):
        with pytest.raises(ValueError, match="Placa deve ter 7 caracteres"):
            placa.format(value)

    def test_format_wrong_pattern(self):
        with pytest.raises(ValueError, match="Placa fora do padrão"):
            placa.format("DKQA139")

    def test_format_error_does_not_leak_value(self):
        for value in ("DKQA139", "DKQ81390"):
            with pytest.raises(ValueError) as exc:
                placa.format(value)
            assert value not in str(exc.value)

    def test_format_type_error(self):
        with pytest.raises(
            TypeError, match=r"^Placa deve ser informado como str, não int$"
        ):
            placa.format(1234567)  # type: ignore[arg-type]

    def test_validate_returns_compact_uppercase(self):
        assert placa.validate("dkq-8139") == "DKQ8139"
        assert placa.validate("dkq8u13") == "DKQ8U13"

    def test_to_mercosul(self):
        assert placa.to_mercosul("DKQ-8139") == "DKQ8B39"
        assert placa.to_mercosul("dkq-8039") == "DKQ8A39"
        assert placa.to_mercosul("DKQ8U13") == "DKQ8U13"

    def test_to_old(self):
        assert placa.to_old("DKQ8B39") == "DKQ8139"
        assert placa.to_old("dkq8j39") == "DKQ8939"
        assert placa.to_old("DKQ-8139") == "DKQ8139"

    @pytest.mark.parametrize("letter", "KLMNOPQRSTUVWXYZ")
    def test_to_old_without_equivalent(self, letter):
        with pytest.raises(ValueError) as exc:
            placa.to_old(f"DKQ8{letter}13")
        assert str(exc.value) == (
            "Placa Mercosul sem equivalente no padrão antigo: o 5º caractere "
            "precisa estar entre A e J."
        )

    @pytest.mark.parametrize("func", [placa.to_mercosul, placa.to_old])
    def test_conversions_reject_invalid_plates(self, func):
        with pytest.raises(ValueError, match="fora do padrão"):
            func("DKQA139")
        with pytest.raises(TypeError):
            func(1234567)

    def test_generate_is_reproducible(self):
        assert placa.generate(rng=random.Random(2026)) == "DKQ8U13"
        assert placa.generate(masked=True, rng=random.Random(2026)) == "DKQ8U13"
        old = placa.generate(rng=random.Random(2026), mercosul=False)
        assert old == "DKQ8139"
        assert placa.generate(True, random.Random(7), mercosul=False) == "KEM-0181"

    def test_generate_mercosul_is_keyword_only(self):
        with pytest.raises(TypeError):
            placa.generate(False, None, False)  # type: ignore[misc]


# Códigos gerados pela biblioteca (random.Random(7) e Random(1)).
RENAVAM_VALID = ["52601815907", "5260181590-7", "29141777638", " 5260 1815 907 "]


class TestRENAVAM:
    @pytest.mark.parametrize("value", RENAVAM_VALID)
    def test_valid(self, value):
        assert renavam.is_valid(value)

    @pytest.mark.parametrize(
        "value",
        [
            "52601815908",  # DV errado
            "52601815807",  # dígito da base errado
            "00000000000",  # passa no cálculo (DV 0), mas é recusado
            "609142720",  # código antigo sem os zeros à esquerda
            "5260181590",  # 10 dígitos
            "526018159077",  # 12 dígitos
            "",
            "abc",
            "٥٢٦٠١٨١٥٩٠٧",  # dígitos arábicos não são aceitos
            "<b>52601815907</b>",
        ],
    )
    def test_invalid(self, value):
        assert not renavam.is_valid(value)

    @pytest.mark.parametrize("value", NOT_STRINGS)
    def test_is_valid_never_raises(self, value):
        assert renavam.is_valid(value) is False

    def test_worked_example(self):
        # Base 5260181590 com os pesos 3 2 9 8 7 6 5 4 3 2:
        # 15 + 4 + 54 + 0 + 7 + 48 + 5 + 20 + 27 + 0 = 180; 180 % 11 = 4 e
        # 11 - 4 = 7, que é o DV. Conferido contra validate-docbr e brutils.
        digits = [5, 2, 6, 0, 1, 8, 1, 5, 9, 0]
        weights = [3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
        total = sum(d * w for d, w in zip(digits, weights, strict=True))
        assert total == 180
        assert 11 - total % 11 == 7
        assert renavam._check_digit("5260181590") == "7"

    def test_weights_go_from_2_to_9_right_to_left(self):
        # "Módulo 11, peso 9" (Portaria Denatran 27/2013): da direita para a
        # esquerda, 2, 3, ..., 9 e recomeça em 2.
        assert renavam._WEIGHTS[::-1] == (2, 3, 4, 5, 6, 7, 8, 9, 2, 3)

    @pytest.mark.parametrize("rest", [0, 1])
    def test_rest_zero_or_one_gives_digit_zero(self, rest):
        bases = [f"{n:010d}" for n in range(1, 500)]
        matching = [
            b
            for b in bases
            if sum(int(d) * w for d, w in zip(b, renavam._WEIGHTS, strict=True)) % 11
            == rest
        ]
        assert matching
        for base in matching[:5]:
            assert renavam._check_digit(base) == "0"
            assert renavam.is_valid(base + "0")

    def test_validate_messages(self):
        with pytest.raises(ValueError) as exc:
            renavam.validate("52601815908")
        assert str(exc.value) == "RENAVAM com dígito verificador incorreto."
        with pytest.raises(ValueError) as exc:
            renavam.validate("00000000000")
        assert str(exc.value) == "RENAVAM inválido: todos os dígitos são iguais."

    def test_old_nine_digit_code_padded_with_zeros(self):
        assert renavam.is_valid("609142720".zfill(11))

    def test_format(self):
        assert renavam.format("52601815907") == "52601815907"
        assert renavam.format("5260181590-7") == "52601815907"
        assert renavam.format(" 5260 1815 907 ") == "52601815907"

    def test_format_does_not_check_digits(self):
        assert renavam.format("52601815908") == "52601815908"

    @pytest.mark.parametrize("value", ["123", "", "609142720", "526018159077"])
    def test_format_wrong_length(self, value):
        with pytest.raises(ValueError, match="RENAVAM deve ter 11 dígitos"):
            renavam.format(value)

    def test_format_error_explains_old_codes(self):
        with pytest.raises(ValueError, match="Complete com zeros à esquerda"):
            renavam.format("609142720")

    def test_format_error_does_not_leak_value(self):
        with pytest.raises(ValueError) as exc:
            renavam.format("5260181590")
        assert "5260181590" not in str(exc.value)

    def test_format_type_error(self):
        with pytest.raises(
            TypeError, match=r"^RENAVAM deve ser informado como str, não int$"
        ):
            renavam.format(52601815907)  # type: ignore[arg-type]

    def test_generate_is_reproducible(self):
        assert renavam.generate(rng=random.Random(7)) == "52601815907"
        assert renavam.generate(masked=True, rng=random.Random(1)) == "29141777638"

    def test_generate_never_returns_repeated_digits(self):
        rng = random.Random(0)
        for _ in range(200):
            assert len(set(renavam.generate(rng=rng))) > 1


# Números gerados pela biblioteca (random.Random(2026), Random(1) e Random(9)).
# 79542205801 cai no caso do "desconto" do 2º DV.
CNH_VALID = ["15881399830", "158 813 998 30", "29141777683", "79542205801"]


def _weighted(base: str, weights: range) -> int:
    return sum(int(d) * w for d, w in zip(base, weights, strict=True))


class TestCNH:
    @pytest.mark.parametrize("value", CNH_VALID)
    def test_valid(self, value):
        assert cnh.is_valid(value)

    @pytest.mark.parametrize(
        "value",
        [
            "15881399831",  # 2º DV errado
            "15881399820",  # 1º DV errado
            "15881399930",  # dígito da base errado
            "79542205803",  # sem o desconto (o que o brutils aceita)
            "00000000000",  # passa no cálculo (DV 00), mas é recusado
            "11111111111",
            "1588139983",  # 10 dígitos
            "158813998300",  # 12 dígitos
            "",
            "abc",
            "١٥٨٨١٣٩٩٨٣٠",  # dígitos arábicos não são aceitos
            "<b>15881399830</b>",
        ],
    )
    def test_invalid(self, value):
        assert not cnh.is_valid(value)

    @pytest.mark.parametrize("value", NOT_STRINGS)
    def test_is_valid_never_raises(self, value):
        assert cnh.is_valid(value) is False

    def test_worked_example(self):
        # Base 158813998. 1º DV: pesos 9 a 1, soma 223, 223 % 11 = 3 -> DV 3.
        # 2º DV: pesos 1 a 9, soma 297, 297 % 11 = 0 -> DV 0.
        base = "158813998"
        assert _weighted(base, range(9, 0, -1)) == 223
        assert _weighted(base, range(1, 10)) == 297
        assert cnh._check_digits(base) == "30"

    def test_worked_example_with_discount(self):
        # Base 795422058. 1º resto: 230 % 11 = 10 -> DV 0 e desconto de 2.
        # 2º resto: 190 % 11 = 3; 3 - 2 = 1 -> DV 1. Igual ao validate-docbr.
        base = "795422058"
        assert _weighted(base, range(9, 0, -1)) == 230
        assert _weighted(base, range(1, 10)) == 190
        assert cnh._check_digits(base) == "01"

    def test_discount_wraps_around(self):
        # Desconto com 2º resto 0 ou 1: 0 - 2 = -2, que vira 9 (módulo 11), e
        # 1 - 2 = -1, que vira 10 e portanto DV 0.
        found = {}
        for n in range(1, 200_000):
            base = f"{n:09d}"
            if cnh._rest(base, cnh._FIRST_WEIGHTS) != 10:
                continue
            second = cnh._rest(base, cnh._SECOND_WEIGHTS)
            if second in (0, 1, 2) and second not in found:
                found[second] = cnh._second_check_digit(base)
            if len(found) == 3:
                break
        assert found == {0: "9", 1: "0", 2: "0"}

    def test_second_rest_ten_without_discount_gives_zero(self):
        base = next(
            f"{n:09d}"
            for n in range(1, 10_000)
            if cnh._rest(f"{n:09d}", cnh._FIRST_WEIGHTS) != 10
            and cnh._rest(f"{n:09d}", cnh._SECOND_WEIGHTS) == 10
        )
        assert cnh._second_check_digit(base) == "0"

    def test_format(self):
        assert cnh.format("15881399830") == "15881399830"
        assert cnh.format("158 813 998 30") == "15881399830"
        assert cnh.format("158.813.998-30") == "15881399830"

    def test_format_does_not_check_digits(self):
        assert cnh.format("15881399831") == "15881399831"

    @pytest.mark.parametrize("value", ["123", "", "158813998300"])
    def test_format_wrong_length(self, value):
        with pytest.raises(ValueError, match="CNH deve ter 11 dígitos"):
            cnh.format(value)

    def test_format_error_does_not_leak_value(self):
        with pytest.raises(ValueError) as exc:
            cnh.format("1588139983")
        assert "1588139983" not in str(exc.value)

    def test_format_type_error(self):
        with pytest.raises(
            TypeError, match=r"^CNH deve ser informado como str, não int$"
        ):
            cnh.format(15881399830)  # type: ignore[arg-type]

    def test_validate_messages(self):
        with pytest.raises(ValueError) as exc:
            cnh.validate("15881399831")
        assert str(exc.value) == "CNH com dígito verificador incorreto."
        with pytest.raises(ValueError) as exc:
            cnh.validate("00000000000")
        assert str(exc.value) == "CNH inválida: todos os dígitos são iguais."

    def test_generate_is_reproducible(self):
        assert cnh.generate(rng=random.Random(2026)) == "15881399830"
        assert cnh.generate(masked=True, rng=random.Random(1)) == "29141777683"

    def test_generate_never_returns_repeated_digits(self):
        rng = random.Random(0)
        for _ in range(200):
            assert len(set(cnh.generate(rng=rng))) > 1


# Gerados pela biblioteca (random.Random(2026), Random(1), Random(5) e outros).
# Os três primeiros são definitivos (começam com 1 ou 2); os demais, provisórios.
CNS_VALID = [
    "158813998690000",
    "158 8139 9869 0000",
    "291417776310002",
    "860487647593820",
    "945807302157367",
    "917400297550479",
]


class TestCNS:
    @pytest.mark.parametrize("value", CNS_VALID)
    def test_valid(self, value):
        assert cns.is_valid(value)

    @pytest.mark.parametrize(
        "value",
        [
            "158813998690001",  # DV errado (definitivo)
            "158813998691000",  # sufixo 000 trocado
            "860487647593821",  # soma não divisível por 11 (provisório)
            "360487647593820",  # 1º dígito 3
            "000000000000000",
            "100000000000000",
            "15881399869000",  # 14 dígitos
            "1588139986900000",  # 16 dígitos
            "",
            "abc",
            "١٥٨٨١٣٩٩٨٦٩٠٠٠٠",  # dígitos arábicos não são aceitos
            "<b>158813998690000</b>",
        ],
    )
    def test_invalid(self, value):
        assert not cns.is_valid(value)

    @pytest.mark.parametrize("value", NOT_STRINGS)
    def test_is_valid_never_raises(self, value):
        assert cns.is_valid(value) is False

    def test_definitive_worked_example(self):
        # PIS 10000000000: soma 1*15 = 15, 15 % 11 = 4, DV 11 - 4 = 7. Sufixo
        # 000. Resultado: 100000000000007.
        assert cns._weighted_sum("10000000000") == 15
        assert cns._definitive_tail("10000000000") == "0007"
        assert cns.is_valid("100000000000007")

    def test_definitive_dv_eleven_gives_zero(self):
        # PIS 10000000008: soma 15 + 8*5 = 55, resto 0, DV 11 vira 0.
        assert cns._weighted_sum("10000000008") == 55
        assert cns._definitive_tail("10000000008") == "0000"
        assert cns.is_valid("100000000080000")

    def test_definitive_dv_ten_uses_suffix_001(self):
        # PIS 10000000006: soma 15 + 6*5 = 45, resto 1, DV 10. Soma 2: 47,
        # resto 3, DV 8, e o sufixo vira 001. Resultado: 100000000060018.
        assert cns._weighted_sum("10000000006") == 45
        assert cns._definitive_tail("10000000006") == "0018"
        assert cns.is_valid("100000000060018")
        assert not cns.is_valid("100000000060008")

    def test_provisional_worked_example(self):
        # 860487647593820 com pesos 15 a 1: soma 660 = 11 * 60.
        assert cns._weighted_sum("860487647593820") == 660
        assert 660 % 11 == 0

    def test_format(self):
        assert cns.format("158813998690000") == "158 8139 9869 0000"
        assert cns.format("158 8139 9869 0000") == "158 8139 9869 0000"

    def test_format_does_not_check_digits(self):
        assert cns.format("158813998690001") == "158 8139 9869 0001"

    @pytest.mark.parametrize("value", ["123", "", "1588139986900000"])
    def test_format_wrong_length(self, value):
        with pytest.raises(ValueError, match="CNS deve ter 15 dígitos"):
            cns.format(value)

    def test_format_error_does_not_leak_value(self):
        with pytest.raises(ValueError) as exc:
            cns.format("15881399869000")
        assert "15881399869000" not in str(exc.value)

    def test_format_type_error(self):
        with pytest.raises(
            TypeError, match=r"^CNS deve ser informado como str, não int$"
        ):
            cns.format(158813998690000)  # type: ignore[arg-type]

    def test_validate_messages(self):
        with pytest.raises(ValueError) as exc:
            cns.validate("158813998690001")
        assert str(exc.value) == "CNS com dígito verificador incorreto."
        with pytest.raises(ValueError) as exc:
            cns.validate("360487647593820")
        assert str(exc.value) == "CNS inválido: deve começar com 1, 2, 7, 8 ou 9."

    def test_generate_is_reproducible(self):
        assert cns.generate(rng=random.Random(2026)) == "158813998690000"
        assert cns.generate(masked=True, rng=random.Random(1)) == "291 4177 7631 0002"

    def test_generate_covers_both_kinds(self):
        rng = random.Random(0)
        firsts = {cns.generate(rng=rng)[0] for _ in range(300)}
        assert firsts == set("12789")


# 690847092828 é o exemplo do brutils; os outros foram gerados pela biblioteca
# (random.Random(2026) e Random(1)) ou montados à mão para os casos de borda.
TITULO_VALID = ["159880011171", "1598 8001 1171", "180340641961", "690847092828"]


def _titulo_rest(sequence: str, weights: tuple[int, ...]) -> int:
    return sum(int(d) * w for d, w in zip(sequence, weights, strict=True)) % 11


class TestTituloEleitor:
    @pytest.mark.parametrize("value", TITULO_VALID)
    def test_valid(self, value):
        assert titulo_eleitor.is_valid(value)

    @pytest.mark.parametrize(
        "value",
        [
            "690847092829",  # 2º DV errado
            "690847092838",  # 1º DV errado
            "690847192828",  # dígito do sequencial errado
            "690847090028",  # UF 00
            "690847092928",  # UF 29
            "690847099928",  # UF 99
            "69084709282",  # 11 dígitos
            "6908470928280",  # 13 dígitos
            "",
            "abc",
            "٦٩٠٨٤٧٠٩٢٨٢٨",  # dígitos arábicos não são aceitos
            "<b>690847092828</b>",
        ],
    )
    def test_invalid(self, value):
        assert not titulo_eleitor.is_valid(value)

    @pytest.mark.parametrize("value", NOT_STRINGS)
    def test_is_valid_never_raises(self, value):
        assert titulo_eleitor.is_valid(value) is False

    def test_worked_example(self):
        # Sequencial 69084709, UF 28. 1º DV: pesos 2 a 9, soma 233, 233 % 11 = 2.
        # 2º DV: 2*7 + 8*8 + 2*9 = 96, 96 % 11 = 8. Resultado: 28 + 28.
        assert _titulo_rest("69084709", titulo_eleitor._FIRST_WEIGHTS) == 2
        assert (2 * 7 + 8 * 8 + 2 * 9) % 11 == 8
        assert titulo_eleitor._check_digits("6908470928") == "28"

    def test_rest_zero_gives_zero_outside_sao_paulo_and_minas(self):
        # Sequencial 00000014: resto 0. Rio de Janeiro (03): DV 0.
        assert _titulo_rest("00000014", titulo_eleitor._FIRST_WEIGHTS) == 0
        assert titulo_eleitor.is_valid("000000140302")
        assert not titulo_eleitor.is_valid("000000140312")

    @pytest.mark.parametrize("value", ["000000140116", "000000140213"])
    def test_rest_zero_gives_one_in_sao_paulo_and_minas(self, value):
        # Exceção sem fonte oficial (brutils): resto 0 em SP (01) e MG (02)
        # dá DV 1, e o validate-docbr discordaria.
        assert titulo_eleitor.is_valid(value)
        assert not titulo_eleitor.is_valid(value[:10] + "0" + value[11])

    def test_second_rest_zero_gives_one_in_sao_paulo(self):
        # Sequencial 00000009: 1º resto 4. 2º: 0*7 + 1*8 + 4*9 = 44, resto 0.
        assert _titulo_rest("00000009", titulo_eleitor._FIRST_WEIGHTS) == 4
        assert titulo_eleitor.is_valid("000000090141")
        assert not titulo_eleitor.is_valid("000000090140")

    def test_rest_ten_gives_zero(self):
        # Sequencial 00000006, Bahia (05): 1º resto 10 -> DV 0. 2º: 0 + 5*8 +
        # 0 = 40, resto 7.
        assert _titulo_rest("00000006", titulo_eleitor._FIRST_WEIGHTS) == 10
        assert titulo_eleitor.is_valid("000000060507")
        # 2º resto 10: sequencial 00000014 (resto 0 -> DV 0), Paraná... UF 04:
        # 0*7 + 4*8 + 0*9 = 32, resto 10 -> DV 0.
        assert titulo_eleitor.is_valid("000000140400")

    @pytest.mark.parametrize(
        ("uf", "ok"), [("00", False), ("01", True), ("28", True), ("29", False)]
    )
    def test_uf_range(self, uf, ok):
        base = "69084709" + uf
        number = base + titulo_eleitor._check_digits(base)
        assert titulo_eleitor.is_valid(number) is ok

    def test_format(self):
        assert titulo_eleitor.format("690847092828") == "6908 4709 2828"
        assert titulo_eleitor.format("6908 4709 2828") == "6908 4709 2828"
        assert titulo_eleitor.format("6908.4709.2828") == "6908 4709 2828"

    def test_format_does_not_check_digits_or_uf(self):
        assert titulo_eleitor.format("690847092829") == "6908 4709 2829"
        assert titulo_eleitor.format("690847099928") == "6908 4709 9928"

    @pytest.mark.parametrize("value", ["123", "", "6908470928280"])
    def test_format_wrong_length(self, value):
        with pytest.raises(ValueError, match="Título de eleitor deve ter 12 dígitos"):
            titulo_eleitor.format(value)

    def test_format_error_does_not_leak_value(self):
        with pytest.raises(ValueError) as exc:
            titulo_eleitor.format("69084709282")
        assert "69084709282" not in str(exc.value)

    def test_format_type_error(self):
        with pytest.raises(
            TypeError, match=r"^Título de eleitor deve ser informado como str, não int$"
        ):
            titulo_eleitor.format(690847092828)  # type: ignore[arg-type]

    def test_validate_messages(self):
        with pytest.raises(ValueError) as exc:
            titulo_eleitor.validate("690847092829")
        assert str(exc.value) == "Título de eleitor com dígito verificador incorreto."
        with pytest.raises(ValueError) as exc:
            titulo_eleitor.validate("690847099928")
        assert str(exc.value) == (
            "Título de eleitor inválido: o código da UF deve ir de 01 a 28."
        )

    def test_generate_is_reproducible(self):
        assert titulo_eleitor.generate(rng=random.Random(2026)) == "159880011171"
        assert (
            titulo_eleitor.generate(masked=True, rng=random.Random(1))
            == "1803 4064 1961"
        )

    def test_generate_never_returns_a_zero_sequence(self):
        rng = random.Random(0)
        for _ in range(500):
            assert titulo_eleitor.generate(rng=rng)[:8] != "00000000"


# Todos gerados pela biblioteca (random.Random(2026), Random(1) e Random(5)),
# exceto o de 10453901552013100012021000012321, montado à mão.
CERTIDAO_VALID = [
    "10453901552013100012021000012321",
    "104539.01.55.2013.1.00012.021.0000123-21",
    "12490641552026584829880172196025",
    "14089173552012315455507754120865",
    "20855070552016290523201642942317",  # 1º resto 10: DV 1
    "11870548552025732318389912279331",  # 2º resto 10: DV 1
    "04486739552010735314484997824191",  # 1º resto 9: DV 9 (não vira 1)
    "28005837552013163176874811193089",  # 2º resto 9: DV 9 (não vira 1)
]


class TestCertidao:
    @pytest.mark.parametrize("value", CERTIDAO_VALID)
    def test_valid(self, value):
        assert certidao.is_valid(value)

    @pytest.mark.parametrize(
        "value",
        [
            "10453901552013100012021000012322",  # 2º DV errado
            "10453901552013100012021000012311",  # 1º DV errado
            "10453901552013100012021000012421",  # dígito da base errado
            "10453901662013100012021000012310",  # serviço 66, DV certo
            "10453901552013800012021000012343",  # livro 8, DV certo
            "10453901552013000012021000012387",  # livro 0, DV certo
            "10453901662013100012021000012321",  # serviço 66
            "10453901002013100012021000012321",  # serviço 00
            "10453901552013000012021000012321",  # tipo de livro 0
            "10453901552013800012021000012321",  # tipo de livro 8
            "1045390155201310001202100001232",  # 31 dígitos
            "104539015520131000120210000123210",  # 33 dígitos
            "",
            "abc",
            "١٠٤٥٣٩٠١٥٥٢٠١٣١٠٠٠١٢٠٢١٠٠٠٠١٢٣٢١",  # dígitos arábicos
            "<b>10453901552013100012021000012321</b>",
        ],
    )
    def test_invalid(self, value):
        assert not certidao.is_valid(value)

    @pytest.mark.parametrize("value", NOT_STRINGS)
    def test_is_valid_never_raises(self, value):
        assert certidao.is_valid(value) is False

    def test_weights(self):
        # Pesos de 2 a 10, depois 0 e 1, e de novo (1º DV); começando em 1 no
        # 2º DV. Os pesos 0 e 1 aparecem depois do 10.
        assert certidao._FIRST_WEIGHTS[:12] == (2, 3, 4, 5, 6, 7, 8, 9, 10, 0, 1, 2)
        assert certidao._FIRST_WEIGHTS[-1] == 9
        assert certidao._SECOND_WEIGHTS[:12] == (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 0, 1)
        assert certidao._SECOND_WEIGHTS[-1] == 9
        assert len(certidao._FIRST_WEIGHTS) == 30
        assert len(certidao._SECOND_WEIGHTS) == 31

    def test_worked_example(self):
        # Base 104539015520131000120210000123. 1º DV: soma 288, 288 % 11 = 2.
        # 2º DV, com o 2 no fim: soma 309, 309 % 11 = 1. Resultado: 21.
        base = "104539015520131000120210000123"
        first = sum(
            int(d) * w for d, w in zip(base, certidao._FIRST_WEIGHTS, strict=True)
        )
        second = sum(
            int(d) * w
            for d, w in zip(base + "2", certidao._SECOND_WEIGHTS, strict=True)
        )
        assert (first, first % 11) == (288, 2)
        assert (second, second % 11) == (309, 1)
        assert certidao._check_digits(base) == "21"

    def test_rest_ten_gives_one(self):
        # Sem fonte oficial (validate-docbr): resto 10 vira DV 1, nos dois DV.
        base1 = CERTIDAO_VALID[4][:30]
        total = sum(
            int(d) * w for d, w in zip(base1, certidao._FIRST_WEIGHTS, strict=True)
        )
        assert total % 11 == 10
        assert certidao._check_digits(base1)[0] == "1"
        base2 = CERTIDAO_VALID[5][:30]
        first = certidao._check_digits(base2)[0]
        total = sum(
            int(d) * w
            for d, w in zip(base2 + first, certidao._SECOND_WEIGHTS, strict=True)
        )
        assert total % 11 == 10
        assert certidao._check_digits(base2)[1] == "1"

    def test_format(self):
        expected = "104539.01.55.2013.1.00012.021.0000123-21"
        assert certidao.format("10453901552013100012021000012321") == expected
        assert certidao.format(expected) == expected

    def test_format_does_not_check_digits(self):
        assert certidao.format("1" * 32) == "111111.11.11.1111.1.11111.111.1111111-11"

    @pytest.mark.parametrize("value", ["123", "", "1" * 33])
    def test_format_wrong_length(self, value):
        with pytest.raises(ValueError, match="Certidão deve ter 32 dígitos"):
            certidao.format(value)

    def test_format_error_does_not_leak_value(self):
        with pytest.raises(ValueError) as exc:
            certidao.format("1045390155201310001202100001232")
        assert "1045390155201310001202100001232" not in str(exc.value)

    def test_format_type_error(self):
        with pytest.raises(
            TypeError, match=r"^Certidão deve ser informado como str, não int$"
        ):
            certidao.format(10453901552013100012021000012321)  # type: ignore[arg-type]

    def test_validate_messages(self):
        with pytest.raises(ValueError) as exc:
            certidao.validate("10453901552013100012021000012322")
        assert str(exc.value) == "Certidão com dígito verificador incorreto."
        with pytest.raises(ValueError) as exc:
            certidao.validate("10453901662013100012021000012321")
        assert str(exc.value) == "Certidão inválida: o código do serviço deve ser 55."
        with pytest.raises(ValueError) as exc:
            certidao.validate("10453901552013800012021000012321")
        assert str(exc.value) == "Certidão inválida: o tipo do livro deve ir de 1 a 7."

    def test_generate_is_reproducible(self):
        assert certidao.generate(rng=random.Random(2026)) == CERTIDAO_VALID[2]
        assert certidao.generate(masked=True, rng=random.Random(1)) == (
            "140891.73.55.2012.3.15455.507.7541208-65"
        )

    def test_generate_stays_in_the_official_ranges(self):
        rng = random.Random(0)
        for _ in range(300):
            number = certidao.generate(rng=rng)
            assert number[8:10] == "55"
            assert 2010 <= int(number[10:14]) <= 2026
            assert 1 <= int(number[14]) <= 7


# Exemplo da especificação da Caixa (números fictícios), que diz seguir o
# padrão Febraban:
# https://tdn.totvs.com.br/download/attachments/271849056/EspecificacaoCodBarrasCobranca_11posicoes_NN.pdf
BOLETO_LINHA = "10499.00127 00200.001287 70000.000128 1 10990000016000"
BOLETO_DIGITS = "10499001270020000128770000000128110990000016000"
# O mesmo boleto como código de barras (44 dígitos): banco 104, moeda 9, DV 1,
# fator e valor 10990000016000 e o campo livre 9001200200001287000000012.
BOLETO_BARCODE = "10491109900000160009001200200001287000000012"


class TestBoleto:
    @pytest.mark.parametrize(
        "value", [BOLETO_LINHA, BOLETO_DIGITS, BOLETO_BARCODE, f"  {BOLETO_LINHA} "]
    )
    def test_valid(self, value):
        assert boleto.is_valid(value)

    @pytest.mark.parametrize(
        "value",
        [
            "10499.00127 00200.001287 70000.000128 2 10990000016000",  # DV geral
            "10499.00128 00200.001287 70000.000128 1 10990000016000",  # DV do campo 1
            "10499.00127 00200.001288 70000.000128 1 10990000016000",  # DV do campo 2
            "10499.00127 00200.001287 70000.000129 1 10990000016000",  # DV do campo 3
            "10499.00127 00200.001287 70000.000128 1 10990000016001",  # valor
            "10491109900000160009001200200001287000000112",  # barras: campo livre
            "10492109900000160009001200200001287000000012",  # barras: DV geral
            "1049110990000016000900120020000128700000001",  # 43 dígitos
            "104911099000001600090012002000012870000000123",  # 45 dígitos
            "1049900127002000012877000000012811099000001600",  # 46 dígitos
            "",
            "abc",
            "<b>" + BOLETO_DIGITS + "</b>",
        ],
    )
    def test_invalid(self, value):
        assert not boleto.is_valid(value)

    @pytest.mark.parametrize("value", NOT_STRINGS)
    def test_is_valid_never_raises(self, value):
        assert boleto.is_valid(value) is False

    def test_collection_slip_is_not_supported(self):
        # Arrecadação (contas de consumo e tributos) começa com 8 e usa outro
        # padrão: nem o código de barras nem a linha com dígitos corretos para
        # o boleto de cobrança são aceitos.
        head = "8019"  # banco 801, moeda 9
        rest = BOLETO_BARCODE[5:]
        barcode = f"{head}{boleto._mod11(head + rest)}{rest}"
        # Sem a regra do prefixo, o DV geral estaria certo.
        assert boleto._mod11(barcode[:4] + barcode[5:]) == int(barcode[4])
        assert boleto.is_valid(barcode) is False
        with pytest.raises(
            ValueError, match=r"^Boleto de arrecadação .* só cobrança\.$"
        ):
            boleto.validate(barcode)

    def test_worked_example_from_the_spec(self):
        # Campo 1: 104990012, pesos 2 1 2 1 2 1 2 1 2 (da direita para a
        # esquerda): soma dos dígitos dos produtos 33, 33 % 10 = 3, DV 10 - 3.
        assert boleto._mod10("104990012") == 7
        assert boleto._mod10("0020000128") == 7
        assert boleto._mod10("7000000012") == 8
        # O 3º campo da especificação, "3200000010", dá DV 2.
        assert boleto._mod10("3200000010") == 2
        # DV geral: soma 362, 362 % 11 = 10, 11 - 10 = 1.
        assert boleto._mod11(BOLETO_BARCODE[:4] + BOLETO_BARCODE[5:]) == 1

    def test_mod10_zero_remainder_gives_zero(self):
        # "19": 9 * 2 = 18 (1 + 8 = 9) e 1 * 1 = 1; soma 10, resto 0, DV 0 (e
        # não 10).
        assert boleto._mod10("19") == 0

    @pytest.mark.parametrize("digits", ["0000", "0005", "0006"])
    def test_mod11_remainders_that_give_one(self, digits):
        # Soma 0 (DV 11), soma 10 (resto 10, DV 1) e soma 12 (resto 1, DV 10):
        # nos três casos o DV é 1.
        assert boleto._mod11(digits) == 1

    @pytest.mark.parametrize(
        ("digits", "expected"),
        [
            ("0001", 9),  # soma 2
            ("0002", 7),  # soma 4
            ("100000000", 9),  # o 9º peso da direita recomeça em 2: soma 2
            ("010000000", 2),  # o 8º peso da direita é 9: soma 9
        ],
    )
    def test_mod11_weights_cycle_from_two_to_nine(self, digits, expected):
        assert boleto._mod11(digits) == expected

    def test_format_linha_digitavel(self):
        assert boleto.format(BOLETO_DIGITS) == BOLETO_LINHA
        assert boleto.format(BOLETO_LINHA) == BOLETO_LINHA

    def test_format_barcode_has_no_mask(self):
        assert boleto.format(BOLETO_BARCODE) == BOLETO_BARCODE
        assert boleto.format(
            "1049 1109 9000 0016 0009 0012 0020 0001 2870 0000 0012"
        ) == (BOLETO_BARCODE)

    def test_format_does_not_check_digits(self):
        assert (
            boleto.format("1" * 47)
            == "11111.11111 11111.111111 11111.111111 1 11111111111111"
        )

    @pytest.mark.parametrize("value", ["123", "", "1" * 45, "1" * 48])
    def test_format_wrong_length(self, value):
        with pytest.raises(ValueError, match="Boleto deve ter 44"):
            boleto.format(value)

    def test_format_error_does_not_leak_value(self):
        with pytest.raises(ValueError) as exc:
            boleto.format("1234567890123")
        assert "1234567890123" not in str(exc.value)

    def test_format_type_error(self):
        with pytest.raises(
            TypeError, match=r"^Boleto deve ser informado como str, não int$"
        ):
            boleto.format(10499001270020000128770000000128110990000016000)  # type: ignore[arg-type]

    def test_validate_returns_the_digits(self):
        assert boleto.validate(BOLETO_LINHA) == BOLETO_DIGITS
        assert boleto.validate(BOLETO_BARCODE) == BOLETO_BARCODE

    def test_validate_messages(self):
        with pytest.raises(ValueError) as exc:
            boleto.validate(BOLETO_LINHA[:-1] + "1")
        assert str(exc.value) == "Boleto com dígito verificador incorreto."


# Exemplo do Manual de Padrões para Iniciação do Pix do Banco Central (versão 1
# do UUID; o manual não exige a versão 4).
PIX_MANUAL = "123e4567-e12b-12d1-a456-426655440000"
PIX_COMPACT = "123e4567e12b12d1a456426655440000"


class TestPixAleatoria:
    @pytest.mark.parametrize(
        "value",
        [
            PIX_MANUAL,
            PIX_COMPACT,
            PIX_MANUAL.upper(),
            "f38b2ffc-80a4-4f5a-91c9-bc701e7ea419",  # random.Random(2026)
            f"  {PIX_MANUAL} ",
            "00000000-0000-0000-0000-000000000000",
        ],
    )
    def test_valid(self, value):
        assert pix_aleatoria.is_valid(value)

    @pytest.mark.parametrize(
        "value",
        [
            "123e4567-e12b-12d1-a456-42665544000",  # 31 dígitos
            "123e4567-e12b-12d1-a456-4266554400000",  # 33 dígitos
            "123e4567-e12b-12d1-a456-42665544000g",  # g não é hexadecimal
            "123e4567-e12b-12d1-a456-42665544000٣",  # dígito arábico
            "",
            "abc",
            "<b>" + PIX_MANUAL + "</b>",
        ],
    )
    def test_invalid(self, value):
        assert not pix_aleatoria.is_valid(value)

    @pytest.mark.parametrize("value", NOT_STRINGS)
    def test_is_valid_never_raises(self, value):
        assert pix_aleatoria.is_valid(value) is False

    def test_format_always_gives_lowercase_with_hyphens(self):
        assert pix_aleatoria.format(PIX_COMPACT) == PIX_MANUAL
        assert pix_aleatoria.format(PIX_MANUAL.upper()) == PIX_MANUAL
        assert pix_aleatoria.format(f" {PIX_MANUAL} ") == PIX_MANUAL

    def test_validate_gives_the_compact_lowercase_form(self):
        assert pix_aleatoria.validate(PIX_MANUAL.upper()) == PIX_COMPACT
        assert pix_aleatoria.validate(PIX_MANUAL) == PIX_COMPACT

    @pytest.mark.parametrize("value", ["123", "", "1" * 33])
    def test_format_wrong_length(self, value):
        with pytest.raises(ValueError, match="deve ter 32 dígitos hexadecimais"):
            pix_aleatoria.format(value)

    def test_format_not_hex(self):
        with pytest.raises(ValueError, match="só dígitos hexadecimais"):
            pix_aleatoria.format("g" * 32)

    def test_error_does_not_leak_value(self):
        with pytest.raises(ValueError) as exc:
            pix_aleatoria.validate("segredo-segredo-segredo-segredo-1234")
        assert "segredo" not in str(exc.value)

    def test_format_type_error(self):
        with pytest.raises(
            TypeError,
            match=r"^Chave Pix aleatória deve ser informado como str, não int$",
        ):
            pix_aleatoria.format(123)  # type: ignore[arg-type]

    def test_generate_is_reproducible(self):
        assert pix_aleatoria.generate(rng=random.Random(1)) == (
            "cd613e30d8f14adf91b7584a2265b1f5"
        )
        assert pix_aleatoria.generate(masked=True, rng=random.Random(2026)) == (
            "f38b2ffc-80a4-4f5a-91c9-bc701e7ea419"
        )

    def test_generate_makes_version_4_uuids(self):
        rng = random.Random(0)
        for _ in range(200):
            key = pix_aleatoria.generate(masked=True, rng=rng)
            assert key[14] == "4"  # versão
            assert key[19] in "89ab"  # variante da RFC 4122
            assert key == key.lower()


class TestLeadingZeroRecipe:
    """A receita de docs/guia.md para o zero à esquerda que sumiu."""

    def test_cpf_without_leading_zero_is_refused_but_zfill_recovers_it(self):
        number = "07981933102"  # gerado com random.Random(2026), não é real
        lost = str(int(number))
        assert len(lost) == 10
        assert not cpf.is_valid(lost)
        assert not cpf.is_valid(int(number))  # type: ignore[arg-type]
        assert cpf.is_valid(lost.zfill(11))
        assert lost.zfill(11) == number

    def test_cnpj_without_leading_zero_is_refused_but_zfill_recovers_it(self):
        number = "02931375858480"  # gerado com random.Random(5), não é real
        lost = str(int(number))
        assert not cnpj.is_valid(lost)
        assert cnpj.is_valid(lost.zfill(14))


def _barcode(bank: str, factor: int, cents: int, free_field: str = "9" * 25) -> str:
    # Monta um código de barras válido (só para os testes): sem boleto real.
    rest = f"{factor:04d}{cents:010d}{free_field}"
    head = f"{bank}9"
    return f"{head}{boleto._mod11(head + rest)}{rest}"


class TestBoletoParse:
    REFERENCE = date(2026, 12, 18)

    def test_spec_example_from_barcode_and_from_linha(self):
        # Fator 1099 e valor 0000016000 (R$ 160,00), banco 104. Em 2000 o
        # vencimento é 10/10/2000; em 2026 o ciclo mais próximo é o de 2025.
        for value in (BOLETO_LINHA, BOLETO_DIGITS, BOLETO_BARCODE):
            info = boleto.parse(value, reference=date(2000, 10, 1))
            assert info == boleto.BoletoInfo(
                bank="104",
                currency="9",
                amount=Decimal("160.00"),
                due_date=date(2000, 10, 10),
            )
            assert boleto.parse(value, reference=self.REFERENCE).due_date == date(
                2025, 6, 1
            )

    def test_amount_is_exact_decimal_with_two_places(self):
        info = boleto.parse(_barcode("001", 1000, 1), reference=self.REFERENCE)
        assert info.amount == Decimal("0.01")
        assert str(info.amount) == "0.01"
        big = boleto.parse(
            _barcode("001", 1000, 9_999_999_999), reference=self.REFERENCE
        )
        assert big.amount == Decimal("99999999.99")

    def test_zero_amount_and_zero_factor_mean_not_informed(self):
        info = boleto.parse(_barcode("237", 0, 0), reference=self.REFERENCE)
        assert info.amount is None
        assert info.due_date is None
        assert info.bank == "237"

    @pytest.mark.parametrize(
        ("factor", "expected"),
        [
            (1156, date(2000, 12, 6)),  # Santander: 06/12/2000 = 1156
            (9999, date(2025, 2, 21)),  # último dia do ciclo antigo
            (1000, date(2025, 2, 22)),  # Santander: a partir de 22/02/2025 = 1000
            (1001, date(2025, 2, 23)),
            (1002, date(2025, 2, 24)),
        ],
    )
    def test_factor_vectors(self, factor, expected):
        # Referência no dia esperado: o ciclo certo é o dele.
        info = boleto.parse(_barcode("104", factor, 100), reference=expected)
        assert info.due_date == expected

    def test_cycle_follows_the_reference(self):
        barcode = _barcode("104", 1000, 100)
        assert boleto.parse(barcode, reference=date(2025, 2, 21)).due_date == date(
            2025, 2, 22
        )
        assert boleto.parse(barcode, reference=date(2000, 7, 1)).due_date == date(
            2000, 7, 3
        )
        # Próximo ciclo: 9999 é 13/10/2049 e o 1000 volta em 14/10/2049.
        assert boleto.parse(barcode, reference=date(2049, 10, 14)).due_date == date(
            2049, 10, 14
        )
        last = _barcode("104", 9999, 100)
        assert boleto.parse(last, reference=date(2049, 10, 13)).due_date == date(
            2049, 10, 13
        )

    def test_tie_goes_to_the_newer_cycle(self):
        # Meio caminho entre 2000-07-03 e 2025-02-22 (factor 1000): 4500 dias.
        first = date(2000, 7, 3)
        barcode = _barcode("104", 1000, 100)
        half = first + timedelta(days=4500)
        assert boleto.parse(barcode, reference=half).due_date == date(2025, 2, 22)
        before = half - timedelta(days=1)
        assert boleto.parse(barcode, reference=before).due_date == first

    def test_low_factors_only_exist_in_the_first_cycle(self):
        info = boleto.parse(_barcode("104", 1, 100), reference=self.REFERENCE)
        assert info.due_date == date(1997, 10, 8)

    def test_reference_at_the_end_of_the_calendar_does_not_overflow(self):
        info = boleto.parse(_barcode("104", 9999, 100), reference=date.max)
        assert info.due_date is not None
        assert info.due_date <= date.max

    def test_last_day_of_the_calendar_is_kept(self):
        # Fator 6755 no ciclo 324 cai exatamente em 9999-12-31: não recua.
        info = boleto.parse(_barcode("104", 6755, 100), reference=date.max)
        assert info.due_date == date.max
        late = boleto.parse(_barcode("104", 9999, 100), reference=date.max)
        assert late.due_date == date(9984, 3, 28)

    def test_reference_before_the_base_date(self):
        info = boleto.parse(_barcode("104", 1000, 100), reference=date.min)
        assert info.due_date == date(2000, 7, 3)

    def test_arrecadacao_is_not_supported(self):
        head = "8019"
        rest = BOLETO_BARCODE[5:]
        barcode = f"{head}{boleto._mod11(head + rest)}{rest}"
        with pytest.raises(
            ValueError, match=r"^Boleto de arrecadação .* só cobrança\.$"
        ):
            boleto.parse(barcode, reference=self.REFERENCE)

    @pytest.mark.parametrize(
        ("value", "message"),
        [
            ("123", "44 .* ou 47"),
            ("<b>" + BOLETO_DIGITS + "</b>", "inválid|caracter"),
            (BOLETO_LINHA.replace(" 1 ", " 2 "), "dígito verificador"),
        ],
    )
    def test_invalid_input_raises_like_validate(self, value, message):
        with pytest.raises(ValueError, match=message):
            boleto.parse(value, reference=self.REFERENCE)

    @pytest.mark.parametrize("value", NOT_STRINGS)
    def test_non_str_raises_type_error(self, value):
        with pytest.raises(TypeError):
            boleto.parse(value, reference=self.REFERENCE)

    @pytest.mark.parametrize("reference", ["2026-12-18", 20261218, None])
    def test_reference_must_be_a_date(self, reference):
        with pytest.raises(TypeError, match=r"^reference deve ser date\.$"):
            boleto.parse(BOLETO_DIGITS, reference=reference)  # type: ignore[arg-type]

    def test_error_messages_do_not_repeat_the_input(self):
        bad = BOLETO_LINHA.replace(" 1 ", " 2 ")
        with pytest.raises(ValueError) as error:
            boleto.parse(bad, reference=self.REFERENCE)
        assert BOLETO_DIGITS[:10] not in str(error.value)

    def test_reference_is_required_and_keyword_only(self):
        with pytest.raises(TypeError):
            boleto.parse(BOLETO_DIGITS)  # type: ignore[call-arg]
        with pytest.raises(TypeError):
            boleto.parse(BOLETO_DIGITS, self.REFERENCE)  # type: ignore[misc]


# --- Boleto de arrecadação (ADR 0038) -----------------------------------------

# Exemplo do README do pacote ``febraban-barcode`` (outra implementação): produto
# 8, segmento 4, identificador 6 (módulo 10), DV geral 7; os DVs dos 4 blocos são
# 9, 0, 4 e 5. Valor 1099 centavos (R$ 10,99).
ARRECADACAO_BARCODE = "84670000000109910422023123100000000000054321"
ARRECADACAO_DIGITS = "846700000009109910422020312310000004000000543215"
ARRECADACAO_LINHA = "84670000000-9 10991042202-0 31231000000-4 00000054321-5"


def _arrecadacao_barcode(
    value_id: str, cents: int = 1099, segment: str = "4", tail: str = "9" * 29
) -> str:
    # Monta um código de barras válido (só para os testes): sem boleto real.
    mod = boleto_arrecadacao._mod10 if value_id in "67" else boleto_arrecadacao._mod11
    head = f"8{segment}{value_id}"
    rest = f"{cents:011d}{tail}"
    return f"{head}{mod(head + rest)}{rest}"


def _arrecadacao_linha(barcode: str) -> str:
    # Os 4 blocos de 11 dígitos, cada um com o DV do módulo do identificador.
    mod = boleto_arrecadacao._mod10 if barcode[2] in "67" else boleto_arrecadacao._mod11
    return "".join(
        barcode[i : i + 11] + str(mod(barcode[i : i + 11])) for i in range(0, 44, 11)
    )


class TestBoletoArrecadacao:
    @pytest.mark.parametrize(
        "value",
        [
            ARRECADACAO_BARCODE,
            ARRECADACAO_DIGITS,
            ARRECADACAO_LINHA,
            "84670000000 9 10991042202 0 31231000000 4 00000054321 5",
            "  84670000000-9 10991042202-0 31231000000-4 00000054321-5  ",
        ],
    )
    def test_valid(self, value):
        assert boleto_arrecadacao.is_valid(value)

    @pytest.mark.parametrize(
        "value",
        [
            # DV de cada bloco da linha, um de cada vez.
            "84670000000-0 10991042202-0 31231000000-4 00000054321-5",
            "84670000000-9 10991042202-1 31231000000-4 00000054321-5",
            "84670000000-9 10991042202-0 31231000000-5 00000054321-5",
            "84670000000-9 10991042202-0 31231000000-4 00000054321-6",
            # DV geral errado no código de barras (a 4ª posição).
            "84680000000109910422023123100000000000054321",
            # Valor trocado: o DV geral e o do bloco 1 deixam de bater.
            "84670000001109910422023123100000000000054321",
            "",
            "1" * 43,
            "1" * 45,
            "1" * 47,
            "1" * 49,
            "8467000000010991042202312310000000000005432a",
        ],
    )
    def test_invalid(self, value):
        assert not boleto_arrecadacao.is_valid(value)

    @pytest.mark.parametrize("value", NOT_STRINGS)
    def test_is_valid_never_raises(self, value):
        assert boleto_arrecadacao.is_valid(value) is False

    def test_collection_and_bank_slips_do_not_mix(self):
        # Cada módulo só aceita o seu: o 8 é arrecadação, os outros são cobrança.
        assert not boleto.is_valid(ARRECADACAO_BARCODE)
        assert not boleto.is_valid(ARRECADACAO_LINHA)
        assert not boleto_arrecadacao.is_valid(BOLETO_BARCODE)
        assert not boleto_arrecadacao.is_valid(BOLETO_LINHA)
        with pytest.raises(ValueError, match=r"^Boleto de arrecadação deve começar"):
            boleto_arrecadacao.validate(BOLETO_BARCODE)

    def test_febraban_dv_examples(self):
        # Seção 07 (módulo 10) e seção 09 (módulo 11) do layout da Febraban:
        # o mesmo número "01230067896" dá DV 3 e DV 0.
        assert boleto_arrecadacao._mod10("01230067896") == 3
        assert boleto_arrecadacao._mod11("01230067896") == 0

    def test_mod10_zero_remainder_gives_zero(self):
        assert boleto_arrecadacao._mod10("19") == 0

    @pytest.mark.parametrize(
        ("digits", "expected"),
        [
            ("0", 0),  # soma 0, resto 0: DV 0 (e não 11)
            ("06", 0),  # soma 12, resto 1: DV 0 (e não 10)
            ("05", 1),  # soma 10, resto 10: DV 1
            ("01", 9),  # soma 2, resto 2
            ("02", 7),  # soma 4, resto 4
            ("1" + "0" * 7, 2),  # peso 9 (8ª posição): soma 9
            ("1" + "0" * 8, 9),  # peso 2 de novo (9ª posição): soma 2
        ],
    )
    def test_mod11_rules(self, digits, expected):
        # Diferente da cobrança: resto 0 e 1 dão DV 0, não 1.
        assert boleto_arrecadacao._mod11(digits) == expected

    @pytest.mark.parametrize("value_id", ["6", "7", "8", "9"])
    def test_every_value_identifier_is_accepted(self, value_id):
        barcode = _arrecadacao_barcode(value_id)
        assert boleto_arrecadacao.is_valid(barcode)
        assert boleto_arrecadacao.is_valid(_arrecadacao_linha(barcode))

    @pytest.mark.parametrize("value_id", ["6", "7"])
    def test_module10_identifiers_reject_the_module11_dv(self, value_id):
        barcode = _arrecadacao_barcode(value_id)
        wrong = str((int(barcode[3]) + 1) % 10)
        assert not boleto_arrecadacao.is_valid(barcode[:3] + wrong + barcode[4:])

    @pytest.mark.parametrize("value_id", ["0", "1", "2", "3", "4", "5"])
    def test_unknown_value_identifier(self, value_id):
        # Mesmo com um DV que bateria pelo módulo 10, o identificador manda.
        head = f"84{value_id}"
        rest = f"{1099:011d}" + "9" * 29
        barcode = f"{head}{boleto_arrecadacao._mod10(head + rest)}{rest}"
        assert not boleto_arrecadacao.is_valid(barcode)
        with pytest.raises(pybrdocs.exceptions.InvalidFormat) as exc:
            boleto_arrecadacao.validate(barcode)
        assert str(exc.value) == (
            "Boleto de arrecadação com identificador de valor inválido "
            "(deve ser 6, 7, 8 ou 9)."
        )

    def test_format_linha_digitavel(self):
        assert boleto_arrecadacao.format(ARRECADACAO_DIGITS) == ARRECADACAO_LINHA
        assert boleto_arrecadacao.format(ARRECADACAO_LINHA) == ARRECADACAO_LINHA

    def test_format_barcode_has_no_mask(self):
        assert boleto_arrecadacao.format(ARRECADACAO_BARCODE) == ARRECADACAO_BARCODE
        assert (
            boleto_arrecadacao.format(
                " ".join([ARRECADACAO_BARCODE[:22], ARRECADACAO_BARCODE[22:]])
            )
            == ARRECADACAO_BARCODE
        )

    def test_format_does_not_check_digits(self):
        assert boleto_arrecadacao.format("1" * 48) == " ".join(["11111111111-1"] * 4)

    @pytest.mark.parametrize("value", ["123", "", "1" * 45, "1" * 47, "1" * 49])
    def test_format_wrong_length(self, value):
        with pytest.raises(ValueError, match="Boleto de arrecadação deve ter 44"):
            boleto_arrecadacao.format(value)

    def test_error_messages_do_not_leak_the_value(self):
        for call in (boleto_arrecadacao.format, boleto_arrecadacao.validate):
            with pytest.raises(ValueError) as exc:
                call("1234567890123")
            assert "1234567890123" not in str(exc.value)

    def test_type_error(self):
        with pytest.raises(
            TypeError,
            match=r"^Boleto de arrecadação deve ser informado como str, não int$",
        ):
            boleto_arrecadacao.validate(1)  # type: ignore[arg-type]

    def test_validate_returns_the_digits(self):
        assert boleto_arrecadacao.validate(ARRECADACAO_LINHA) == ARRECADACAO_DIGITS
        assert boleto_arrecadacao.validate(ARRECADACAO_BARCODE) == ARRECADACAO_BARCODE

    def test_validate_checksum_message(self):
        with pytest.raises(ValueError) as exc:
            boleto_arrecadacao.validate(ARRECADACAO_LINHA[:-1] + "6")
        assert (
            str(exc.value) == "Boleto de arrecadação com dígito verificador incorreto."
        )

    def test_validate_exception_types(self):
        with pytest.raises(pybrdocs.exceptions.InvalidLength):
            boleto_arrecadacao.validate("1" * 45)
        with pytest.raises(pybrdocs.exceptions.InvalidFormat):
            boleto_arrecadacao.validate(BOLETO_BARCODE)
        with pytest.raises(pybrdocs.exceptions.InvalidChecksum):
            boleto_arrecadacao.validate(ARRECADACAO_LINHA[:-1] + "6")

    def test_parse_vector_from_barcode_and_from_linha(self):
        for value in (ARRECADACAO_BARCODE, ARRECADACAO_DIGITS, ARRECADACAO_LINHA):
            assert boleto_arrecadacao.parse(
                value
            ) == boleto_arrecadacao.ArrecadacaoInfo(
                segment="4", value_id="6", amount=Decimal("10.99")
            )

    @pytest.mark.parametrize(
        ("value_id", "amount"),
        [
            ("6", Decimal("10.99")),
            ("8", Decimal("10.99")),
            ("7", None),  # valor de referência: não são reais
            ("9", None),
        ],
    )
    def test_parse_amount_depends_on_the_value_identifier(self, value_id, amount):
        info = boleto_arrecadacao.parse(_arrecadacao_barcode(value_id))
        assert info.value_id == value_id
        assert info.amount == amount

    def test_parse_amount_is_exact_decimal_with_two_places(self):
        one_cent = boleto_arrecadacao.parse(_arrecadacao_barcode("6", cents=1))
        assert one_cent.amount == Decimal("0.01")
        assert str(one_cent.amount) == "0.01"
        big = boleto_arrecadacao.parse(_arrecadacao_barcode("8", cents=10**11 - 1))
        assert big.amount == Decimal("999999999.99")

    def test_parse_zero_amount_means_not_informed(self):
        assert (
            boleto_arrecadacao.parse(_arrecadacao_barcode("6", cents=0)).amount is None
        )

    @pytest.mark.parametrize("segment", ["1", "2", "3", "4", "5", "6", "7", "9"])
    def test_parse_segment(self, segment):
        info = boleto_arrecadacao.parse(_arrecadacao_barcode("6", segment=segment))
        assert info.segment == segment

    def test_parse_rejects_what_validate_rejects(self):
        for bad in ("1" * 45, BOLETO_BARCODE, ARRECADACAO_LINHA[:-1] + "6"):
            with pytest.raises(ValueError):
                boleto_arrecadacao.parse(bad)
        with pytest.raises(TypeError):
            boleto_arrecadacao.parse(1)  # type: ignore[arg-type]
