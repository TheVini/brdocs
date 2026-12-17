"""Testes da linha de comando (ADR 0025).

Os números usados vêm da própria biblioteca, com semente fixa, ou são o
exemplo oficial da Receita (LGPD): nenhum dado pessoal real.
"""

import io
import random
import subprocess
import sys

import pytest

from pybrdocs import _cli, cnpj, cpf

VALID_CPF = cpf.generate(rng=random.Random(1))
VALID_CNPJ = "12.ABC.345/01DE-35"  # exemplo oficial da Receita


def run(argv, capsys, stdin=None, monkeypatch=None):
    if stdin is not None:
        assert monkeypatch is not None
        monkeypatch.setattr(sys, "stdin", io.StringIO(stdin))
    code = _cli.main(argv)
    out = capsys.readouterr()
    return code, out.out, out.err


def test_validate_valid(capsys):
    assert run(["cpf", "validar", VALID_CPF], capsys) == (0, "válido\n", "")


def test_validate_invalid_gives_reason_without_the_value(capsys):
    bad = "123"
    code, out, err = run(["cpf", "validar", bad], capsys)
    assert code == 1
    assert out == "inválido: CPF deve ter 11 dígitos, mas a entrada tem 3.\n"
    assert bad not in out + err


def test_validate_many_values_exit_1_if_any_invalid(capsys):
    code, out, _ = run(["cpf", "validar", VALID_CPF, "1", VALID_CPF], capsys)
    assert code == 1
    assert out.splitlines()[0] == "válido"
    assert out.splitlines()[1].startswith("inválido: ")
    assert out.splitlines()[2] == "válido"


def test_validate_quiet(capsys):
    assert run(["cpf", "validar", "-q", VALID_CPF], capsys) == (0, "", "")
    assert run(["cpf", "validar", "-q", "1"], capsys) == (1, "", "")


def test_validate_from_stdin(capsys, monkeypatch):
    stdin = f"{VALID_CPF}\r\n1\n\n"
    code, out, _ = run(["cpf", "validar"], capsys, stdin, monkeypatch)
    assert code == 1
    lines = out.splitlines()
    assert lines[0] == "válido"
    assert lines[1].startswith("inválido: ")
    assert lines[2].startswith("inválido: ")  # linha vazia também conta


def test_dash_reads_stdin(capsys, monkeypatch):
    assert run(["cpf", "validar", "-"], capsys, VALID_CPF, monkeypatch)[:2] == (
        0,
        "válido\n",
    )


def test_empty_stdin_is_ok(capsys, monkeypatch):
    assert run(["cpf", "validar"], capsys, "", monkeypatch) == (0, "", "")


def test_long_stdin_line_is_refused_and_discarded(capsys, monkeypatch):
    stdin = "1" * 100_000 + "\n" + VALID_CPF + "\n"
    code, out, _ = run(["cpf", "validar"], capsys, stdin, monkeypatch)
    assert code == 1
    lines = out.splitlines()
    assert lines[0].startswith("inválido: ")
    assert lines[1] == "válido"


def test_long_stdin_line_without_final_newline(capsys, monkeypatch):
    code, out, _ = run(["cpf", "validar"], capsys, "1" * 500, monkeypatch)
    assert (code, len(out.splitlines())) == (1, 1)


def test_format(capsys):
    assert run(["cnpj", "formatar", "12abc34501de35"], capsys) == (
        0,
        "12.ABC.345/01DE-35\n",
        "",
    )


def test_format_invalid_goes_to_stderr_without_the_value(capsys):
    code, out, err = run(["cpf", "formatar", VALID_CPF, "12"], capsys)
    assert code == 1
    assert out.count("\n") == 1
    assert err == "valor 2: CPF deve ter 11 dígitos, mas a entrada tem 2.\n"


def test_format_from_stdin(capsys, monkeypatch):
    code, out, _ = run(["cpf", "formatar"], capsys, f"{VALID_CPF}\n", monkeypatch)
    assert code == 0
    assert cpf.is_valid(out.strip())


def test_generate_is_valid_and_reproducible(capsys):
    first = run(["cpf", "gerar", "--semente", "7", "-n", "3"], capsys)
    second = run(["cpf", "gerar", "--semente", "7", "-n", "3"], capsys)
    assert first == second
    numbers = first[1].split()
    assert len(numbers) == 3 and all(cpf.is_valid(n) for n in numbers)
    assert first[0] == 0


