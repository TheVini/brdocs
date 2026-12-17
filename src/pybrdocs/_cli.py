"""Linha de comando do pybrdocs (ADR 0025).

Uso: ``pybrdocs <documento> <comando> [valores...]`` ou
``python -m pybrdocs ...``. Só este contrato (comandos, opções e códigos de
saída) é público; as funções deste módulo são internas.

Códigos de saída: 0 tudo certo, 1 algum valor inválido, 2 uso incorreto.
"""

from __future__ import annotations

import argparse
import importlib
import random
import sys
from collections.abc import Iterator, Sequence
from typing import NoReturn, Protocol, TextIO, cast

from ._utils import MAX_INPUT_LENGTH
from .exceptions import ValidationError

__all__ = ["main"]

# Documentos que seguem o contrato de pybrdocs.types.Document (ADR 0025).
# A inscrição estadual (UF obrigatória) e os dados de referência ficam de fora.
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
_COMMANDS = ("validar", "formatar", "gerar")
# Teto de "gerar --quantidade": mantém o custo limitado (ADR 0010).
_MAX_COUNT = 1000
_USAGE_ERROR = 2


class _Module(Protocol):
    """Forma mínima dos módulos de documento usada pela CLI."""

    def validate(self, value: str) -> str: ...

    def format(self, value: str) -> str: ...


class _Parser(argparse.ArgumentParser):
    """``ArgumentParser`` com a mensagem de erro em português e saída 2."""

    def error(self, message: str) -> NoReturn:
        """Escreve o erro de uso no stderr e sai com código 2.

        Note:
            Tempo e espaço O(1) além do tamanho da mensagem.
        """
        self.print_usage(sys.stderr)
        self.exit(_USAGE_ERROR, f"{self.prog}: erro: {message}\n")


def _build_parser() -> _Parser:
    """Monta o parser de argumentos.

    Note:
        Tempo e espaço O(1): número fixo de argumentos.
    """
    parser = _Parser(
        prog="pybrdocs",
        add_help=False,
        description=(
            "Valida, formata e gera documentos brasileiros. Sem rede e sem "
            "gravar nada: os valores só passam pela biblioteca."
        ),
        epilog=(
            "códigos de saída: 0 tudo certo; 1 algum valor inválido; 2 uso "
            "incorreto.\n"
            "exemplos:\n"
            "  pybrdocs cpf validar 158.813.998-03\n"
            "  pybrdocs cnpj formatar 12abc34501de35\n"
            "  pybrdocs cpf gerar --mascara --semente 7\n"
            "  cat cpfs.txt | pybrdocs cpf validar"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "documento",
        type=lambda text: text.lower().replace("-", "_"),
        choices=_DOCUMENTS,
        metavar="documento",
        help="um de: " + ", ".join(_DOCUMENTS) + ".",
    )
    parser.add_argument(
        "comando",
        choices=_COMMANDS,
        help="validar (saída 1 se algum for inválido), formatar ou gerar.",
    )
    parser.add_argument(
        "valores",
        nargs="*",
        help="valores a processar; sem valores (ou com '-'), lê uma linha por "
        "valor da entrada padrão. Não se usa em 'gerar'.",
    )
    parser.add_argument(
        "-q",
        "--silencioso",
        action="store_true",
        help="validar: não escreve nada, só o código de saída.",
    )
    parser.add_argument(
        "--mascara",
        action="store_true",
        help="gerar: devolve o número com máscara.",
    )
    parser.add_argument(
        "--semente",
        type=int,
        help="gerar: semente inteira, para o mesmo resultado a cada execução.",
    )
    parser.add_argument(
        "-n",
        "--quantidade",
        type=int,
        default=1,
        help=f"gerar: quantos números (1 a {_MAX_COUNT}; padrão 1).",
    )
    parser.add_argument(
        "--alfanumerico",
        action="store_true",
        help="gerar, só no cnpj: gera o formato alfanumérico.",
    )
    parser.add_argument("-h", "--help", action="help", help="mostra esta ajuda e sai.")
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


def _validate_all(module: _Module, values: Sequence[str], *, quiet: bool) -> int:
    """Valida cada valor; escreve "válido" ou "inválido: motivo" por linha.

    O valor nunca é repetido na saída (ADR 0006 e 0025).

    Note:
        Tempo O(k) e espaço O(1), k = quantidade de valores; cada validação
        é O(1) (ADR 0008).
    """
    status = 0
    for value in _inputs(values):
        try:
            module.validate(value)
        except ValidationError as erro:
            status = 1
            if not quiet:
                print(f"inválido: {erro}")
        else:
            if not quiet:
                print("válido")
    return status


def _format_all(module: _Module, values: Sequence[str]) -> int:
    """Formata cada valor; os inválidos vão para o stderr como "valor N: motivo".

    Note:
        Tempo O(k) e espaço O(1), k = quantidade de valores.
    """
    status = 0
    for number, value in enumerate(_inputs(values), start=1):
        try:
            print(module.format(value))
        except ValidationError as erro:
            status = 1
            print(f"valor {number}: {erro}", file=sys.stderr)
    return status


def _generate(parser: _Parser, name: str, args: argparse.Namespace) -> int:
    """Gera ``--quantidade`` números válidos, um por linha.

    Note:
        Tempo O(q) esperado e espaço O(1), q = ``--quantidade`` (até 1000);
        cada ``generate`` é O(1) esperado.
    """
    module = importlib.import_module(f"pybrdocs.{name}")
    if not hasattr(module, "generate"):
        parser.error(f"{name} não gera números.")
    if args.alfanumerico and name != "cnpj":
        parser.error("--alfanumerico só vale para o cnpj.")
    if not 1 <= args.quantidade <= _MAX_COUNT:
        parser.error(f"--quantidade deve estar entre 1 e {_MAX_COUNT}.")
    # Semente só para dados de teste reproduzíveis, nunca para segurança.
    rng = random.Random(args.semente) if args.semente is not None else None  # noqa: S311
    extra = {"alphanumeric": True} if args.alfanumerico else {}
    for _ in range(args.quantidade):
        print(module.generate(masked=args.mascara, rng=rng, **extra))
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    """Executa a linha de comando e devolve o código de saída.

    Args:
        argv: Argumentos sem o nome do programa; ``None`` usa ``sys.argv``.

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
    """
    parser = _build_parser()
    args = parser.parse_intermixed_args(argv)
    name: str = args.documento
    command: str = args.comando
    if command == "gerar":
        if args.valores:
            parser.error("'gerar' não recebe valores.")
        return _generate(parser, name, args)
    if (
        args.quantidade != 1
        or args.mascara
        or args.semente is not None
        or args.alfanumerico
    ):
        parser.error(
            "--mascara, --semente, --quantidade e --alfanumerico só valem em 'gerar'."
        )
    if args.silencioso and command != "validar":
        parser.error("--silencioso só vale em 'validar'.")
    module = cast(_Module, importlib.import_module(f"pybrdocs.{name}"))
    if command == "validar":
        return _validate_all(module, args.valores, quiet=args.silencioso)
    return _format_all(module, args.valores)
