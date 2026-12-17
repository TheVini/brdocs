"""Linha de comando do pybrdocs (ADR 0025).

Uso: ``pybrdocs <documento> <comando> [valores...]`` ou
``python -m pybrdocs ...``. Só este contrato (comandos, opções e códigos de
saída) é público; as funções deste módulo são internas.

Códigos de saída: 0 tudo certo, 1 algum valor inválido, 2 uso incorreto.

Idioma (ADR 0026): português por padrão; ``--lang pt|en`` ou a variável
``PYBRDOCS_LANG`` trocam a ajuda e as mensagens da própria CLI para inglês.

Inscrição estadual (ADR 0028): ``pybrdocs inscricao_estadual <comando> --uf SP``;
a UF é obrigatória só nesse documento.
"""

from __future__ import annotations

import argparse
import importlib
import os
import random
import sys
from collections.abc import Iterator, Sequence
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
_COMMANDS = ("validar", "formatar", "gerar")
# Apelidos em inglês (ADR 0026): valem além dos nomes em português, nunca no lugar.
_COMMAND_ALIASES = {"validate": "validar", "format": "formatar", "generate": "gerar"}
_LANGS = ("pt", "en")
_DEFAULT_LANG = "pt"
_LANG_ENV = "PYBRDOCS_LANG"
# Teto de "gerar --quantidade": mantém o custo limitado (ADR 0010).
_MAX_COUNT = 1000
_USAGE_ERROR = 2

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
            "  cat cpfs.txt | pybrdocs cpf validar"
        ),
        "document_metavar": "documento",
        "document_help": "um de: {documents}. inscricao_estadual exige --uf.",
        "command_metavar": "",
        "command_help": "validar (saída 1 se algum for inválido), formatar ou gerar.",
        "values_metavar": "valores",
        "values_help": (
            "valores a processar; sem valores (ou com '-'), lê uma linha por "
            "valor da entrada padrão. Não se usa em 'gerar'."
        ),
        "quiet_help": "validar: não escreve nada, só o código de saída.",
        "mask_help": "gerar: devolve o número com máscara.",
        "seed_help": "gerar: semente inteira, para o mesmo resultado a cada execução.",
        "count_help": "gerar: quantos números (1 a {max}; padrão 1).",
        "alnum_help": "gerar, só no cnpj: gera o formato alfanumérico.",
        "uf_help": (
            "só para inscricao_estadual (obrigatória nele): sigla da UF, em "
            "maiúsculas ou minúsculas. Em algumas UFs (como RJ e DF) a regra tem "
            "lacunas na fonte oficial; veja a página da inscrição estadual no site."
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
            "--mascara, --semente, --quantidade e --alfanumerico só valem em 'gerar'."
        ),
        "quiet_only": "--silencioso só vale em 'validar'.",
        "uf_required": "inscricao_estadual exige --uf (sigla da UF).",
        "uf_only": "--uf só vale em inscricao_estadual.",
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
            "  cat cpfs.txt | PYBRDOCS_LANG=en pybrdocs cpf validate"
        ),
        "document_metavar": "document",
        "document_help": "one of: {documents}. inscricao_estadual requires --uf.",
        "command_metavar": "command",
        "command_help": (
            "validate (exit 1 if any is invalid), format or generate "
            "(also validar, formatar, gerar)."
        ),
        "values_metavar": "values",
        "values_help": (
            "values to process; with no values (or '-'), reads one value per "
            "line from standard input. Not used with 'generate'."
        ),
        "quiet_help": "validate: print nothing, only the exit code.",
        "mask_help": "generate: return the number with its mask.",
        "seed_help": "generate: integer seed, for the same result on every run.",
        "count_help": "generate: how many numbers (1 to {max}; default 1).",
        "alnum_help": "generate, cnpj only: generate the alphanumeric format.",
        "uf_help": (
            "only for inscricao_estadual (required there): state code, in upper "
            "or lower case. For some states (such as RJ and DF) the rule has gaps "
            "in the official source; see the inscrição estadual page on the site."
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
            "--mask, --seed, --count and --alphanumeric only apply to 'generate'."
        ),
        "quiet_only": "--quiet only applies to 'validate'.",
        "uf_required": "inscricao_estadual requires --uf (state code).",
        "uf_only": "--uf only applies to inscricao_estadual.",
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
        choices=(*_DOCUMENTS, _IE),
        metavar=text["document_metavar"],
        help=text["document_help"].format(documents=", ".join((*_DOCUMENTS, _IE))),
    )
    parser.add_argument(
        "comando",
        type=_command,
        choices=_COMMANDS,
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
    parser.add_argument("--uf", "--state", metavar="UF", help=text["uf_help"])
    parser.add_argument("--lang", metavar="{pt,en}", help=text["lang_help"])
    parser.add_argument("-h", "--help", action="help", help=text["help_help"])
    return parser


def _read_lines(stream: TextIO) -> Iterator[str]:
    """Lê o ``stream`` linha a linha, sem guardar linhas gigantes.

    Linha mais longa que ``MAX_INPUT_LENGTH`` vira uma entrada longa demais
    (que a validação recusa) e o resto dela é descartado (ADR 0008).

    Note:
        Tempo O(t) e espaço O(1), com t = tamanho total lido; cada pedaço
        tem no máximo ``MAX_INPUT_LENGTH + 3`` caracteres.
    """
    limit = MAX_INPUT_LENGTH + 3  # 64 + "\r\n" + 1 para detectar o excesso
    while True:
        chunk = stream.readline(limit)
        if not chunk:
            return
        if len(chunk) == limit and not chunk.endswith("\n"):
            while True:  # descarta o resto da linha longa
                rest = stream.readline(limit)
                if not rest or rest.endswith("\n"):
                    break
            yield "x" * (MAX_INPUT_LENGTH + 1)
        else:
            yield chunk.rstrip("\r\n")


def _inputs(values: Sequence[str]) -> Iterator[str]:
    """Devolve os valores dos argumentos, ou as linhas da entrada padrão.

    Note:
        Tempo O(t) e espaço O(1) além dos argumentos; ver ``_read_lines``.
    """
    if not values or list(values) == ["-"]:
        return _read_lines(sys.stdin)
    return iter(values)


def _validate_all(
    module: _Module,
    values: Sequence[str],
    *,
    quiet: bool,
    lang: str,
    options: dict[str, str],
) -> int:
    """Valida cada valor; escreve "válido" ou "inválido: motivo" por linha.

    O valor nunca é repetido na saída (ADR 0006 e 0025).

    Note:
        Tempo O(k) e espaço O(1), k = quantidade de valores; cada validação
        é O(1) (ADR 0008).
    """
    text = _TEXT[lang]
    status = 0
    for value in _inputs(values):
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
    """Confere ``--uf``: obrigatória na inscrição estadual, proibida nos outros.

    Devolve os argumentos por nome para a biblioteca (``{"uf": "SP"}`` ou
    ``{}``). A UF desconhecida encerra com código 2, sem repetir o que foi
    digitado (ADR 0006 e 0028).

    Note:
        Tempo O(u) e espaço O(1), u = 27 UFs (``SUPPORTED_UFS``), fixo.
    """
    text = _TEXT[parser.lang]
    if name != _IE:
        if given is not None:
            parser.error(text["uf_only"])
        return {}
    if given is None:
        parser.error(text["uf_required"])
    code = given.strip().upper()
    if code not in SUPPORTED_UFS:
        parser.error(text["uf_unknown"].format(ufs=", ".join(SUPPORTED_UFS)))
    return {"uf": code}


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
    options = _uf_options(parser, name, args.uf)
    if command == "gerar":
        if args.valores:
            parser.error(text["generate_no_values"])
        return _generate(parser, name, args, options)
    if (
        args.quantidade != 1
        or args.mascara
        or args.semente is not None
        or args.alfanumerico
    ):
        parser.error(text["generate_only"])
    if args.silencioso and command != "validar":
        parser.error(text["quiet_only"])
    module = cast(_Module, importlib.import_module(f"pybrdocs.{name}"))
    if command == "validar":
        return _validate_all(
            module, args.valores, quiet=args.silencioso, lang=lang, options=options
        )
    return _format_all(module, args.valores, lang=lang, options=options)
