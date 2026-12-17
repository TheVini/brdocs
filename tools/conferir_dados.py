"""Confere se as tabelas de DDI e DDD do pybrdocs ficaram desatualizadas.

Script de manutenção, **fora do pacote** (ADR 0031): não é instalado, não entra
no wheel e só usa a biblioteca padrão. O pacote em si continua sem rede
(ADR 0002 e 0017); quem baixa dados aqui é este script, rodado por uma pessoa
ou pelo workflow agendado ``conferir-dados.yml``.

O que ele faz: baixa do repositório do ``libphonenumber`` (Google, licença
Apache 2.0) a lista de códigos de país (``PhoneNumberMetadata.xml``) e a de
áreas do Brasil (``geocoding/pt/55.txt``), e compara os **códigos** com
``pybrdocs.ddi`` e ``pybrdocs.ddd``. Mostra o que existe de um lado só.

O que ele **não** faz: o ``libphonenumber`` é uma fonte secundária (acompanha
os boletins da UIT e o plano da Anatel, mas com atraso e sem garantia), e não
substitui a conferência com a fonte oficial. Os sites da UIT e da Anatel não
oferecem lista em formato de máquina estável; por isso o relatório sempre
lembra os links e a data da última conferência oficial para fazer à mão
(ver ``CONTRIBUTING.md``). As UFs de cada DDD também não são comparadas: os
dados de geocodificação do ``libphonenumber`` têm homônimos (por exemplo,
"Olinda - PE" entre as cidades do DDD 61) e gerariam alarmes falsos.

Uso::

    python tools/conferir_dados.py                       # baixa e compara
    python tools/conferir_dados.py --meta m.xml --geo g.txt   # arquivos locais

Código de saída: 0 sem diferenças, 1 com diferenças, 2 se a fonte não pôde ser
lida ou mudou de formato.

Note:
    Complexidade: tempo e espaço O(n), com n = tamanho dos arquivos baixados
    (limitado por ``_MAX_BYTES``). As comparações são entre conjuntos de no
    máximo 999 códigos.
"""

from __future__ import annotations

import argparse
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from collections.abc import Sequence
from pathlib import Path
from typing import NamedTuple

_BASE = "https://raw.githubusercontent.com/google/libphonenumber/master/resources/"
META_URL = _BASE + "PhoneNumberMetadata.xml"
GEO_URL = _BASE + "geocoding/pt/55.txt"

# Teto de leitura: o XML tem cerca de 1 MB e o 55.txt cerca de 300 KB.
_MAX_BYTES = 8_000_000
_TIMEOUT = 30

# Abaixo disso o arquivo mudou de formato (hoje são 215 códigos e 67 DDDs):
# melhor falhar com o código 2 do que listar centenas de "diferenças".
_MIN_CODES = 150
_MIN_AREAS = 50

# Território do libphonenumber para serviços globais (800, 882 etc.), que o
# ``pybrdocs.ddi`` recusa de propósito (ver o docstring dele).
_GLOBAL_SERVICES_ID = "001"

OFFICIAL_CHECKS = (
    "DDI: lista da UIT (Anexo ao Boletim Operacional), "
    "https://www.itu.int/pub/T-SP-E.164D. Última conferência oficial: "
    "edição de 15/12/2016.",
    "DDD: Plano Geral de Códigos Nacionais da Anatel, "
    "https://informacoes.anatel.gov.br/paineis/areas-tarifarias/codigos-nacionais. "
    "Última conferência oficial: Resolução 749/2022.",
)


class Difference(NamedTuple):
    """Resultado da comparação de uma tabela: códigos de cada lado só."""

    table: str
    only_in_pybrdocs: tuple[str, ...]
    only_in_source: tuple[str, ...]

    @property
    def has_changes(self) -> bool:
        """Diz se há algum código de um lado só."""
        return bool(self.only_in_pybrdocs or self.only_in_source)


class SourceError(Exception):
    """A fonte não pôde ser baixada ou não tem o formato esperado."""


def fetch(url: str) -> str:
    """Baixa um texto por HTTPS, com tempo e tamanho limitados.

    Args:
        url: Endereço ``https://``.

    Returns:
        O conteúdo decodificado como UTF-8.

    Raises:
        SourceError: Se o endereço não for HTTPS, a rede falhar ou o arquivo
            passar de ``_MAX_BYTES``.
    """
    if not url.startswith("https://"):
        raise SourceError("só endereços https:// são aceitos")
    try:
        with urllib.request.urlopen(url, timeout=_TIMEOUT) as response:  # noqa: S310
            data = response.read(_MAX_BYTES + 1)
    except OSError as error:
        raise SourceError(f"falha ao baixar {url}: {error}") from error
    if len(data) > _MAX_BYTES:
        raise SourceError(f"{url} passou de {_MAX_BYTES} bytes")
    return data.decode("utf-8", errors="replace")


