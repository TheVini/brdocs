"""Garante que o site de documentação acompanha o código (ADR 0011).

Não gera o site (isso é o workflow docs.yml, que exige Python 3.11+); só
confere que nada novo ficou de fora das páginas.
"""

import re
from pathlib import Path

import pytest

import pybrdocs

ROOT = Path(__file__).parent.parent
DOCS = ROOT / "docs"
EXAMPLES = sorted((ROOT / "examples").glob("*.py"))
# Laços sobre poucas dezenas de arquivos pequenos: custo desprezível.


@pytest.mark.parametrize("script", EXAMPLES, ids=lambda p: p.name)
def test_every_example_is_in_the_site(script):
    page = (DOCS / "exemplos.md").read_text(encoding="utf-8")
    assert f'--8<-- "examples/{script.name}"' in page


@pytest.mark.parametrize("module", [m for m in pybrdocs.__all__ if m != "__version__"])
def test_every_public_module_is_in_the_api_reference(module):
    page = (DOCS / "referencia.md").read_text(encoding="utf-8")
    assert f"::: pybrdocs.{module}" in page


@pytest.mark.parametrize("page", sorted((DOCS / "projeto").glob("*.md")))
def test_included_root_files_exist(page):
    target = page.read_text(encoding="utf-8").split('"')[1]
    assert (ROOT / target).is_file()


@pytest.mark.parametrize(
    "name", ["CHANGELOG.md", "VERSIONAMENTO.md", "CONTRIBUTING.md", "SECURITY.md"]
)
def test_included_root_files_have_no_relative_links(name):
    # A inclusão no site não ajusta caminhos relativos (ADR 0011).
    text = (ROOT / name).read_text(encoding="utf-8")
    relative = re.findall(r"\]\((?!https?://|#|mailto:)([^)]+)\)", text)
    assert relative == []


@pytest.mark.parametrize("name", ["index.md", "guide.md", "reference.md"])
def test_english_pages_are_in_the_nav(name):
    # ADR 0043: guia e referência em inglês entram no nav do site.
    assert (DOCS / "en" / name).is_file()
    assert f"en/{name}" in (ROOT / "mkdocs.yml").read_text(encoding="utf-8")


@pytest.mark.parametrize("module", [m for m in pybrdocs.__all__ if m != "__version__"])
def test_every_public_module_is_in_the_english_reference(module):
    page = (DOCS / "en" / "reference.md").read_text(encoding="utf-8")
    assert f"| `{module}` |" in page or f"pybrdocs.{module}." in page