def test_generate_without_seed(capsys):
    code, out, _ = run(["cpf", "gerar"], capsys)
    assert code == 0 and cpf.is_valid(out.strip())


def test_generate_masked(capsys):
    _, out, _ = run(["cpf", "gerar", "--mascara", "--semente", "1"], capsys)
    assert out.strip() == cpf.generate(masked=True, rng=random.Random(1))


def test_generate_alphanumeric_cnpj(capsys):
    _, out, _ = run(["cnpj", "gerar", "--alfanumerico", "--semente", "1"], capsys)
    assert out.strip() == cnpj.generate(alphanumeric=True, rng=random.Random(1))


def test_hyphenated_and_uppercase_document_names(capsys):
    assert run(["TITULO-ELEITOR", "gerar", "--semente", "1"], capsys)[0] == 0


@pytest.mark.parametrize(
    "argv",
    [
        [],
        ["cpf"],
        ["xyz", "validar", "1"],
        ["cpf", "apagar"],
        ["cpf", "gerar", "123"],
        ["cep", "gerar"],
        ["boleto", "gerar"],
        ["cpf", "gerar", "--alfanumerico"],
        ["cpf", "gerar", "-n", "0"],
        ["cpf", "gerar", "-n", "1001"],
        ["cpf", "gerar", "--semente", "abc"],
        ["cpf", "validar", "--mascara", VALID_CPF],
        ["cpf", "validar", "--semente", "1", VALID_CPF],
        ["cpf", "validar", "-n", "2", VALID_CPF],
        ["cpf", "formatar", "--alfanumerico", VALID_CPF],
        ["cpf", "formatar", "-q", VALID_CPF],
    ],
)
def test_usage_errors_exit_2_in_portuguese(argv, capsys):
    with pytest.raises(SystemExit) as info:
        _cli.main(argv)
    assert info.value.code == 2
    err = capsys.readouterr().err
    assert "pybrdocs: erro: " in err
    assert "error:" not in err


def test_help_is_in_portuguese(capsys):
    with pytest.raises(SystemExit) as info:
        _cli.main(["--help"])
    assert info.value.code == 0
    out = capsys.readouterr().out
    assert "códigos de saída" in out and "mostra esta ajuda" in out


def test_main_uses_sys_argv(capsys, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["pybrdocs", "cpf", "validar", VALID_CPF])
    assert _cli.main() == 0
    assert capsys.readouterr().out == "válido\n"


@pytest.mark.parametrize("doc", _cli._DOCUMENTS)
def test_every_document_roundtrips(doc, capsys):
    if doc in {"cep", "boleto"}:
        pytest.skip("não gera")
    code, out, _ = run([doc, "gerar", "--semente", "3"], capsys)
    assert code == 0
    code, out2, _ = run([doc, "validar", out.strip()], capsys)
    assert (code, out2) == (0, "válido\n")


def _module(*args, stdin=None):
    return subprocess.run(
        [sys.executable, "-I", "-m", "pybrdocs", *args],
        capture_output=True,
        text=True,
        input=stdin,
        timeout=60,
        check=False,
    )


def test_dunder_main_exits_with_the_code(monkeypatch):
    import runpy

    monkeypatch.setattr(sys, "argv", ["pybrdocs", "cpf", "validar", "1"])
    with pytest.raises(SystemExit) as info:
        runpy.run_module("pybrdocs", run_name="__main__")
    assert info.value.code == 1


def test_importing_dunder_main_does_not_run_the_cli():
    import importlib

    importlib.import_module("pybrdocs.__main__")  # sem exit: __name__ != "__main__"


def test_python_dash_m():
    result = _module("cpf", "validar", VALID_CPF)
    assert (result.returncode, result.stdout) == (0, "válido\n")
    assert _module("cpf", "validar", "1").returncode == 1
    assert _module().returncode == 2


def test_entry_point_exists():
    from importlib import metadata

    scripts = [e for e in metadata.entry_points(group="console_scripts")]
    assert any(
        e.name == "pybrdocs" and e.value == "pybrdocs._cli:main" for e in scripts
    )


def test_plain_cli_import_loads_only_the_chosen_document():
    result = subprocess.run(
        [
            sys.executable,
            "-I",
            "-c",
            "import sys; from pybrdocs import _cli; _cli.main(['cpf','validar','1']);"
            "print(sorted(m for m in sys.modules if m.startswith('pybrdocs.') and "
            "m.rsplit('.',1)[1] in {'cnpj','cep','nome','feriados'}))",
        ],
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert result.stdout.strip().endswith("[]")
