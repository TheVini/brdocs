"""Linha de comando do pybrdocs (ADR 0025).

Uso: ``pybrdocs <documento> <comando> [valores...]`` ou
``python -m pybrdocs ...``. Só este contrato (comandos, opções e códigos de
saída) é público; as funções deste módulo são internas.

Códigos de saída: 0 tudo certo, 1 algum valor inválido, 2 uso incorreto.

Idioma (ADR 0026): português por padrão; ``--lang pt|en`` ou a variável
``PYBRDOCS_LANG`` trocam a ajuda e as mensagens da própria CLI para inglês.

Inscrição estadual (ADR 0028): ``pybrdocs inscricao_estadual <comando> --uf SP``;
a UF é obrigatória só nesse documento.

Dias úteis (ADR 0029): ``pybrdocs dias_uteis <verificar|proximo|somar|contar>``,
com datas ``AAAA-MM-DD``, ``--uf`` e ``--facultativos`` opcionais. ``verificar``
sai com 1 se alguma data não for dia útil; data inválida sai com 2.

Máscara e extração (ADR 0035): ``pybrdocs mascara mascarar <valores>`` esconde
parte de CPF e CNPJ; ``pybrdocs extrair achar [texto]`` acha CPF, CNPJ e CEP num
texto (argumentos, ``--arquivo`` ou entrada padrão), com ``--json`` e
``--mascara`` opcionais. ``achar`` sai com 1 se não achar nada.

Boleto e Pix (ADR 0038): ``pybrdocs boleto interpretar [--referencia DATA]`` lê
banco, moeda, valor e vencimento (``--json`` opcional) e ``pybrdocs
pix_copia_e_cola validar`` confere o Pix copia e cola (até 512 caracteres).

Boleto de arrecadação (ADR 0042): ``pybrdocs boleto_arrecadacao <validar|formatar|
interpretar>``, com a linha de 48 dígitos ou o código de barras de 44;
``interpretar`` escreve segmento, identificador de valor e valor, e não pede
``--referencia`` (o vencimento não é lido).
"""

from __future__ import annotations

import argparse
import importlib
import json
import os
import random
import sys
from collections.abc import Iterator, Sequence
from datetime import date
from typing import NoReturn, Protocol, TextIO, cast

from ._utils import MAX_INPUT_LENGTH
from .exceptions import InvalidChecksum, InvalidFormat, InvalidLength, ValidationError
from .inscricao_estadual import SUPPORTED_UFS

__all__ = ["main"]

# Documentos que seguem o contrato de pybrdocs.types.Document (ADR 0025).
# A inscrição estadual (UF obrigatória) tem lista própria, em _IE (ADR 0028); os
# dados de referência ficam de fora.
_DOCUMENTS = (
    "boleto",
    "boleto_arrecadacao",
    "cep",
    "certidao",
    "cnh",
    "cnpj",
    "cns",
    "cpf",
    "pis",
    "pix_aleatoria",
    "placa",
    "renavam",
    "telefone",
    "titulo_eleitor",
)
_IE = "inscricao_estadual"
_DU = "dias_uteis"  # grupo de comandos próprio, fora de _DOCUMENTS (ADR 0029)
_MASK = "mascara"  # grupo de comandos próprio, fora de _DOCUMENTS (ADR 0035)
_FIND = "extrair"  # idem
_PIX = "pix_copia_e_cola"  # não é documento (ADR 0037); só validar (ADR 0038)
_BOLETO = "boleto"
_ARRECADACAO = "boleto_arrecadacao"  # documento comum + interpretar (ADR 0042)
_COMMANDS = ("validar", "formatar", "gerar")
_PARSE = "interpretar"  # só no boleto (ADR 0038)
_PIX_COMMANDS = ("validar",)
_DU_COMMANDS = ("verificar", "proximo", "somar", "contar")
_MASK_COMMANDS = ("mascarar",)
_FIND_COMMANDS = ("achar",)
# Apelidos em inglês (ADR 0026): valem além dos nomes em português, nunca no lugar.
_COMMAND_ALIASES = {
    "validate": "validar",
    "format": "formatar",
    "generate": "gerar",
    "check": "verificar",
    "next": "proximo",
    "add": "somar",
    "count": "contar",
    "mask": "mascarar",
    "find": "achar",
    "parse": "interpretar",
}
_LANGS = ("pt", "en")
_DEFAULT_LANG = "pt"
_LANG_ENV = "PYBRDOCS_LANG"
# Teto de "gerar --quantidade": mantém o custo limitado (ADR 0010).
_MAX_COUNT = 1000
_USAGE_ERROR = 2
# Teto de "somar --dias": o mesmo de dias_uteis.add_business_days (ADR 0023);
# tests/test_cli.py confere que os dois valores são iguais.
_MAX_BUSINESS_DAYS = 10_000

