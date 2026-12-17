"""Confere a importação preguiçosa do pacote (ADR 0021)."""

import subprocess
import sys

import pytest

import pybrdocs

SUBMODULES = [name for name in pybrdocs.__all__ if name != "__version__"]


def _run(code: str) -> str:
    result = subprocess.run(
        [sys.executable, "-I", "-c", code],
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    return result.stdout.strip()


def test_plain_import_loads_no_submodule():
    out = _run(
        "import sys, pybrdocs;"
        "print([m for m in sys.modules if m.startswith('pybrdocs.')])"
    )
    assert out == "[]"


def test_attribute_access_loads_only_that_module():
    out = _run(
        "import sys, pybrdocs; pybrdocs.cpf;"
        "print(sorted(m for m in sys.modules if m.startswith('pybrdocs.')))"
    )
    assert "pybrdocs.cpf" in out
    assert "pybrdocs.nome" not in out
    assert "pybrdocs.ddi" not in out


@pytest.mark.parametrize("name", SUBMODULES)
def test_every_submodule_is_reachable(name):
    # Pega um módulo que não importa (o erro só aparece no primeiro acesso).
    assert getattr(pybrdocs, name).__name__ == f"pybrdocs.{name}"


def test_unknown_attribute_raises_attribute_error():
    with pytest.raises(AttributeError, match="nao_existe"):
        pybrdocs.nao_existe  # noqa: B018


def test_dir_lists_all_submodules():
    assert set(SUBMODULES) <= set(dir(pybrdocs))


def test_star_import_works():
    out = _run("from pybrdocs import *; print(cpf.is_valid('158.813.998-03'))")
    assert out == "True"
