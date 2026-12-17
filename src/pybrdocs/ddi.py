"""DDI (código de país): diz a que país ou território um código pertence.

O DDI é o código que vem antes do número de telefone nas chamadas
internacionais (``+55`` para o Brasil). A UIT o define na Recomendação ITU-T
E.164 e publica a lista dos códigos atribuídos como anexo ao seu Boletim
Operacional (https://www.itu.int/pub/T-SP-E.164D). Os códigos têm de 1 a 3
dígitos e nenhum começa com 0.

Vários países podem dividir um código: o ``+1`` é o Plano de Numeração da
América do Norte (Estados Unidos, Canadá e boa parte do Caribe), o ``+7`` é da
Rússia e do Cazaquistão, e o ``+44`` inclui Guernsey, Jersey e a Ilha de Man.
Por isso :func:`countries` devolve uma tupla. Separar os países de um código
compartilhado exige o número inteiro e fica fora deste módulo.

Só entram códigos de **país ou território**. Os códigos de serviços globais
(800, 808, 870, 878, 881, 882, 883, 888 e 979, como o 0800 internacional e os
telefones por satélite) não têm país e são recusados.

Fontes: a relação de códigos e territórios foi extraída do
``libphonenumber`` do Google (versão 9.0.45 do pacote ``phonenumbers``, licença
Apache 2.0), que acompanha os boletins da UIT. Os nomes em português vêm do
Unicode CLDR (``cldr-json``, ``pt/territories.json``), sob a licença Unicode
v3: Copyright © 1991-2025 Unicode, Inc. Os nomes são os do CLDR, não uma
tradução oficial da UIT, que publica só em inglês, francês e espanhol.

Conferência: os códigos foram comparados com a lista oficial da UIT de 15 de
dezembro de 2016 (Anexo ao Boletim Operacional nº 1114,
https://www.itu.int/dms_pub/itu-t/opb/sp/T-SP-E.164D-2016-PDF-E.pdf). Todo
código de país da lista está aqui, exceto o 379 (Cidade do Vaticano, atribuído
mas sem uso: o Vaticano é atendido pelo +39), o 388 (grupo de países, código
compartilhado) e o 991 (teste), além dos serviços globais já citados. O 970 está
aqui e, na lista da UIT, aparece como "reservado para a Autoridade Palestina".
A UIT lista uma entidade por código (por exemplo, só o Reino Unido no +44); a
divisão em territórios (Guernsey, Jersey, Ilha de Man...) vem do
``libphonenumber`` e não foi conferida com a UIT. Mudanças depois de 2016 não
foram conferidas.

Examples:
    >>> from pybrdocs import ddi
    >>> ddi.countries("55")
    ('Brasil',)
    >>> ddi.countries("7")
    ('Rússia', 'Cazaquistão')
"""

from __future__ import annotations

from ._utils import check_input, is_well_formed, only_digits
from .exceptions import InvalidFormat, InvalidLength

__all__ = ["countries", "is_valid", "validate"]

_MAX_LENGTH = 3