# Textos da CLI por idioma (ADR 0026). Os dois dicionários têm as mesmas chaves
# (tests/test_cli.py confere). O motivo de "inválido" vem da biblioteca, em
# português; em inglês a CLI mostra só a categoria (ver _reason).
_TEXT: dict[str, dict[str, str]] = {
    "pt": {
        "error": "erro",
        "description": (
            "Valida, formata e gera documentos brasileiros. Sem rede e sem "
            "gravar nada: os valores só passam pela biblioteca."
        ),
        "epilog": (
            "códigos de saída: 0 tudo certo; 1 algum valor inválido; 2 uso "
            "incorreto.\n"
            "exemplos:\n"
            "  pybrdocs cpf validar 158.813.998-03\n"
            "  pybrdocs cnpj formatar 12abc34501de35\n"
            "  pybrdocs cpf gerar --mascara --semente 7\n"
            "  pybrdocs inscricao_estadual validar --uf SP 110.042.490.114\n"
            "  pybrdocs dias_uteis somar --dias 5 --uf SP 2026-04-02\n"
            "  pybrdocs mascara mascarar 158.813.998-03\n"
            "  pybrdocs extrair achar --json --arquivo observacoes.txt\n"
            "  pybrdocs boleto interpretar --referencia 2026-12-18 --json <linha>\n"
            "  pybrdocs boleto_arrecadacao interpretar <linha>\n"
            "  pybrdocs pix_copia_e_cola validar '<codigo>'\n"
            "  cat cpfs.txt | pybrdocs cpf validar"
        ),
        "document_metavar": "documento",
        "document_help": (
            "um de: {documents}. inscricao_estadual exige --uf. dias_uteis é um "
            "grupo de comandos próprio: verificar, proximo, somar e contar. mascara "
            "(mascarar) e extrair (achar) também são grupos próprios. "
            "pix_copia_e_cola só tem o comando validar."
        ),
        "command_metavar": "",
        "command_help": (
            "validar (saída 1 se algum for inválido), formatar ou gerar; em "
            "dias_uteis: verificar (saída 1 se algum não for dia útil), proximo, "
            "somar ou contar; em mascara: mascarar; em extrair: achar (saída 1 se "
            "não achar nada); em boleto e boleto_arrecadacao, também interpretar."
        ),
        "values_metavar": "valores",
        "values_help": (
            "valores a processar; sem valores (ou com '-'), lê uma linha por "
            "valor da entrada padrão. Não se usa em 'gerar'."
        ),
        "quiet_help": (
            "validar, verificar e achar: não escreve nada, só o código de saída."
        ),
        "mask_help": (
            "gerar: devolve o número com máscara; achar: mostra CPF e CNPJ "
            "mascarados (ADR 0033)."
        ),
        "json_help": (
            "achar: escreve uma lista JSON (kind, value, start, end); "
            "interpretar: um objeto JSON por linha (boleto: bank, currency, "
            "amount, due_date; boleto_arrecadacao: segment, value_id, amount)."
        ),
        "reference_help": (
            "só para interpretar no boleto: data de referência AAAA-MM-DD, que "
            "escolhe o ciclo do fator de vencimento (padrão: hoje)."
        ),
        "file_help": (
            "só para achar: lê o texto deste arquivo (UTF-8; '-' é a entrada "
            "padrão). Sem texto nos argumentos nem --arquivo, lê a entrada padrão."
        ),
        "seed_help": "gerar: semente inteira, para o mesmo resultado a cada execução.",
        "count_help": "gerar: quantos números (1 a {max}; padrão 1).",
        "alnum_help": "gerar, só no cnpj: gera o formato alfanumérico.",
        "uf_help": (
            "para inscricao_estadual (obrigatória nele) e dias_uteis (opcional, "
            "para somar os feriados da UF): sigla da UF, em maiúsculas ou "
            "minúsculas. Em algumas UFs (como RJ e DF) a regra da inscrição "
            "estadual tem lacunas na fonte oficial; veja a página dela no site."
        ),
        "days_help": (
            "só para somar, em dias_uteis: dias úteis a andar (negativo anda "
            "para trás; -10000 a 10000)."
        ),
        "optional_help": (
            "só para dias_uteis: trata Carnaval (segunda e terça) e Corpus "
            "Christi como dias não úteis."
        ),
        "lang_help": (
            "idioma da ajuda e das mensagens: pt ou en (padrão: pt, ou a "
            "variável PYBRDOCS_LANG)."
        ),
        "help_help": "mostra esta ajuda e sai.",
        "no_generate": "{name} não gera números.",
        "alnum_only": "--alfanumerico só vale para o cnpj.",
        "count_range": "--quantidade deve estar entre 1 e {max}.",
        "generate_no_values": "'gerar' não recebe valores.",
        "generate_only": (
            "--mascara, --semente, --quantidade e --alfanumerico só valem em 'gerar' "
            "(e --mascara, também em 'achar')."
        ),
        "quiet_only": "--silencioso só vale em 'validar', 'verificar' e 'achar'.",
        "mask_commands": "mascara usa só o comando mascarar.",
        "find_commands": "extrair usa só o comando achar.",
        "find_only": "--arquivo só vale em 'achar'.",
        "json_only": "--json só vale em 'achar' e 'interpretar'.",
        "reference_only": "--referencia só vale em 'interpretar' do boleto.",
        "pix_commands": "pix_copia_e_cola usa só o comando validar.",
        "find_source": "use o texto nos argumentos ou --arquivo, não os dois.",
        "text_too_long": "texto longo demais: no máximo {max} caracteres.",
        "file_error": "não foi possível ler o arquivo.",
        "uf_required": "inscricao_estadual exige --uf (sigla da UF).",
        "uf_only": "--uf só vale em inscricao_estadual e dias_uteis.",
        "du_commands": "dias_uteis usa os comandos verificar, proximo, somar e contar.",
        "doc_commands": "{name} usa os comandos validar, formatar e gerar.",
        "days_required": "'somar' exige --dias.",
        "days_only": "--dias só vale em 'somar'.",
        "days_range": "--dias deve estar entre -{max} e {max}.",
        "optional_only": "--facultativos só vale em dias_uteis.",
        "count_two": "'contar' recebe exatamente duas datas: início e fim.",
        "business_day": "dia útil",
        "not_business_day": "não é dia útil",
        "bad_date": "data inválida; use AAAA-MM-DD.",
        "year_range": "ano fora do intervalo suportado ({first} a {last}).",
        "result_range": "resultado fora do intervalo de anos suportado.",
        "end_before_start": "o fim não pode ser antes do início.",
        "uf_unknown": "UF sem regra suportada; as UFs suportadas são {ufs}.",
        "valid": "válido",
        "invalid": "inválido: {reason}",
        "bad_value": "valor {number}: {reason}",
    },
    "en": {
        "error": "error",
        "description": (
            "Validates, formats and generates Brazilian documents. No network "
            "and nothing is stored: values only pass through the library."
        ),
        "epilog": (
            "exit codes: 0 all good; 1 some value invalid; 2 incorrect usage.\n"
            "The commands also have Portuguese names: validar, formatar, gerar.\n"
            "examples:\n"
            "  pybrdocs --lang en cpf validate 158.813.998-03\n"
            "  pybrdocs --lang en cnpj format 12abc34501de35\n"
            "  pybrdocs --lang en cpf generate --mask --seed 7\n"
            "  pybrdocs --lang en inscricao_estadual validate --uf SP 110.042.490.114\n"
            "  pybrdocs --lang en dias_uteis add --days 5 --uf SP 2026-04-02\n"
            "  pybrdocs --lang en mascara mask 158.813.998-03\n"
            "  pybrdocs --lang en extrair find --json --file notes.txt\n"
            "  pybrdocs --lang en boleto parse --reference 2026-12-18 --json <line>\n"
            "  pybrdocs --lang en boleto_arrecadacao parse <line>\n"
            "  pybrdocs --lang en pix_copia_e_cola validate '<code>'\n"
            "  cat cpfs.txt | PYBRDOCS_LANG=en pybrdocs cpf validate"
        ),
        "document_metavar": "document",
        "document_help": (
            "one of: {documents}. inscricao_estadual requires --uf. dias_uteis "
            "(business days) is a command group of its own: check, next, add "
            "and count. mascara (mask: hides part of a CPF or CNPJ) and extrair "
            "(find: finds documents in free text) are groups of their own. "
            "pix_copia_e_cola (Pix copy and paste) only has the command validate."
        ),
        "command_metavar": "command",
        "command_help": (
            "validate (exit 1 if any is invalid), format or generate; in "
            "dias_uteis: check (exit 1 if any is not a business day), next, add "
            "or count. Also the Portuguese names (validar, formatar, gerar, "
            "verificar, proximo, somar, contar, mascarar, achar); in mascara: "
            "mask; in extrair: find (exit 1 if nothing is found); in boleto, also "
            "parse (Portuguese: interpretar)."
        ),
        "values_metavar": "values",
        "values_help": (
            "values to process; with no values (or '-'), reads one value per "
            "line from standard input. Not used with 'generate'."
        ),
        "quiet_help": "validate, check and find: print nothing, only the exit code.",
        "mask_help": (
            "generate: return the number with its mask; find: show CPF and "
            "CNPJ masked (ADR 0033)."
        ),
        "json_help": (
            "find: print a JSON list (kind, value, start, end); parse: one JSON "
            "object per line (bank, currency, amount, due_date)."
        ),
        "reference_help": (
            "parse in boleto only: reference date YYYY-MM-DD, which picks the cycle "
            "of the due-date factor (default: today)."
        ),
        "file_help": (
            "find only: read the text from this file (UTF-8; '-' is standard "
            "input). With no text in the arguments and no --file, reads "
            "standard input."
        ),
        "seed_help": "generate: integer seed, for the same result on every run.",
        "count_help": "generate: how many numbers (1 to {max}; default 1).",
        "alnum_help": "generate, cnpj only: generate the alphanumeric format.",
        "uf_help": (
            "for inscricao_estadual (required there) and dias_uteis (optional, "
            "adds the state's holidays): state code, in upper or lower case. For "
            "some states (such as RJ and DF) the inscrição estadual rule has gaps "
            "in the official source; see its page on the site."
        ),
        "days_help": (
            "only for add, in dias_uteis: business days to walk (negative goes "
            "back; -10000 to 10000)."
        ),
        "optional_help": (
            "only for dias_uteis: treats Carnival (Monday and Tuesday) and "
            "Corpus Christi as non-business days."
        ),
        "lang_help": (
            "language of help and messages: pt or en (default: pt, or the "
            "PYBRDOCS_LANG variable)."
        ),
        "help_help": "show this help and exit.",
        "no_generate": "{name} does not generate numbers.",
        "alnum_only": "--alphanumeric only applies to cnpj.",
        "count_range": "--count must be between 1 and {max}.",
        "generate_no_values": "'generate' takes no values.",
        "generate_only": (
            "--mask, --seed, --count and --alphanumeric only apply to 'generate' "
            "(and --mask, also to 'find')."
        ),
        "quiet_only": "--quiet only applies to 'validate', 'check' and 'find'.",
        "mask_commands": "mascara uses only the command mask.",
        "find_commands": "extrair uses only the command find.",
        "find_only": "--file only applies to 'find'.",
        "json_only": "--json only applies to 'find' and 'parse'.",
        "reference_only": "--reference only applies to 'parse' of boleto.",
        "pix_commands": "pix_copia_e_cola uses only the command validate.",
        "find_source": "use the text in the arguments or --file, not both.",
        "text_too_long": "text too long: at most {max} characters.",
        "file_error": "could not read the file.",
        "uf_required": "inscricao_estadual requires --uf (state code).",
        "uf_only": "--uf only applies to inscricao_estadual and dias_uteis.",
        "du_commands": "dias_uteis uses the commands check, next, add and count.",
        "doc_commands": "{name} uses the commands validate, format and generate.",
        "days_required": "'add' requires --days.",
        "days_only": "--days only applies to 'add'.",
        "days_range": "--days must be between -{max} and {max}.",
        "optional_only": "--optional-days only applies to dias_uteis.",
        "count_two": "'count' takes exactly two dates: start and end.",
        "business_day": "business day",
        "not_business_day": "not a business day",
        "bad_date": "invalid date; use YYYY-MM-DD.",
        "year_range": "year outside the supported range ({first} to {last}).",
        "result_range": "result outside the supported range of years.",
        "end_before_start": "the end cannot be before the start.",
        "uf_unknown": "state without a supported rule; supported states are {ufs}.",
        "valid": "valid",
        "invalid": "invalid: {reason}",
        "bad_value": "value {number}: {reason}",
    },
}
# Categoria do motivo em inglês, pelo tipo da exceção (ADR 0026).
_EN_REASONS: tuple[tuple[type[ValidationError], str], ...] = (
    (InvalidLength, "wrong length"),
    (InvalidChecksum, "wrong check digit"),
    (InvalidFormat, "invalid format"),
)
_BAD_LANG = (
    "--lang e PYBRDOCS_LANG aceitam pt ou en / --lang and PYBRDOCS_LANG accept pt or en"
)


