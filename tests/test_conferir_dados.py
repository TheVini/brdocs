"""Testa tools/conferir_dados.py (ADR 0031) sem rede, com dados de exemplo."""

import importlib.util
import urllib.request
from pathlib import Path

import pytest

SCRIPT = Path(__file__).parent.parent / "tools" / "conferir_dados.py"
spec = importlib.util.spec_from_file_location("conferir_dados", SCRIPT)
assert spec is not None and spec.loader is not None
tool = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tool)

# Trecho mínimo no formato do PhoneNumberMetadata.xml; "001" é serviço global.
XML = """<phoneNumberMetadata><territories>
<territory id="BR" countryCode="55"/><territory id="US" countryCode="1"/>
<territory id="CA" countryCode="1"/><territory id="001" countryCode="800"/>
</territories></phoneNumberMetadata>"""
GEO = (
    "# comentário\n5511|São Paulo\n55112101|São Paulo - SP\n"
    "5561|Distrito Federal\n4411|x\n"
)


def _fake_source(ddi: set[str], ddd: set[str]) -> tuple[str, str]:
    xml = "<m>" + "".join(f'<territory id="X" countryCode="{c}"/>' for c in ddi)
    return xml + "</m>", "".join(f"55{c}|Local\n" for c in ddd)


def test_parse_calling_codes_ignores_global_services():
    assert tool.parse_calling_codes(XML) == {"55", "1"}


def test_parse_calling_codes_rejects_invalid_xml():
    with pytest.raises(tool.SourceError):
        tool.parse_calling_codes("<a>")


def test_parse_area_codes():
    assert tool.parse_area_codes(GEO) == {"11", "61"}


def test_compare_sorts_numerically():
    diff = tool.compare("T", {"1", "9", "100"}, {"1", "20", "3"})
    assert diff.only_in_pybrdocs == ("9", "100")
    assert diff.only_in_source == ("3", "20")
    assert diff.has_changes


def test_compare_equal_has_no_changes():
    assert not tool.compare("T", {"1"}, {"1"}).has_changes


def test_local_codes_come_from_the_public_api():
    assert {"55", "1", "351"} <= tool.local_ddi_codes()
    assert "800" not in tool.local_ddi_codes()
    assert {"11", "61"} <= tool.local_ddd_codes()
    assert "20" not in tool.local_ddd_codes()


def test_run_without_differences():
    xml, geo = _fake_source(tool.local_ddi_codes(), tool.local_ddd_codes())
    report, code = tool.run(xml, geo)
    assert code == 0
    assert "sem diferenças" in report
    assert "itu.int" in report and "anatel.gov.br" in report


def test_run_reports_new_and_removed_codes():
    ddi = (tool.local_ddi_codes() - {"351"}) | {"999"}
    ddd = (tool.local_ddd_codes() - {"11"}) | {"20"}
    report, code = tool.run(*_fake_source(ddi, ddd))
    assert code == 1
    assert "só na fonte (falta no pybrdocs): 999" in report
    assert "só no pybrdocs (sumiu da fonte): 351" in report
    assert "falta no pybrdocs): 20" in report
    assert "sumiu da fonte): 11" in report


def test_run_fails_when_source_format_changed():
    with pytest.raises(tool.SourceError):
        tool.run(XML, GEO)


def test_fetch_refuses_non_https():
    with pytest.raises(tool.SourceError):
        tool.fetch("http://example.com/x")


def test_fetch_wraps_network_errors(monkeypatch):
    def boom(*args, **kwargs):
        raise OSError("sem rede")

    monkeypatch.setattr(urllib.request, "urlopen", boom)
    with pytest.raises(tool.SourceError, match="falha ao baixar"):
        tool.fetch("https://example.com/x")


class _Response:
    def __init__(self, data: bytes):
        self._data = data

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self, size):
        return self._data[:size]


def test_fetch_returns_text(monkeypatch):
    monkeypatch.setattr(
        urllib.request, "urlopen", lambda *a, **k: _Response("olá".encode())
    )
    assert tool.fetch("https://example.com/x") == "olá"


def test_fetch_limits_size(monkeypatch):
    monkeypatch.setattr(tool, "_MAX_BYTES", 3)
    monkeypatch.setattr(urllib.request, "urlopen", lambda *a, **k: _Response(b"abcdef"))
    with pytest.raises(tool.SourceError, match="passou de"):
        tool.fetch("https://example.com/x")


def test_main_with_local_files(tmp_path, capsys):
    xml, geo = _fake_source(tool.local_ddi_codes(), tool.local_ddd_codes())
    (tmp_path / "m.xml").write_text(xml, "utf-8")
    (tmp_path / "g.txt").write_text(geo, "utf-8")
    code = tool.main(
        ["--meta", str(tmp_path / "m.xml"), "--geo", str(tmp_path / "g.txt")]
    )
    assert code == 0
    assert "Conferência de DDI e DDD" in capsys.readouterr().out


def test_main_downloads_when_no_files_given(monkeypatch, capsys):
    xml, geo = _fake_source(tool.local_ddi_codes() | {"999"}, tool.local_ddd_codes())
    monkeypatch.setattr(tool, "fetch", lambda url: xml if url == tool.META_URL else geo)
    assert tool.main([]) == 1
    assert "999" in capsys.readouterr().out


def test_main_returns_2_on_source_error(tmp_path, capsys):
    (tmp_path / "m.xml").write_text("<a>", "utf-8")
    (tmp_path / "g.txt").write_text("", "utf-8")
    code = tool.main(
        ["--meta", str(tmp_path / "m.xml"), "--geo", str(tmp_path / "g.txt")]
    )
    assert code == 2
    assert "erro:" in capsys.readouterr().err


def test_main_returns_2_on_missing_file(tmp_path):
    assert tool.main(["--meta", str(tmp_path / "nao-existe.xml"), "--geo", "x"]) == 2