# Código -> países e territórios. O primeiro é o país principal do código
# (o que o libphonenumber trata como principal); os demais seguem em ordem
# alfabética. Fontes no docstring do módulo. A consulta num dicionário é O(1)
# e a tabela tem tamanho fixo (206 códigos).
_COUNTRIES_BY_CODE: dict[str, tuple[str, ...]] = {
    "1": (
        "Estados Unidos",
        "Anguila",
        "Antígua e Barbuda",
        "Bahamas",
        "Barbados",
        "Bermudas",
        "Canadá",
        "Dominica",
        "Granada",
        "Guam",
        "Ilhas Cayman",
        "Ilhas Marianas do Norte",
        "Ilhas Turcas e Caicos",
        "Ilhas Virgens Americanas",
        "Ilhas Virgens Britânicas",
        "Jamaica",
        "Montserrat",
        "Porto Rico",
        "República Dominicana",
        "Samoa Americana",
        "Santa Lúcia",
        "São Cristóvão e Névis",
        "São Vicente e Granadinas",
        "Sint Maarten",
        "Trinidad e Tobago",
    ),
    "7": (
        "Rússia",
        "Cazaquistão",
    ),
    "20": ("Egito",),
    "27": ("África do Sul",),
    "30": ("Grécia",),
    "31": ("Países Baixos",),
    "32": ("Bélgica",),
    "33": ("França",),
    "34": ("Espanha",),
    "36": ("Hungria",),
    "39": (
        "Itália",
        "Cidade do Vaticano",
    ),
    "40": ("Romênia",),
    "41": ("Suíça",),
    "43": ("Áustria",),
    "44": (
        "Reino Unido",
        "Guernsey",
        "Ilha de Man",
        "Jersey",
    ),
    "45": ("Dinamarca",),
    "46": ("Suécia",),
    "47": (
        "Noruega",
        "Svalbard e Jan Mayen",
    ),
    "48": ("Polônia",),
    "49": ("Alemanha",),
    "51": ("Peru",),
    "52": ("México",),
    "53": ("Cuba",),
    "54": ("Argentina",),
    "55": ("Brasil",),
    "56": ("Chile",),
    "57": ("Colômbia",),
    "58": ("Venezuela",),
    "60": ("Malásia",),
    "61": (
        "Austrália",
        "Ilha Christmas",
        "Ilhas Cocos (Keeling)",
    ),
    "62": ("Indonésia",),
    "63": ("Filipinas",),
    "64": ("Nova Zelândia",),
    "65": ("Singapura",),
    "66": ("Tailândia",),
    "81": ("Japão",),
    "82": ("Coreia do Sul",),
    "84": ("Vietnã",),
    "86": ("China",),
    "90": ("Turquia",),
    "91": ("Índia",),
    "92": ("Paquistão",),
    "93": ("Afeganistão",),
    "94": ("Sri Lanka",),
    "95": ("Mianmar (Birmânia)",),
    "98": ("Irã",),
    "211": ("Sudão do Sul",),
    "212": (
        "Marrocos",
        "Saara Ocidental",
    ),
    "213": ("Argélia",),
    "216": ("Tunísia",),
    "218": ("Líbia",),
    "220": ("Gâmbia",),
    "221": ("Senegal",),
    "222": ("Mauritânia",),
    "223": ("Mali",),
    "224": ("Guiné",),
    "225": ("Costa do Marfim",),
    "226": ("Burquina Faso",),
    "227": ("Níger",),
    "228": ("Togo",),
    "229": ("Benin",),
    "230": ("Maurício",),
    "231": ("Libéria",),
    "232": ("Serra Leoa",),
    "233": ("Gana",),
    "234": ("Nigéria",),
    "235": ("Chade",),
    "236": ("República Centro-Africana",),
    "237": ("Camarões",),
    "238": ("Cabo Verde",),
    "239": ("São Tomé e Príncipe",),
    "240": ("Guiné Equatorial",),
    "241": ("Gabão",),
    "242": ("República do Congo",),
    "243": ("Congo - Kinshasa",),
    "244": ("Angola",),
    "245": ("Guiné-Bissau",),
    "246": ("Território Britânico do Oceano Índico",),
    "247": ("Ilha de Ascensão",),
    "248": ("Seicheles",),
    "249": ("Sudão",),
    "250": ("Ruanda",),
    "251": ("Etiópia",),
    "252": ("Somália",),
    "253": ("Djibuti",),
    "254": ("Quênia",),
    "255": ("Tanzânia",),
    "256": ("Uganda",),
    "257": ("Burundi",),
    "258": ("Moçambique",),
    "260": ("Zâmbia",),
    "261": ("Madagascar",),
    "262": (
        "Reunião",
        "Mayotte",
    ),
    "263": ("Zimbábue",),
    "264": ("Namíbia",),
    "265": ("Malaui",),
    "266": ("Lesoto",),
    "267": ("Botsuana",),
    "268": ("Essuatíni",),
    "269": ("Comores",),
    "290": (
        "Santa Helena",
        "Tristão da Cunha",
    ),
    "291": ("Eritreia",),
    "297": ("Aruba",),
    "298": ("Ilhas Faroé",),
    "299": ("Groenlândia",),
    "350": ("Gibraltar",),
    "351": ("Portugal",),
    "352": ("Luxemburgo",),
    "353": ("Irlanda",),
    "354": ("Islândia",),
    "355": ("Albânia",),
    "356": ("Malta",),
    "357": ("Chipre",),
    "358": (
        "Finlândia",
        "Ilhas Aland",
    ),
    "359": ("Bulgária",),
    "370": ("Lituânia",),
    "371": ("Letônia",),
    "372": ("Estônia",),
    "373": ("Moldávia",),
    "374": ("Armênia",),
    "375": ("Bielorrússia",),
    "376": ("Andorra",),
    "377": ("Mônaco",),
    "378": ("San Marino",),
    "380": ("Ucrânia",),
    "381": ("Sérvia",),
    "382": ("Montenegro",),
    "383": ("Kosovo",),
    "385": ("Croácia",),
    "386": ("Eslovênia",),
    "387": ("Bósnia e Herzegovina",),
    "389": ("Macedônia do Norte",),
    "420": ("Tchéquia",),
    "421": ("Eslováquia",),
    "423": ("Liechtenstein",),
    "500": ("Ilhas Malvinas",),
    "501": ("Belize",),
    "502": ("Guatemala",),
    "503": ("El Salvador",),
    "504": ("Honduras",),
    "505": ("Nicarágua",),
    "506": ("Costa Rica",),
    "507": ("Panamá",),
    "508": ("São Pedro e Miquelão",),
    "509": ("Haiti",),
    "590": (
        "Guadalupe",
        "São Bartolomeu",
        "São Martinho",
    ),
    "591": ("Bolívia",),
    "592": ("Guiana",),
    "593": ("Equador",),
    "594": ("Guiana Francesa",),
    "595": ("Paraguai",),
    "596": ("Martinica",),
    "597": ("Suriname",),
    "598": ("Uruguai",),
    "599": (
        "Curaçao",
        "Países Baixos Caribenhos",
    ),
    "670": ("Timor-Leste",),
    "672": ("Ilha Norfolk",),
    "673": ("Brunei",),
    "674": ("Nauru",),
    "675": ("Papua-Nova Guiné",),
    "676": ("Tonga",),
    "677": ("Ilhas Salomão",),
    "678": ("Vanuatu",),
    "679": ("Fiji",),
    "680": ("Palau",),
    "681": ("Wallis e Futuna",),
    "682": ("Ilhas Cook",),
    "683": ("Niue",),
    "685": ("Samoa",),
    "686": ("Quiribati",),
    "687": ("Nova Caledônia",),
    "688": ("Tuvalu",),
    "689": ("Polinésia Francesa",),
    "690": ("Tokelau",),
    "691": ("Micronésia",),
    "692": ("Ilhas Marshall",),
    "850": ("Coreia do Norte",),
    "852": ("Hong Kong, RAE da China",),
    "853": ("Macau, RAE da China",),
    "855": ("Camboja",),
    "856": ("Laos",),
    "880": ("Bangladesh",),
    "886": ("Taiwan",),
    "960": ("Maldivas",),
    "961": ("Líbano",),
    "962": ("Jordânia",),
    "963": ("Síria",),
    "964": ("Iraque",),
    "965": ("Kuwait",),
    "966": ("Arábia Saudita",),
    "967": ("Iêmen",),
    "968": ("Omã",),
    "970": ("Territórios palestinos",),
    "971": ("Emirados Árabes Unidos",),
    "972": ("Israel",),
    "973": ("Barein",),
    "974": ("Catar",),
    "975": ("Butão",),
    "976": ("Mongólia",),
    "977": ("Nepal",),
    "992": ("Tadjiquistão",),
    "993": ("Turcomenistão",),
    "994": ("Azerbaijão",),
    "995": ("Geórgia",),
    "996": ("Quirguistão",),
    "998": ("Uzbequistão",),
}


