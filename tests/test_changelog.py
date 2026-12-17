"""Garante que o CHANGELOG.md segue o formato da política de versionamento.

Ver VERSIONAMENTO.md, seção 8 (checklist de lançamento).
"""

import re
from datetime import date
from pathlib import Path

import pytest

import pybrdocs

CHANGELOG = (Path(__file__).parent.parent / "CHANGELOG.md").read_text(encoding="utf-8")
VERSION_HEADER = re.compile(r"^## \[(\d+\.\d+\.\d+)\] - (\d{4}-\d{2}-\d{2})$", re.M)
SECTION_ORDER = [
    "Adicionado",
    "Alterado",
    "Descontinuado",
    "Removido",
    "Corrigido",
    "Segurança",
]


def _versions() -> list[tuple[tuple[int, ...], str]]:
    return [
        (tuple(int(p) for p in v.split(".")), d)
        for v, d in VERSION_HEADER.findall(CHANGELOG)
    ]


def _blocks() -> dict[str, str]:
    """Texto de cada versão, indexado pelo cabeçalho entre colchetes."""
    parts = re.split(r"^## \[([^\]]+)\].*$", CHANGELOG, flags=re.M)
    return dict(zip(parts[1::2], parts[2::2], strict=True))


def test_has_unreleased_section_first():
    headers = re.findall(r"^## \[([^\]]+)\]", CHANGELOG, re.M)
    assert headers[0] == "Não lançado"


def test_current_version_has_an_entry():
    # Lembra quem lança de mover as entradas de "Não lançado" para a versão.
    versions = [".".join(map(str, v)) for v, _ in _versions()]
    assert pybrdocs.__version__ in versions


def test_versions_are_in_descending_order():
    versions = [v for v, _ in _versions()]
    assert versions == sorted(versions, reverse=True)
    assert len(set(versions)) == len(versions)


def test_dates_are_valid_and_not_increasing():
    dates = [date.fromisoformat(d) for _, d in _versions()]
    assert dates == sorted(dates, reverse=True)


@pytest.mark.parametrize("name", list(_blocks()))
def test_only_known_sections_in_order(name):
    sections = re.findall(r"^### (.+)$", _blocks()[name], re.M)
    assert all(s in SECTION_ORDER for s in sections), sections
    assert sections == sorted(sections, key=SECTION_ORDER.index)


@pytest.mark.parametrize("name", list(_blocks()))
def test_removals_are_marked_as_breaking(name):
    removed = re.search(
        r"^### Removido\n(.*?)(?=^### |\Z)", _blocks()[name], re.M | re.S
    )
    if removed:
        entries = re.findall(r"^- (.*)$", removed.group(1), re.M)
        assert all(e.startswith("**QUEBRA:**") for e in entries), entries
