"""Confere o que vai dentro do pacote instalado.

No CI estes testes também rodam contra o wheel instalado num ambiente
limpo (job "package"), o que pega arquivos esquecidos fora do pacote.
"""

import sys
from importlib import metadata, resources

import brdocs


def test_py_typed_is_shipped():
    # Sem py.typed, mypy e pyright ignoram os tipos da biblioteca (PEP 561).
    assert resources.files("brdocs").joinpath("py.typed").is_file()


def test_version_matches_metadata():
    assert metadata.version("pybrdocs") == brdocs.__version__


def test_no_runtime_dependencies():
    assert not metadata.requires("pybrdocs") or all(
        "extra ==" in req for req in metadata.requires("pybrdocs")
    )


def test_minimum_python_declared():
    requires_python = metadata.metadata("pybrdocs")["Requires-Python"]
    assert requires_python == ">=3.10"
    assert sys.version_info >= (3, 10)
