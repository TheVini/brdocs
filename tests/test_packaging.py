"""Confere o que vai dentro do pacote instalado.

No CI estes testes também rodam contra o wheel instalado num ambiente
limpo (job "package"), o que pega arquivos esquecidos fora do pacote.
"""

import re
import sys
from importlib import metadata, resources
from pathlib import Path

import pybrdocs


def test_py_typed_is_shipped():
    # Sem py.typed, mypy e pyright ignoram os tipos da biblioteca (PEP 561).
    assert resources.files("pybrdocs").joinpath("py.typed").is_file()


def test_version_matches_metadata():
    assert metadata.version("pybrdocs") == pybrdocs.__version__


def test_no_runtime_dependencies():
    assert not metadata.requires("pybrdocs") or all(
        "extra ==" in req for req in metadata.requires("pybrdocs")
    )


def test_minimum_python_declared():
    requires_python = metadata.metadata("pybrdocs")["Requires-Python"]
    assert requires_python == ">=3.10"
    assert sys.version_info >= (3, 10)


def test_pypi_description_has_no_relative_links():
    # No PyPI, links relativos quebram: a página longa (PYPI.md) só usa URLs
    # absolutas.
    text = (Path(__file__).parent.parent / "PYPI.md").read_text(encoding="utf-8")
    targets = re.findall(r"\]\(([^)]+)\)", text)
    assert targets
    # Âncoras internas (#...) funcionam no PyPI; o resto precisa ser absoluto.
    assert all(t.startswith(("https://", "#")) for t in targets)


def test_pypi_description_mentions_install_and_import():
    text = (Path(__file__).parent.parent / "PYPI.md").read_text(encoding="utf-8")
    assert "pip install pybrdocs" in text
    assert "from pybrdocs import" in text


def test_license_metadata_is_spdx_mit_with_license_file():
    # Registros de artefatos de empresas leem o metadado de licença.
    meta = metadata.metadata("pybrdocs")
    assert meta["License-Expression"] == "MIT"
    assert meta["License-File"] == "LICENSE"


def test_readme_warns_not_to_use_real_personal_data():
    text = (Path(__file__).parent.parent / "README.md").read_text(encoding="utf-8")
    assert "não use CPF, CNPJ ou outros números" in text


def test_pypi_description_has_english_part_with_same_python_examples():
    # ADR 0041: o PYPI.md tem português e inglês, com exemplos iguais.
    text = (Path(__file__).parent.parent / "PYPI.md").read_text(encoding="utf-8")
    pt, sep, en = text.partition("\n# pybrdocs (English)\n")
    assert sep

    def blocks(part: str) -> list[str]:
        found = re.findall(r"```python\n(.*?)```", part, flags=re.DOTALL)
        return [
            "\n".join(x.split("  #")[0].rstrip() for x in b.splitlines()) for b in found
        ]

    assert blocks(pt) == blocks(en)
    assert "pip install pybrdocs" in en
