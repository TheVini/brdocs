"""Confere que o README em inglês acompanha o README em português (ADR 0040)."""

import re
from pathlib import Path

ROOT = Path(__file__).parent.parent


def _read(name: str) -> str:
    return (ROOT / name).read_text(encoding="utf-8")


def _code_blocks(text: str) -> list[str]:
    # Blocos cercados por três crases; regex simples, sem grupos aninhados.
    return re.findall(r"```[a-z]*\n(.*?)```", text, flags=re.DOTALL)


def _python_blocks(text: str) -> list[str]:
    return re.findall(r"```python\n(.*?)```", text, flags=re.DOTALL)


def test_same_number_of_sections() -> None:
    pt = re.findall(r"^#{2,3} ", _read("README.md"), flags=re.MULTILINE)
    en = re.findall(r"^#{2,3} ", _read("README.en.md"), flags=re.MULTILINE)
    # O português tem a seção extra "Command line (English)" no lugar da fusão
    # feita na tradução, então só comparamos que nenhuma seção se perdeu.
    assert len(en) >= len(pt) - 1


def test_python_examples_are_identical_except_comments() -> None:
    def strip(block: str) -> str:
        return "\n".join(line.split("  #")[0].rstrip() for line in block.splitlines())

    pt = [strip(b) for b in _python_blocks(_read("README.md"))]
    en = [strip(b) for b in _python_blocks(_read("README.en.md"))]
    assert pt == en


def test_no_code_block_was_lost() -> None:
    pt = len(_code_blocks(_read("README.md")))
    en = len(_code_blocks(_read("README.en.md")))
    # O português repete a CLI numa seção em inglês; a tradução a funde numa só.
    assert en >= pt - 1


def test_readmes_link_each_other() -> None:
    assert "README.en.md" in _read("README.md")
    assert "README.md" in _read("README.en.md")


def test_english_readme_warns_not_to_use_real_personal_data() -> None:
    assert "do not use real CPF, CNPJ or other" in _read("README.en.md")