def validate(value: str) -> str:
    """Confere se o código é um DDI de país e diz o motivo se não for.

    Faz as mesmas checagens de :func:`is_valid`, mas em vez de ``False``
    lança uma exceção que explica o problema. As mensagens nunca repetem o
    valor recebido.

    Args:
        value: Código de país, de 1 a 3 dígitos, por exemplo ``"55"``. Sem o
            ``+`` e sem o prefixo de saída (``00``): a entrada é estrita
            (ADR 0008).

    Returns:
        Os dígitos do código.

    Raises:
        TypeError: Se ``value`` não for ``str``.
        InvalidFormat: Se tiver caracteres não permitidos, mais de 64
            caracteres ou não for o código de um país ou território.
        InvalidLength: Se não tiver de 1 a 3 dígitos.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso. O tamanho da entrada
        é limitado a ``MAX_INPUT_LENGTH`` (64) antes de qualquer varredura, e
        a busca na tabela (dicionário de 206 entradas) é O(1).

    Examples:
        >>> validate("55")
        '55'
        >>> validate("800")
        Traceback (most recent call last):
            ...
        pybrdocs.exceptions.InvalidFormat: DDI inválido: não é código de um país.
    """
    digits = only_digits(check_input(value, "DDI"))
    if not 1 <= len(digits) <= _MAX_LENGTH:
        raise InvalidLength(
            f"DDI deve ter de 1 a {_MAX_LENGTH} dígitos, "
            f"mas a entrada tem {len(digits)}."
        )
    if digits not in _COUNTRIES_BY_CODE:
        raise InvalidFormat("DDI inválido: não é código de um país.")
    return digits