def parse_calling_codes(xml_text: str) -> set[str]:
    """Extrai os códigos de país do ``PhoneNumberMetadata.xml``.

    Args:
        xml_text: Conteúdo do arquivo.

    Returns:
        Os valores de ``countryCode`` dos territórios, sem os serviços globais
        (território ``001``).

    Raises:
        SourceError: Se o XML for inválido.
    """
    try:
        # Fonte fixa (repositório do Google); sem entidades externas no expat.
        root = ET.fromstring(xml_text)  # noqa: S314
    except ET.ParseError as error:
        raise SourceError("o XML do libphonenumber é inválido") from error
    return {
        code
        for territory in root.iter("territory")
        if territory.get("id") != _GLOBAL_SERVICES_ID
        and (code := territory.get("countryCode"))
    }


def parse_area_codes(geo_text: str) -> set[str]:
    """Extrai os DDDs das linhas ``55DD...|local`` do arquivo de geocodificação.

    Args:
        geo_text: Conteúdo de ``geocoding/pt/55.txt``.

    Returns:
        Os DDDs de 2 dígitos que aparecem como prefixo.
    """
    return set(re.findall(r"^55(\d\d)\d*\|", geo_text, flags=re.MULTILINE))


def local_ddi_codes() -> set[str]:
    """DDIs da tabela do pybrdocs, pela API pública (``ddi.is_valid``)."""
    from pybrdocs import ddi

    return {str(code) for code in range(1, 1000) if ddi.is_valid(str(code))}


def local_ddd_codes() -> set[str]:
    """DDDs da tabela do pybrdocs, pela API pública (``ddd.is_valid``)."""
    from pybrdocs import ddd

    return {str(code) for code in range(10, 100) if ddd.is_valid(str(code))}


def compare(table: str, ours: set[str], source: set[str]) -> Difference:
    """Compara os códigos do pybrdocs com os da fonte.

    Args:
        table: Nome da tabela, para o relatório.
        ours: Códigos do pybrdocs.
        source: Códigos da fonte.

    Returns:
        Os códigos que existem de um lado só, em ordem numérica.
    """
    return Difference(
        table,
        tuple(sorted(ours - source, key=int)),
        tuple(sorted(source - ours, key=int)),
    )


def render_report(differences: Sequence[Difference]) -> str:
    """Monta o relatório em Markdown, pronto para o corpo de uma issue."""
    lines = ["# Conferência de DDI e DDD", ""]
    for item in differences:
        if not item.has_changes:
            lines.append(f"- **{item.table}**: sem diferenças.")
            continue
        lines.append(f"- **{item.table}**: diferenças encontradas.")
        if item.only_in_source:
            lines.append(
                f"  - só na fonte (falta no pybrdocs): {', '.join(item.only_in_source)}"
            )
        if item.only_in_pybrdocs:
            gone = ", ".join(item.only_in_pybrdocs)
            lines.append(f"  - só no pybrdocs (sumiu da fonte): {gone}")
    lines += [
        "",
        "Fonte comparada: libphonenumber (secundária, não oficial).",
        "Confira também, à mão, com a fonte oficial:",
        *(f"- {check}" for check in OFFICIAL_CHECKS),
    ]
    return "\n".join(lines) + "\n"


def run(meta_xml: str, geo_text: str) -> tuple[str, int]:
    """Compara as duas tabelas e devolve o relatório e o código de saída.

    Args:
        meta_xml: Conteúdo do ``PhoneNumberMetadata.xml``.
        geo_text: Conteúdo do ``55.txt``.

    Returns:
        ``(relatório, código)``: 0 sem diferenças, 1 com diferenças.

    Raises:
        SourceError: Se a fonte tiver poucos códigos (formato mudou).
    """
    source_ddi = parse_calling_codes(meta_xml)
    source_ddd = parse_area_codes(geo_text)
    if len(source_ddi) < _MIN_CODES or len(source_ddd) < _MIN_AREAS:
        raise SourceError("a fonte tem códigos de menos: o formato pode ter mudado")
    differences = [
        compare("DDI", local_ddi_codes(), source_ddi),
        compare("DDD", local_ddd_codes(), source_ddd),
    ]
    return render_report(differences), int(any(d.has_changes for d in differences))


def main(argv: Sequence[str] | None = None) -> int:
    """Ponto de entrada: lê os argumentos, roda a conferência e imprime."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--meta", type=Path, help="PhoneNumberMetadata.xml local")
    parser.add_argument("--geo", type=Path, help="geocoding/pt/55.txt local")
    args = parser.parse_args(argv)
    try:
        meta = args.meta.read_text("utf-8") if args.meta else fetch(META_URL)
        geo = args.geo.read_text("utf-8") if args.geo else fetch(GEO_URL)
        report, code = run(meta, geo)
    except (SourceError, OSError) as error:
        print(f"erro: {error}", file=sys.stderr)
        return 2
    print(report)
    return code


if __name__ == "__main__":
    sys.exit(main())
