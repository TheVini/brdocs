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


@pytest.fixture(autouse=True)
def _no_lang_env(monkeypatch):
    """Isola os testes da variável PYBRDOCS_LANG do ambiente."""
    monkeypatch.delenv("PYBRDOCS_LANG", raising=False)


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


# --- Idioma (ADR 0026) ---------------------------------------------------


def test_text_tables_have_the_same_keys():
    assert _cli._TEXT["pt"].keys() == _cli._TEXT["en"].keys()


def test_default_is_portuguese_even_with_a_foreign_system_locale(capsys, monkeypatch):
    for name in ("LANG", "LC_ALL", "LANGUAGE", "LC_MESSAGES"):
        monkeypatch.setenv(name, "en_US.UTF-8")
    assert run(["cpf", "validar", VALID_CPF], capsys) == (0, "válido\n", "")


def test_english_validate(capsys):
    assert run(["--lang", "en", "cpf", "validate", VALID_CPF], capsys) == (
        0,
        "valid\n",
        "",
    )
    code, out, err = run(["--lang", "en", "cpf", "validate", "123"], capsys)
    assert (code, out, err) == (1, "invalid: wrong length\n", "")


def test_english_reason_categories(capsys):
    cases = {
        "158.813.998-04": "wrong check digit",
        "111.111.111-11": "invalid format",
        "12": "wrong length",
    }
    for value, reason in cases.items():
        code, out, _ = run(["--lang=en", "cpf", "validate", value], capsys)
        assert (code, out) == (1, f"invalid: {reason}\n")
        assert value not in out


def test_english_reason_fallback_for_a_base_error():
    assert _cli._reason(_cli.ValidationError("x"), "en") == "invalid"


def test_english_format_and_error(capsys):
    assert run(["--lang", "en", "cnpj", "format", "12abc34501de35"], capsys) == (
        0,
        "12.ABC.345/01DE-35\n",
        "",
    )
    code, out, err = run(["--lang", "en", "cpf", "format", VALID_CPF, "12"], capsys)
    assert code == 1
    assert err == "value 2: wrong length\n"
    assert "12" not in out.replace(VALID_CPF, "")


def test_english_generate_with_english_options(capsys):
    code, out, _ = run(
        ["--lang", "en", "cpf", "generate", "--mask", "--seed", "7", "--count", "2"],
        capsys,
    )
    assert code == 0
    expected = random.Random(7)
    assert out.split() == [
        cpf.generate(masked=True, rng=expected),
        cpf.generate(masked=True, rng=expected),
    ]


def test_english_alphanumeric_and_quiet_aliases(capsys):
    _, out, _ = run(["cnpj", "gerar", "--alphanumeric", "--seed", "1"], capsys)
    assert out.strip() == cnpj.generate(alphanumeric=True, rng=random.Random(1))
    assert run(["cpf", "validar", "--quiet", "1"], capsys) == (1, "", "")


@pytest.mark.parametrize(
    ("alias", "canonical"),
    [("validate", "validar"), ("format", "formatar"), ("generate", "gerar")],
)
def test_command_aliases_match_the_portuguese_names(alias, canonical, capsys):
    tail = ["--semente", "4"] if canonical == "gerar" else [VALID_CPF]
    pt = run(["cpf", canonical, *tail], capsys)
    en = run(["cpf", alias.upper(), *tail], capsys)
    # sem --lang, a saída continua em português nos dois nomes
    assert pt == en


def test_env_var_selects_english(capsys, monkeypatch):
    monkeypatch.setenv("PYBRDOCS_LANG", "en")
    assert run(["cpf", "validate", VALID_CPF], capsys) == (0, "valid\n", "")


def test_lang_flag_beats_env_var(capsys, monkeypatch):
    monkeypatch.setenv("PYBRDOCS_LANG", "en")
    assert run(["--lang", "pt", "cpf", "validar", VALID_CPF], capsys)[1] == "válido\n"
    monkeypatch.setenv("PYBRDOCS_LANG", "pt")
    assert run(["--lang", "EN", "cpf", "validar", VALID_CPF], capsys)[1] == "valid\n"


def test_empty_env_var_means_default(capsys, monkeypatch):
    monkeypatch.setenv("PYBRDOCS_LANG", "")
    assert run(["cpf", "validar", VALID_CPF], capsys)[1] == "válido\n"