class _Module(Protocol):
    """Forma mínima dos módulos de documento usada pela CLI."""

    def validate(self, value: str, **options: str) -> str: ...

    def format(self, value: str, **options: str) -> str: ...


class _Parser(argparse.ArgumentParser):
    """``ArgumentParser`` com a mensagem de erro no idioma escolhido e saída 2."""

    lang: str = _DEFAULT_LANG  # definido por _build_parser

    def error(self, message: str) -> NoReturn:
        """Escreve o erro de uso no stderr e sai com código 2.

        Note:
            Tempo e espaço O(1) além do tamanho da mensagem.
        """
        self.print_usage(sys.stderr)
        label = _TEXT[self.lang]["error"]
        self.exit(_USAGE_ERROR, f"{self.prog}: {label}: {message}\n")


def _command(text: str) -> str:
    """Converte um comando (ou apelido em inglês) para o nome canônico.

    Note:
        Tempo e espaço O(1).

    Examples:
        >>> _command("Validate")
        'validar'
        >>> _command("gerar")
        'gerar'
    """
    lowered = text.lower()
    return _COMMAND_ALIASES.get(lowered, lowered)


def _resolve_lang(argv: Sequence[str] | None) -> str:
    """Decide o idioma: ``--lang`` vence ``PYBRDOCS_LANG``, que vence o padrão.

    Nunca olha o idioma do sistema (ADR 0026): a saída de quem já usa não muda.
    Valor desconhecido encerra com código 2.

    Note:
        Tempo O(a) e espaço O(1), a = número de argumentos.
    """
    pre = _Parser(prog="pybrdocs", add_help=False, allow_abbrev=False)
    pre.add_argument("--lang")
    given, _ = pre.parse_known_args(argv)
    chosen: str | None = given.lang
    if chosen is None:
        chosen = os.environ.get(_LANG_ENV) or _DEFAULT_LANG
    chosen = chosen.strip().lower()
    if chosen not in _LANGS:
        pre.error(_BAD_LANG)
    return chosen