def is_valid(value: object) -> bool:
    """Diz se o código é o DDI de um país ou território.

    Nunca lança exceção: qualquer entrada inválida, inclusive de outro tipo,
    retorna ``False``.

    Args:
        value: Código de país, por exemplo ``"55"``, sem o ``+``.

    Returns:
        ``True`` se a entrada é um dos 206 códigos de país da tabela.

    Note:
        Complexidade: tempo e espaço O(1) no pior caso. O tamanho da entrada
        é limitado a ``MAX_INPUT_LENGTH`` (64) antes de qualquer varredura, e
        a busca na tabela é O(1).

    Examples:
        >>> is_valid("1")
        True
        >>> is_valid("+55")
        False
        >>> is_valid("800")
        False
    """
    if not isinstance(value, str) or not is_well_formed(value):
        return False
    return only_digits(value) in _COUNTRIES_BY_CODE


def countries(value: str) -> tuple[str, ...]:
    """Diz a que países e territórios o DDI pertence.

    Args:
        value: Código de país, por exemplo ``"55"``, sem o ``+``.

    Returns:
        Os nomes em português (Unicode CLDR). O primeiro é o país principal
        do código; os demais, se houver, vêm em ordem alfabética.

    Raises:
        TypeError: Se ``value`` não for ``str``.
        ValueError: Se não for o código de um país, pelos mesmos motivos de
            :func:`validate` (é uma subclasse:
            :class:`~pybrdocs.exceptions.InvalidLength` ou
            :class:`~pybrdocs.exceptions.InvalidFormat`).

    Note:
        Complexidade: tempo e espaço O(1) no pior caso, como em
        :func:`validate`.

    Examples:
        >>> countries("351")
        ('Portugal',)
        >>> countries("44")
        ('Reino Unido', 'Guernsey', 'Ilha de Man', 'Jersey')
    """
    return _COUNTRIES_BY_CODE[validate(value)]