@pytest.mark.parametrize("argv", [["--lang", "fr", "cpf", "validar", "1"], ["--lang"]])
def test_invalid_lang_flag_exits_2_in_both_languages(argv, capsys):
    with pytest.raises(SystemExit) as info:
        _cli.main(argv)
    assert info.value.code == 2
    assert "pybrdocs: " in capsys.readouterr().err


def test_invalid_lang_message_is_bilingual_and_does_not_echo(capsys):
    with pytest.raises(SystemExit) as info:
        _cli.main(["--lang", "zz-secret", "cpf", "validar", "1"])
    assert info.value.code == 2
    err = capsys.readouterr().err
    assert "pt ou en" in err and "pt or en" in err and "zz-secret" not in err


def test_invalid_env_var_exits_2(capsys, monkeypatch):
    monkeypatch.setenv("PYBRDOCS_LANG", "klingon")
    with pytest.raises(SystemExit) as info:
        _cli.main(["cpf", "validar", VALID_CPF])
    assert info.value.code == 2
    assert "klingon" not in capsys.readouterr().err


def test_english_help(capsys):
    with pytest.raises(SystemExit) as info:
        _cli.main(["--lang", "en", "--help"])
    assert info.value.code == 0
    out = capsys.readouterr().out
    assert "exit codes" in out and "show this help" in out
    assert "mostra esta ajuda" not in out


def test_help_language_from_env_var(capsys, monkeypatch):
    monkeypatch.setenv("PYBRDOCS_LANG", "en")
    with pytest.raises(SystemExit):
        _cli.main(["-h"])
    assert "show this help" in capsys.readouterr().out


@pytest.mark.parametrize(
    "argv",
    [
        ["--lang", "en", "cpf", "generate", "123"],
        ["--lang", "en", "cep", "generate"],
        ["--lang", "en", "cpf", "generate", "--alphanumeric"],
        ["--lang", "en", "cpf", "generate", "--count", "0"],
        ["--lang", "en", "cpf", "validate", "--mask", VALID_CPF],
        ["--lang", "en", "cpf", "format", "--quiet", VALID_CPF],
    ],
)
def test_english_usage_errors_exit_2(argv, capsys):
    with pytest.raises(SystemExit) as info:
        _cli.main(argv)
    assert info.value.code == 2
    err = capsys.readouterr().err
    assert "pybrdocs: error: " in err
    assert "erro:" not in err


def test_lang_flag_works_after_the_values(capsys):
    assert run(["cpf", "validar", VALID_CPF, "--lang", "en"], capsys)[1] == "valid\n"


def test_python_dash_m_english_and_env():
    result = _module("--lang", "en", "cpf", "validate", VALID_CPF)
    assert (result.returncode, result.stdout) == (0, "valid\n")
    assert _module("--lang", "xx").returncode == 2


# --- inscrição estadual (ADR 0028) -------------------------------------------

from pybrdocs import inscricao_estadual as ie  # noqa: E402

IE_SP = ie.generate(rng=random.Random(1), uf="SP")


@pytest.mark.parametrize("uf", ie.SUPPORTED_UFS)
def test_ie_roundtrips_in_every_uf(uf, capsys):
    code, out, _ = run(
        ["inscricao_estadual", "gerar", "--uf", uf, "--semente", "3"], capsys
    )
    assert code == 0
    number = out.strip()
    assert run(["inscricao_estadual", "validar", "--uf", uf, number], capsys) == (
        0,
        "válido\n",
        "",
    )
    formatted = run(["inscricao_estadual", "formatar", "--uf", uf, number], capsys)
    assert formatted == (0, ie.format(number, uf=uf) + "\n", "")


def test_ie_uf_is_case_insensitive_and_hyphen_name_works(capsys):
    assert run(["inscricao-estadual", "validar", "--uf", "sp", IE_SP], capsys)[0] == 0
    assert run(["INSCRICAO_ESTADUAL", "validar", "--uf", " Sp ", IE_SP], capsys)[0] == 0


def test_ie_valid_in_one_uf_is_not_valid_in_another(capsys):
    code, out, err = run(["inscricao_estadual", "validar", "--uf", "RS", IE_SP], capsys)
    assert code == 1
    assert out.startswith("inválido: ")
    assert IE_SP not in out + err


def test_ie_invalid_value_exit_1_without_echo(capsys):
    code, out, err = run(
        ["inscricao_estadual", "formatar", "--uf", "SP", "123"], capsys
    )
    assert code == 1
    assert err.startswith("valor 1: ")
    assert "123" not in err.replace("valor 1", "")
    assert out == ""