def _reason(error: ValidationError, lang: str) -> str:
    """Motivo da invalidez no idioma escolhido.

    Em português é a mensagem da biblioteca; em inglês, a categoria pelo tipo
    da exceção. Nunca repete o valor recebido (ADR 0006).

    Note:
        Tempo e espaço O(1).

    Examples:
        >>> from pybrdocs.exceptions import InvalidLength
        >>> _reason(InvalidLength("CPF deve ter 11 dígitos."), "en")
        'wrong length'
    """
    if lang == "pt":
        return str(error)
    for kind, text in _EN_REASONS:
        if isinstance(error, kind):
            return text
    return "invalid"


def _build_parser(lang: str) -> _Parser:
    """Monta o parser de argumentos no idioma ``lang``.

    Note:
        Tempo e espaço O(1): número fixo de argumentos.
    """
    text = _TEXT[lang]
    parser = _Parser(
        prog="pybrdocs",
        add_help=False,
        description=text["description"],
        epilog=text["epilog"],
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.lang = lang
    parser.add_argument(
        "documento",
        type=lambda value: value.lower().replace("-", "_"),
        choices=(*_DOCUMENTS, _IE, _DU, _MASK, _FIND, _PIX),
        metavar=text["document_metavar"],
        help=text["document_help"].format(
            documents=", ".join((*_DOCUMENTS, _IE, _DU, _MASK, _FIND, _PIX))
        ),
    )
    parser.add_argument(
        "comando",
        type=_command,
        choices=(*_COMMANDS, _PARSE, *_DU_COMMANDS, *_MASK_COMMANDS, *_FIND_COMMANDS),
        metavar=text["command_metavar"] or None,
        help=text["command_help"],
    )
    parser.add_argument(
        "valores",
        nargs="*",
        metavar=text["values_metavar"],
        help=text["values_help"],
    )
    parser.add_argument(
        "-q",
        "--silencioso",
        "--quiet",
        action="store_true",
        help=text["quiet_help"],
    )
    parser.add_argument(
        "--mascara", "--mask", action="store_true", help=text["mask_help"]
    )
    parser.add_argument("--semente", "--seed", type=int, help=text["seed_help"])
    parser.add_argument(
        "-n",
        "--quantidade",
        "--count",
        type=int,
        default=1,
        help=text["count_help"].format(max=_MAX_COUNT),
    )
    parser.add_argument(
        "--alfanumerico",
        "--alphanumeric",
        action="store_true",
        help=text["alnum_help"],
    )
    parser.add_argument("--json", action="store_true", help=text["json_help"])
    parser.add_argument("--arquivo", "--file", metavar="ARQ", help=text["file_help"])
    parser.add_argument(
        "--referencia",
        "--reference",
        metavar="DATA",
        help=text["reference_help"],
    )
    parser.add_argument("--uf", "--state", metavar="UF", help=text["uf_help"])
    parser.add_argument("--dias", "--days", type=int, help=text["days_help"])
    parser.add_argument(
        "--facultativos",
        "--optional-days",
        action="store_true",
        help=text["optional_help"],
    )
    parser.add_argument("--lang", metavar="{pt,en}", help=text["lang_help"])
    parser.add_argument("-h", "--help", action="help", help=text["help_help"])
    return parser


def _read_lines(stream: TextIO, max_length: int = MAX_INPUT_LENGTH) -> Iterator[str]:
    """Lê o ``stream`` linha a linha, sem guardar linhas gigantes.

    Linha mais longa que ``max_length`` (64, ou 512 no Pix copia e cola) vira
    uma entrada longa demais (que a validação recusa) e o resto dela é
    descartado (ADR 0008 e 0038).

    Note:
        Tempo O(t) e espaço O(1), com t = tamanho total lido; cada pedaço
        tem no máximo ``max_length + 3`` caracteres.
    """
    limit = max_length + 3  # o limite + "\r\n" + 1 para detectar o excesso
    while True:
        chunk = stream.readline(limit)
        if not chunk:
            return
        if len(chunk) == limit and not chunk.endswith("\n"):
            while True:  # descarta o resto da linha longa
                rest = stream.readline(limit)
                if not rest or rest.endswith("\n"):
                    break
            yield "x" * (max_length + 1)
        else:
            yield chunk.rstrip("\r\n")


def _inputs(values: Sequence[str], max_length: int = MAX_INPUT_LENGTH) -> Iterator[str]:
    """Devolve os valores dos argumentos, ou as linhas da entrada padrão.

    Note:
        Tempo O(t) e espaço O(1) além dos argumentos; ver ``_read_lines``.
    """
    if not values or list(values) == ["-"]:
        return _read_lines(sys.stdin, max_length)
    return iter(values)


def _validate_all(
    module: _Module,
    values: Sequence[str],
    *,
    quiet: bool,
    lang: str,
    options: dict[str, str],
    max_length: int = MAX_INPUT_LENGTH,
) -> int:
    """Valida cada valor; escreve "válido" ou "inválido: motivo" por linha.

    O valor nunca é repetido na saída (ADR 0006 e 0025).

    Note:
        Tempo O(k) e espaço O(1), k = quantidade de valores; cada validação
        é O(1) (ADR 0008).
    """
    text = _TEXT[lang]
    status = 0
    for value in _inputs(values, max_length):
        try:
            module.validate(value, **options)
        except ValidationError as erro:
            status = 1
            if not quiet:
                print(text["invalid"].format(reason=_reason(erro, lang)))
        else:
            if not quiet:
                print(text["valid"])
    return status


def _format_all(
    module: _Module, values: Sequence[str], *, lang: str, options: dict[str, str]
) -> int:
    """Formata cada valor; os inválidos vão para o stderr como "valor N: motivo".

    Note:
        Tempo O(k) e espaço O(1), k = quantidade de valores.
    """
    text = _TEXT[lang]
    status = 0
    for number, value in enumerate(_inputs(values), start=1):
        try:
            print(module.format(value, **options))
        except ValidationError as erro:
            status = 1
            message = text["bad_value"].format(
                number=number, reason=_reason(erro, lang)
            )
            print(message, file=sys.stderr)
    return status


def _generate(
    parser: _Parser, name: str, args: argparse.Namespace, options: dict[str, str]
) -> int:
    """Gera ``--quantidade`` números válidos, um por linha.

    Note:
        Tempo O(q) esperado e espaço O(1), q = ``--quantidade`` (até 1000);
        cada ``generate`` é O(1) esperado.
    """
    text = _TEXT[parser.lang]
    module = importlib.import_module(f"pybrdocs.{name}")
    if not hasattr(module, "generate"):
        parser.error(text["no_generate"].format(name=name))
    if args.alfanumerico and name != "cnpj":
        parser.error(text["alnum_only"])
    if not 1 <= args.quantidade <= _MAX_COUNT:
        parser.error(text["count_range"].format(max=_MAX_COUNT))
    # Semente só para dados de teste reproduzíveis, nunca para segurança.
    rng = random.Random(args.semente) if args.semente is not None else None  # noqa: S311
    extra: dict[str, bool] = {"alphanumeric": True} if args.alfanumerico else {}
    for _ in range(args.quantidade):
        print(module.generate(masked=args.mascara, rng=rng, **extra, **options))
    return 0


def _uf_options(parser: _Parser, name: str, given: str | None) -> dict[str, str]:
    """Confere ``--uf``: obrigatória na IE, opcional em dias_uteis, proibida nos outros.

    Devolve os argumentos por nome para a biblioteca (``{"uf": "SP"}`` ou
    ``{}``). A UF desconhecida encerra com código 2, sem repetir o que foi
    digitado (ADR 0006, 0028 e 0029). Nos dias úteis valem as UFs com feriados
    estaduais modelados (``pybrdocs.feriados.SUPPORTED_UFS``).

    Note:
        Tempo O(u) e espaço O(1), u = 27 UFs (``SUPPORTED_UFS``), fixo.
    """
    text = _TEXT[parser.lang]
    if name not in {_IE, _DU}:
        if given is not None:
            parser.error(text["uf_only"])
        return {}
    if given is None:
        if name == _IE:
            parser.error(text["uf_required"])
        return {}
    supported = SUPPORTED_UFS
    if name == _DU:
        from .feriados import SUPPORTED_UFS as holiday_ufs

        supported = holiday_ufs  # só as UFs com feriados estaduais modelados
    code = given.strip().upper()
    if code not in supported:
        parser.error(text["uf_unknown"].format(ufs=", ".join(supported)))
    return {"uf": code}


class _DateError(Exception):
    """Data de entrada recusada; ``key`` é a chave do texto em ``_TEXT``."""

    def __init__(self, key: str) -> None:
        super().__init__(key)
        self.key = key


def _parse_date(value: str, *, holiday_years: bool = True) -> date:
    """Lê uma data estrita ``AAAA-MM-DD`` (só dígitos ASCII e dois hífens).

    Não usa ``date.fromisoformat``, que aceita outras formas conforme a versão
    do Python. Os anos aceitos são os de ``pybrdocs.feriados`` (2003 a 9999),
    ou todos os de 1 a 9999 com ``holiday_years=False`` (a data de referência
    do boleto, ADR 0038).

    Note:
        Tempo e espaço O(1): a entrada tem 10 caracteres ou é recusada na hora.

    Examples:
        >>> _parse_date("2026-04-03")
        datetime.date(2026, 4, 3)
    """
    from .feriados import FIRST_YEAR, LAST_YEAR

    digits = value[:4] + value[5:7] + value[8:]
    if not (
        len(value) == 10
        and value[4] == "-"
        and value[7] == "-"
        and digits.isascii()
        and digits.isdigit()
    ):
        raise _DateError("bad_date")
    year = int(value[:4])
    if holiday_years and not FIRST_YEAR <= year <= LAST_YEAR:
        raise _DateError("year_range")
    try:
        return date(year, int(value[5:7]), int(value[8:]))
    except ValueError:  # mês ou dia que não existe (31 de abril, 30 de fevereiro)
        raise _DateError("bad_date") from None


def _date_problem(key: str, lang: str) -> str:
    """Motivo (sem o valor recebido) de uma data recusada, no idioma ``lang``.

    Note:
        Tempo e espaço O(1).
    """
    from .feriados import FIRST_YEAR, LAST_YEAR

    return _TEXT[lang][key].format(first=FIRST_YEAR, last=LAST_YEAR)


def _dias_one(
    command: str, value: str, days: int, uf: str | None, optional: bool
) -> tuple[str, int]:
    """Roda ``verificar``, ``proximo`` ou ``somar`` numa data.

    Devolve a linha de saída (chave de ``_TEXT`` para ``verificar``) e o código.

    Note:
        Tempo O(1) em ``verificar`` e ``proximo``; O(d) em ``somar``, com
        d = ``--dias`` (no máximo 10.000, ADR 0023). Espaço O(1).
    """
    from . import dias_uteis

    day = _parse_date(value)
    if command == "verificar":
        useful = dias_uteis.is_business_day(day, uf=uf, optional_days=optional)
        return ("business_day", 0) if useful else ("not_business_day", 1)
    steps = 1 if command == "proximo" else days
    result = dias_uteis.add_business_days(day, steps, uf=uf, optional_days=optional)
    return result.isoformat(), 0


def _dias_all(
    command: str,
    values: Sequence[str],
    *,
    days: int,
    uf: str | None,
    optional: bool,
    quiet: bool,
    lang: str,
) -> int:
    """Roda um comando de ``dias_uteis`` em cada valor (ou em início e fim).

    Códigos: 0 tudo certo; 1 alguma data não é dia útil (só ``verificar``);
    2 data inválida ou resultado fora dos anos suportados (erro no stderr como
    "valor N: motivo", sem repetir o valor; ADR 0006 e 0029).

    Note:
        Tempo O(k) e espaço O(1) para k datas; cada uma custa o que diz
        ``_dias_one``. ``contar`` é O(y), y = anos do intervalo (até 7.997).
    """
    from . import dias_uteis

    text = _TEXT[lang]
    status = 0
    if command == "contar":
        dates: list[date] = []
        for number, value in enumerate(values, start=1):
            try:
                dates.append(_parse_date(value))
            except _DateError as erro:
                reason = _date_problem(erro.key, lang)
                message = text["bad_value"].format(number=number, reason=reason)
                print(message, file=sys.stderr)
                return _USAGE_ERROR
        start, end = dates
        if end < start:
            print(text["end_before_start"], file=sys.stderr)
            return _USAGE_ERROR
        print(dias_uteis.count_business_days(start, end, uf=uf, optional_days=optional))
        return 0
    for number, value in enumerate(_inputs(values), start=1):
        try:
            line, code = _dias_one(command, value, days, uf, optional)
        except _DateError as erro:
            reason = _date_problem(erro.key, lang)
        except ValueError:  # só sobra o resultado fora de 2003 a 9999
            reason = text["result_range"]
        else:
            if not quiet:
                print(text.get(line, line))
            status = max(status, code)
            continue
        print(text["bad_value"].format(number=number, reason=reason), file=sys.stderr)
        status = _USAGE_ERROR
    return status


def _run_dias(
    parser: _Parser, command: str, args: argparse.Namespace, options: dict[str, str]
) -> int:
    """Confere o que é próprio dos dias úteis e roda o comando (ADR 0029).

    Note:
        Tempo e espaço como ``_dias_all``.
    """
    text = _TEXT[parser.lang]
    days = 0
    if command == "somar":
        if args.dias is None:
            parser.error(text["days_required"])
        if abs(args.dias) > _MAX_BUSINESS_DAYS:
            parser.error(text["days_range"].format(max=_MAX_BUSINESS_DAYS))
        days = args.dias
    if command == "contar" and len(args.valores) != 2:
        parser.error(text["count_two"])
    return _dias_all(
        command,
        args.valores,
        days=days,
        uf=options.get("uf"),
        optional=args.facultativos,
        quiet=args.silencioso,
        lang=parser.lang,
    )


def _mask_all(values: Sequence[str], *, lang: str) -> int:
    """Mascara cada valor (CPF ou CNPJ) com ``mascara.mask`` (ADR 0035).

    A saída é o número mascarado, um por linha. Valor recusado vai para o
    stderr como "valor N: motivo", sem repetir o valor (ADR 0006), e o código
    de saída é 1.

    Note:
        Tempo O(k) e espaço O(1), k = quantidade de valores; cada ``mask`` é
        O(1) (ADR 0008).
    """
    from . import mascara

    text = _TEXT[lang]
    status = 0
    for number, value in enumerate(_inputs(values), start=1):
        try:
            print(mascara.mask(value))
        except ValidationError as erro:
            status = 1
            message = text["bad_value"].format(
                number=number, reason=_reason(erro, lang)
            )
            print(message, file=sys.stderr)
    return status


def _read_text(values: Sequence[str], path: str | None) -> str:
    """Lê o texto de ``extrair achar``: argumentos, ``--arquivo`` ou stdin.

    Lê no máximo ``MAX_TEXT_LENGTH + 1`` caracteres, o bastante para o
    ``find`` recusar o excesso sem guardar um arquivo gigante na memória.
    Os argumentos são juntados por um espaço, como a frase digitada no shell.

    Raises:
        OSError: Se o arquivo não puder ser lido.

    Note:
        Tempo O(t) e espaço O(t), t = ``MAX_TEXT_LENGTH`` + 1 no máximo
        (1.000.001); a leitura para aí.
    """
    from .extrair import MAX_TEXT_LENGTH

    limit = MAX_TEXT_LENGTH + 1
    if path is not None and path != "-":
        with open(path, encoding="utf-8", errors="replace") as handle:
            return handle.read(limit)
    if path is None and values and list(values) != ["-"]:
        return " ".join(values)[:limit]
    return sys.stdin.read(limit)


def _find_all(args: argparse.Namespace, *, lang: str) -> int:
    """Acha CPF, CNPJ e CEP num texto com ``extrair.find`` (ADR 0035).

    Saída: uma linha por achado, ``tipo<TAB>valor<TAB>início<TAB>fim``, ou uma
    lista JSON com ``--json``. Com ``--mascara``, CPF e CNPJ saem mascarados
    (``mascara.mask``); o CEP não é mascarado. Códigos: 0 achou algo, 1 não
    achou nada (como o ``grep``), 2 texto longo demais ou arquivo ilegível. As
    mensagens de erro nunca repetem o texto nem o nome do arquivo (ADR 0006).

    Note:
        Tempo O(n) e espaço O(m), n = tamanho do texto (no máximo
        ``MAX_TEXT_LENGTH``) e m = achados; mascarar cada um é O(1).
    """
    from . import extrair, mascara

    text = _TEXT[lang]
    try:
        content = _read_text(args.valores, args.arquivo)
    except OSError:
        print(text["file_error"], file=sys.stderr)
        return _USAGE_ERROR
    try:
        found = extrair.find(content)
    except InvalidLength:
        message = text["text_too_long"].format(max=extrair.MAX_TEXT_LENGTH)
        print(message, file=sys.stderr)
        return _USAGE_ERROR
    if not args.silencioso:
        rows = [
            (
                m.kind,
                mascara.mask(m.value) if args.mascara and m.kind != "cep" else m.value,
                m.start,
                m.end,
            )
            for m in found
        ]
        if args.json:
            keys = ("kind", "value", "start", "end")
            print(
                json.dumps(
                    [dict(zip(keys, row, strict=True)) for row in rows],
                    ensure_ascii=False,
                )
            )
        else:
            for row in rows:
                print("\t".join(str(item) for item in row))
    return 0 if found else 1


def _parse_boleto(parser: _Parser, args: argparse.Namespace) -> int:
    """Lê cada boleto: cobrança (ADR 0038) ou arrecadação (ADR 0042).

    Boleto de cobrança: uma linha por boleto, ``banco<TAB>moeda<TAB>valor<TAB>
    vencimento`` (valor como ``160.00`` e vencimento ``AAAA-MM-DD``; campo vazio
    se o boleto não traz o dado), ou um objeto JSON por linha com ``--json``
    (``bank``, ``currency``, ``amount`` em texto, ``due_date``; ``null`` se não
    houver). ``--referencia`` escolhe o ciclo do fator de vencimento; sem ela
    vale a data de hoje, lida aqui na borda (a biblioteca não lê o relógio, ADR
    0036).

    Boleto de arrecadação: ``segmento<TAB>identificador<TAB>valor`` ou JSON com
    ``segment``, ``value_id`` e ``amount`` (``null`` se não houver valor em
    reais); não há vencimento nem referência.

    Boleto recusado vai para o stderr como "valor N: motivo", sem repetir o
    valor (ADR 0006), e a saída é 1.

    Note:
        Tempo O(k) e espaço O(1), k = quantidade de valores; cada ``parse`` é
        O(1) (ADR 0008, 0036 e 0039).
    """
    from . import boleto, boleto_arrecadacao

    lang = parser.lang
    text = _TEXT[lang]
    collection = args.documento == _ARRECADACAO
    reference = date.today()
    if args.referencia is not None:
        try:
            reference = _parse_date(args.referencia, holiday_years=False)
        except _DateError as erro:
            parser.error(_date_problem(erro.key, lang))
    status = 0
    for number, value in enumerate(_inputs(args.valores), start=1):
        row: dict[str, str | None]
        try:
            if collection:
                found = boleto_arrecadacao.parse(value)
                amount = None if found.amount is None else str(found.amount)
                row = {
                    "segment": found.segment,
                    "value_id": found.value_id,
                    "amount": amount,
                }
            else:
                info = boleto.parse(value, reference=reference)
                amount = None if info.amount is None else str(info.amount)
                due = None if info.due_date is None else info.due_date.isoformat()
                row = {
                    "bank": info.bank,
                    "currency": info.currency,
                    "amount": amount,
                    "due_date": due,
                }
        except ValidationError as erro:
            status = 1
            message = text["bad_value"].format(
                number=number, reason=_reason(erro, lang)
            )
            print(message, file=sys.stderr)
            continue
        if args.json:
            print(json.dumps(row, ensure_ascii=False))
        else:
            print("\t".join(item or "" for item in row.values()))
    return status


def main(argv: Sequence[str] | None = None) -> int:
    """Executa a linha de comando e devolve o código de saída.

    Args:
        argv: Argumentos sem o nome do programa; ``None`` usa ``sys.argv``.
            ``--lang pt|en`` ou ``PYBRDOCS_LANG`` escolhem o idioma (padrão pt).

    Returns:
        0 se deu tudo certo, 1 se algum valor era inválido, 2 no uso
        incorreto (o ``argparse`` encerra o processo com 2 sozinho).

    Note:
        Tempo O(k) e espaço O(1), k = quantidade de valores (ou de linhas da
        entrada padrão, ou ``--quantidade``, no máximo 1000).

    Examples:
        >>> main(["cpf", "validar", "158.813.998-03"])
        válido
        0
        >>> main(["--lang", "en", "cpf", "validate", "158.813.998-03"])
        valid
        0
    """
    lang = _resolve_lang(argv)
    text = _TEXT[lang]
    parser = _build_parser(lang)
    args = parser.parse_intermixed_args(argv)
    name: str = args.documento
    command: str = args.comando
    commands, key = {
        _DU: (_DU_COMMANDS, "du_commands"),
        _MASK: (_MASK_COMMANDS, "mask_commands"),
        _FIND: (_FIND_COMMANDS, "find_commands"),
        _PIX: (_PIX_COMMANDS, "pix_commands"),
        _BOLETO: ((*_COMMANDS, _PARSE), "doc_commands"),
        _ARRECADACAO: ((*_COMMANDS, _PARSE), "doc_commands"),
    }.get(name, (_COMMANDS, "doc_commands"))
    if command not in commands:
        parser.error(text[key].format(name=name))
    if args.arquivo is not None and command != "achar":
        parser.error(text["find_only"])
    if args.json and command not in {"achar", _PARSE}:
        parser.error(text["json_only"])
    if args.referencia is not None and (command != _PARSE or name == _ARRECADACAO):
        parser.error(text["reference_only"])
    if args.arquivo is not None and args.valores:
        parser.error(text["find_source"])
    options = _uf_options(parser, name, args.uf)
    if args.facultativos and name != _DU:
        parser.error(text["optional_only"])
    if args.dias is not None and command != "somar":
        parser.error(text["days_only"])
    if command == "gerar":
        if args.valores:
            parser.error(text["generate_no_values"])
        return _generate(parser, name, args, options)
    if (
        args.quantidade != 1
        or (args.mascara and command != "achar")
        or args.semente is not None
        or args.alfanumerico
    ):
        parser.error(text["generate_only"])
    if args.silencioso and command not in {"validar", "verificar", "achar"}:
        parser.error(text["quiet_only"])
    if command == _PARSE:
        return _parse_boleto(parser, args)
    if name == _MASK:
        return _mask_all(args.valores, lang=lang)
    if name == _FIND:
        return _find_all(args, lang=lang)
    if name == _DU:
        return _run_dias(parser, command, args, options)
    module = cast(_Module, importlib.import_module(f"pybrdocs.{name}"))
    if command == "validar":
        # O Pix copia e cola tem limite próprio de entrada (ADR 0037 e 0038).
        limit = MAX_INPUT_LENGTH
        if name == _PIX:
            from .pix_copia_e_cola import MAX_PAYLOAD_LENGTH

            limit = MAX_PAYLOAD_LENGTH
        return _validate_all(
            module,
            args.valores,
            quiet=args.silencioso,
            lang=lang,
            options=options,
            max_length=limit,
        )
    return _format_all(module, args.valores, lang=lang, options=options)