def test_ie_generate_masked_and_count(capsys):
    code, out, _ = run(
        [
            "inscricao_estadual",
            "gerar",
            "--uf",
            "MG",
            "-n",
            "2",
            "--mascara",
            "--semente",
            "5",
        ],
        capsys,
    )
    assert code == 0
    lines = out.splitlines()
    assert len(lines) == 2
    assert all(ie.is_valid(line, uf="MG") and "." in line for line in lines)


def test_ie_from_stdin(capsys, monkeypatch):
    code, out, _ = run(
        ["inscricao_estadual", "validar", "--uf", "SP"],
        capsys,
        stdin=f"{IE_SP}\n1\n",
        monkeypatch=monkeypatch,
    )
    assert code == 1
    assert out.splitlines()[0] == "válido"
    assert out.splitlines()[1].startswith("inválido: ")


def test_ie_quiet(capsys):
    assert run(
        ["inscricao_estadual", "validar", "-q", "--uf", "SP", IE_SP], capsys
    ) == (0, "", "")


@pytest.mark.parametrize(
    ("argv", "message"),
    [
        (["inscricao_estadual", "validar", IE_SP], "exige --uf"),
        (["inscricao_estadual", "gerar"], "exige --uf"),
        (
            ["inscricao_estadual", "validar", "--uf", "XX", IE_SP],
            "UF sem regra suportada",
        ),
        (
            ["inscricao_estadual", "validar", "--uf", "", IE_SP],
            "UF sem regra suportada",
        ),
        (
            ["cpf", "validar", "--uf", "SP", VALID_CPF],
            "--uf só vale em inscricao_estadual",
        ),
        (["cpf", "gerar", "--uf", "SP"], "--uf só vale em inscricao_estadual"),
        (
            ["inscricao_estadual", "gerar", "--uf", "SP", "--alfanumerico"],
            "só vale para o cnpj",
        ),
    ],
)
def test_ie_usage_errors_exit_2_in_portuguese(argv, message, capsys):
    with pytest.raises(SystemExit) as info:
        _cli.main(argv)
    assert info.value.code == 2
    err = capsys.readouterr().err
    assert message in err
    assert "pybrdocs: erro: " in err
    assert IE_SP not in err and "XX" not in err.split("suportadas são")[0]


def test_ie_unknown_uf_lists_the_supported_ones(capsys):
    with pytest.raises(SystemExit):
        _cli.main(["inscricao_estadual", "validar", "--uf", "ZZ", "1"])
    err = capsys.readouterr().err
    assert all(uf in err for uf in ie.SUPPORTED_UFS)
    assert "ZZ" not in err.split("suportadas são")[0].replace("usage", "")


def test_ie_in_english(capsys):
    argv = ["--lang", "en", "inscricao_estadual"]
    assert run([*argv, "validate", "--state", "sp", IE_SP], capsys) == (
        0,
        "valid\n",
        "",
    )
    code, out, _ = run([*argv, "validate", "--uf", "SP", "1"], capsys)
    assert (code, out) == (1, "invalid: wrong length\n")
    code, out, _ = run(
        [*argv, "generate", "--state", "RS", "--seed", "2", "--mask"], capsys
    )
    assert code == 0 and ie.is_valid(out.strip(), uf="RS")
    with pytest.raises(SystemExit) as info:
        _cli.main([*argv, "validate", IE_SP])
    assert info.value.code == 2
    err = capsys.readouterr().err
    assert "pybrdocs: error: inscricao_estadual requires --uf" in err
    with pytest.raises(SystemExit):
        _cli.main(["--lang", "en", "inscricao_estadual", "validate", "--uf", "ZZ", "1"])
    assert "state without a supported rule" in capsys.readouterr().err
    with pytest.raises(SystemExit):
        _cli.main(["--lang", "en", "cpf", "validate", "--uf", "SP", VALID_CPF])
    assert "--uf only applies to inscricao_estadual" in capsys.readouterr().err


def test_ie_help_mentions_the_source_gaps(capsys):
    for lang, needle in (("pt", "lacunas"), ("en", "gaps")):
        with pytest.raises(SystemExit):
            _cli.main(["--lang", lang, "--help"])
        assert needle in capsys.readouterr().out


def test_ie_as_a_subprocess():
    result = _module("inscricao_estadual", "validar", "--uf", "SP", IE_SP)
    assert (result.returncode, result.stdout) == (0, "válido\n")
