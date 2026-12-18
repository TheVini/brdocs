# pybrdocs

> 🇧🇷 [Leia em português](README.md). This is a translation of the Portuguese
> README, which is the reference: if they ever differ, the Portuguese one wins
> (ADR 0040). The project documentation (guide, ADRs, docstrings) is in
> Portuguese only.

[![CI](https://github.com/TheVini/pybrdocs/actions/workflows/ci.yml/badge.svg)](https://github.com/TheVini/pybrdocs/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/pybrdocs)](https://pypi.org/project/pybrdocs/)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![Dependencies](https://img.shields.io/badge/dependencies-zero-brightgreen)
![Typed](https://img.shields.io/badge/types-mypy%20strict-blue)
![Coverage](https://img.shields.io/badge/coverage-100%25-brightgreen)
[![MIT License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Documentation](https://img.shields.io/badge/docs-thevini.github.io%2Fpybrdocs-blue)](https://thevini.github.io/pybrdocs/)

Validate, format and generate Brazilian documents: **CPF**, **CNPJ** (including
the new **alphanumeric** format, issued by the Receita Federal since July 2026),
**CEP**, **PIS/PASEP/NIS/NIT**, **vehicle plate** (old and Mercosul),
**RENAVAM**, **CNH**, **CNS**, **voter ID (título de eleitor)**, **certificate
(certidão)** (32-digit registry number), **boleto** (billing and tax/utility
collection), **random Pix key** and the **Pix copy and paste** code (format and
CRC16), **state registration (inscrição estadual)** (some states) and Brazilian
**phone numbers**. It also ships the table of **states (UFs)** (abbreviation,
name, IBGE code, region and neighboring states), computes **national and state
holidays** (some states) from 2003 to 9999, and **business days** (next business
day, add and count, with optional Carnival and Corpus Christi). No dependencies,
typed and tested.

📖 **Full documentation (in Portuguese):** <https://thevini.github.io/pybrdocs/>

```bash
pip install pybrdocs
```

```python
from pybrdocs import cep, cnpj, cpf

cpf.is_valid("158.813.998-03")  # True
cpf.format("15881399803")  # '158.813.998-03'
cnpj.is_valid("12.ABC.345/01DE-35")  # True (alphanumeric, official example)
cnpj.generate(alphanumeric=True)  # fictitious CNPJ for tests
cep.format("01001000")  # '01001-000'
```

## What is supported

| Document | `is_valid` | `format` | `generate` | Notes |
|---|:-:|:-:|:-:|---|
| CPF | ✅ | ✅ | ✅ | Rejects repeated sequences (`111.111.111-11`). |
| Numeric CNPJ | ✅ | ✅ | ✅ | |
| Alphanumeric CNPJ | ✅ | ✅ | ✅ `alphanumeric=True` | Rule of IN RFB 2.229/2024. `is_valid(x, alphanumeric=False)` refuses letters (for systems that are still numeric). |
| CEP | ✅ (format only) | ✅ | | Does not check that the CEP exists. |
| PIS/PASEP/NIS/NIT | ✅ | ✅ | ✅ | Same 11-digit number. **No official source** for the rule was found; checked against `validate-docbr` and `brutils`. |
| Vehicle plate | ✅ (format only) | ✅ | ✅ `mercosul=False` for the old one | Old (`ABC-1234`) and Mercosul (`ABC1D23`), Contran Resolution 969/2022. `to_mercosul` and `to_old` convert between the two. Does not check that the plate exists. |
| RENAVAM | ✅ | ✅ (11 digits, no mask) | ✅ | Denatran Ordinance 27/2013 (modulo 11, weight 9). How remainders 0 and 1 are handled is **not in the ordinance**; checked against `validate-docbr` and `brutils`. Old 9-digit code: pad with leading zeros. |
| CNH (registration number) | ✅ | ✅ (11 digits, no mask) | ✅ | Contran Resolution 886/2021 gives the length and modulo 11, but **not the weights**. The calculation follows `validate-docbr`, including the "discount" of the 2nd digit, which has **no official source**. |
| CNS (National Health Card) | ✅ | ✅ (`000 0000 0000 0000`) | ✅ | Definitive (starts with 1 or 2, based on the PIS) and provisional (7, 8 or 9). The calculation comes from the ANS document "Algoritmos Aplicativo de carga SIB-XML"; the first-digit rule and the mask have **no official source** (they follow `validate-docbr`). |
| Voter ID (título de eleitor) | ✅ | ✅ (`0000 0000 0000`) | ✅ | TSE Resolution 23.659/2021, Art. 36, defines the parts (8 sequential digits, 2 for the state, 2 check digits, modulo 11) but **not the weights**. Follows `brutils`, including the SP and MG exception (remainder 0 becomes check digit 1), which has **no official source**; `validate-docbr` does not apply it. |
| Certificate (certidão), 32-digit registry number | ✅ | ✅<br>`000000.00.00`<br>`.0000.0.00000`<br>`.000.0000000-00` | ✅ | Covers birth, marriage, death and other certificates. The structure comes from CNJ Provision 149/2023, Art. 473 (service code 55 and book type 1 to 7 are checked). The check-digit calculation has **no official source**: it follows `validate-docbr`, the only implementation I found, and was **not checked** against a second library or a real certificate. |
| Billing boleto | ✅ | ✅ (digitable line with mask) | | Digitable line (47 digits) and barcode (44). `is_valid` only checks length and check digits; `boleto.parse(value, reference=date)` reads bank, currency, amount and due date (the due-date factor repeats every 9,000 days, so the reference date picks the cycle). Nothing says whether the boleto exists, is overdue or was paid. Febraban only publishes the standard to its members: the rules come from the Caixa specification, which says it follows it. Collection boletos (utility bills, starting with 8) have their own modulus, in `boleto_arrecadacao`. |
| Collection boleto (`pybrdocs.boleto_arrecadacao`) | ✅ | ✅ (digitable line with mask) | | Utility bills and taxes: digitable line (48 digits) and barcode (44), both starting with 8. `is_valid` checks length, value identifier and check digits (modulus 10 or 11); `parse(value)` reads segment, identifier and amount in reais (only when it is an effective amount). Does not read the due date or the company (they depend on the free field) and does not say whether the boleto exists or was paid. Rules from the public Febraban layout (version 8); the only complete example checked comes from another library. |
| Random Pix key | ✅ (format only) | ✅ (UUID with hyphens, lowercase) | ✅ | DICT UUID (format from the DICT Operational Manual, RFC 4122). Accepts any UUID version and any case. Only this key: CPF and CNPJ have their own modules, and phone and e-mail have no single rule. Does not check that the key exists. |
| Pix copy and paste (`pybrdocs.pix_copia_e_cola`) | | | | Not a document: `is_valid` and `validate` check the BR Code (the text of the Pix QR Code): fields, GUI `br.gov.bcb.pix`, currency `986`, country `BR` and the **CRC16** (CCITT-FALSE), with the examples from the Pix manual as test vectors. Up to 512 characters, printable ASCII only (ADR 0037). Some limits were **written from memory** (EMV). Does not check that the key or the charge exists and does not read the fields. |
| Phone number | ✅ (format only) | ✅ `(11) 99999-9999` (`to_e164` gives `+5511999999999`) | ✅ `mobile=False` for landline | Brazilian numbers only: area code (DDD) from `pybrdocs.ddd`, 9-digit mobile (starts with 9) and 8-digit landline (starts with 2 to 6); `+55` optional. Accepts `(`, `)` and `+`, only here (ADR 0022). Does not cover other countries, `0800`, `4004` or short codes. Rules checked against Anatel Resolution 749/2022; mobile accepts only the 9, although the norm also reserves 7 and 8. Does not check that the line exists. |
| Fictitious names (`pybrdocs.nome`) | | | ✅ `full_name`, `first_name`, `last_name` | Not a document: only generates names for test data, with as many first names and surnames as you want (`full_name(first_names=2, surnames=3)`). Draws from the 200 female names, 200 male names and 200 surnames that are most common in the IBGE 2022 Census. Accents and particles ("dos Santos") were **written from memory**. |
| Masking (`pybrdocs.mascara`) | | | | Not a document: `mask` hides part of a **CPF** or **CNPJ** (`158.813.998-03` becomes `***.813.998-**`) for logs and reports. Does not check the check digits and **does not anonymize**. Pattern with no official source (ADR 0033). |
| Free-text extraction (`pybrdocs.extrair`) | | | | Not a document: `find(text)` finds **CPF**, **CNPJ** (including alphanumeric) and **CEP** inside a text, with the position of each. Returns only those with a correct check digit (CEP: only with the hyphen) that are not inside a longer number. Text of up to 1,000,000 characters (ADR 0034). Does not check that the document exists. |
| State registration (inscrição estadual) | ✅ | ✅ (state mask) | ✅ | **All 27 states**; the state is required and passed by name only (`is_valid(value, uf="SP")`), and a state with no rule raises `ValueError`. BA accepts 8 or 9 digits, RN 9 or 10, PE the e-Fisco (9) and the old CACEPE (14), and RO and TO also the old format. Rules from the Sintegra scripts (and, in GO, from the state tax office), with gaps flagged (RJ and DF have no legible official script; MG, SP, BA, GO, PE, AM, MA, MT, MS, PB, RN, TO, RR and AP have gaps). Numeric registrations only (not the SP rural producer one). |

## States (reference data)

The `uf` module has the 27 states, built in and with no network access, with
data from IBGE (codes and regions from the localities API; neighbors computed
from the official territorial mesh, checked on 2026-12-16):

```python
from pybrdocs import uf

uf.get(
    "Sao Paulo"
)  # UF(abbreviation='SP', name='São Paulo', ibge_code=35, region='Sudeste')
uf.get(53).abbreviation  # 'DF' (IBGE code)
uf.neighbors("DF")  # ('GO', 'MG'): states that share a border
uf.is_valid("rj")  # True: it is a state abbreviation
uf.ABBREVIATIONS  # the 27 abbreviations, in alphabetical order
```

`get` accepts an abbreviation, a name (with or without accents) or an IBGE code
and raises `ValueError` if nothing matches. Municipalities are not included yet;
streets and CEPs are out of scope.

## Phone: country code (DDI)

`ddi.countries` tells which country or territory a country code belongs to
(ITU-T Recommendation E.164); `ddi.is_valid` and `ddi.validate` check that the
code exists:

```python
from pybrdocs import ddi

ddi.countries("55")  # ('Brasil',)
ddi.countries("7")  # ('Rússia', 'Cazaquistão'): shared code
ddi.is_valid("+55")  # False: pass it without the "+" (strict input)
```

Country codes only: global service codes (800, 870, 881...) are refused. The
names (in Portuguese) come from Unicode CLDR and the split into territories from
`libphonenumber`; the codes were checked against the ITU list of December 2016
(later changes were not checked).

## Phone: area code (DDD)

`ddd.ufs` tells which state a DDD is used in; `ddd.is_valid` and `ddd.validate`
check that the code exists in the Anatel plan (67 codes):

```python
from pybrdocs import ddd

ddd.ufs("11")  # ('SP',)
ddd.ufs("61")  # ('DF', 'GO'): Brasília and the surrounding area in Goiás
ddd.ufs("42")  # ('PR', 'SC'): Porto União (SC) uses the Paraná code
ddd.is_valid("20")  # False, code not in use
```

It does not list the municipalities of each DDD (there are over 5,500 and they
change when Anatel revises the plan). The table by state was written from memory
and then checked, municipality by municipality, against the National Code Plan
of Anatel Resolution 749/2022: the 67 codes and their states match. That version
of the plan was republished later and the republication was not checked; new
codes or changes after 2022 may be missing.

## Months: Portuguese and English

The `meses` module translates the name of a month between Portuguese and English
and gives the abbreviation. It accepts the number, the name or the abbreviation,
in both languages, ignoring case and with or without accents.

```python
from pybrdocs import meses

meses.name("March")  # 'março'
meses.name("marco", lang="en")  # 'March'
meses.abbreviation("setembro")  # 'set'
meses.abbreviation(9, lang="en")  # 'Sep'
meses.abbreviation(
    "maio", abnt=True
)  # 'maio' (ABNT NBR 6023: jan., fev., ..., maio, ...)
meses.number("Dec.")  # 12
meses.is_valid("fevereiro de 2026")  # False
```

| No. | Portuguese | English | Abbr. pt | Abbr. en | ABNT pt | ABNT en |
|--:|---|---|---|---|---|---|
| 1 | janeiro | January | jan | Jan | jan. | Jan. |
| 2 | fevereiro | February | fev | Feb | fev. | Feb. |
| 3 | março | March | mar | Mar | mar. | Mar. |
| 4 | abril | April | abr | Apr | abr. | Apr. |
| 5 | maio | May | mai | May | maio | May |
| 6 | junho | June | jun | Jun | jun. | June |
| 7 | julho | July | jul | Jul | jul. | July |
| 8 | agosto | August | ago | Aug | ago. | Aug. |
| 9 | setembro | September | set | Sep | set. | Sept. |
| 10 | outubro | October | out | Oct | out. | Oct. |
| 11 | novembro | November | nov | Nov | nov. | Nov. |
| 12 | dezembro | December | dez | Dec | dez. | Dec. |

The three-letter abbreviations follow common usage (the `%b` of `strftime`); the
ABNT ones come from Annex A of NBR 6023:2025, which is paid: the Portuguese was
checked against a copy published by a university, but part of the English
(`Jan.`, `May`, `June`, `July`, `Oct.`, `Dec.`) was written **from memory**. An
unrecognized month raises `ValueError` (in practice `InvalidFormat`), without
repeating the value in the message.

### National and state holidays

`pybrdocs.feriados` is not a document: it computes by rule (the law and Easter)
the national holidays of any year from **2003 to 9999**, with no table and no
network.

```python
from datetime import date

from pybrdocs import feriados

feriados.is_holiday(date(2026, 4, 3))  # True (Good Friday)
feriados.holidays(2026)  # 10 holidays, each a Holiday(date, name)
feriados.easter(2026)  # datetime.date(2026, 4, 5)
feriados.is_holiday(date(2026, 9, 20), uf="RS")  # True (state holiday)
```

**Future years assume today's law**: if a law creates or changes a holiday, a
new version changes the answer (like November 20, national since 2024). Carnival
and Corpus Christi are optional days off, not federal holidays, and are not
included. With `uf=` the state holidays are included, for now of **AC, AM, BA,
CE, DF, ES, GO, MA, MG, MS, PA, PB, PE, PI, RJ, RN, RO, RS, SC, SE and SP**
(the other states will come gradually; a state with no rule raises
`ValueError`). Municipal holidays are left out.

## How the API behaves

- **`is_valid(value)`** returns `True` or `False` and **never raises**, not even
  for `None` or numbers. It accepts input with or without a mask, spaces and,
  for CNPJ, lowercase letters. For safety, it refuses any other character (HTML,
  line breaks, labels such as `"CPF: "`) and inputs longer than 64 characters.
- **`validate(value)`** returns the number without a mask or raises an exception
  that says why (`InvalidLength`, `InvalidFormat` or `InvalidChecksum`, from
  `pybrdocs.exceptions`, all `ValueError`). Useful for better messages in forms.
- **`format(value)`** returns the standard mask. It raises `ValueError` if the
  length is wrong and `TypeError` if it does not receive a `str`. It only checks
  the length: call `is_valid` first if you need that. For CNPJ, letters in the
  last 2 characters (the check digits) raise `InvalidFormat` (`ValueError`)
  since 0.4.0.
- **`generate(masked=False, rng=None)`** creates valid numbers for tests. Pass
  `rng=random.Random(42)` for reproducible results.

Every document follows the same contract, `pybrdocs.types.Document`, so you can
write generic, typed code:

```python
from pybrdocs.types import Document


def normalizar(doc: Document, valor: str) -> str | None:
    return doc.format(valor) if doc.is_valid(valor) else None
```

```python
try:
    cpf.format("123")
except ValueError as erro:
    print(erro)  # CPF deve ter 11 dígitos, mas a entrada tem 3.
```

(The library's own error messages are in Portuguese.)

## Command line

The package installs the `pybrdocs` command (it also works as
`python -m pybrdocs`), in the form `pybrdocs <document> <command> [values]`.
Help and messages are in Portuguese by default (so existing scripts keep
working); use `--lang en` or the `PYBRDOCS_LANG=en` environment variable for
English (the flag wins over the variable; the system locale is never used). The
commands are `validar`, `formatar` and `gerar`, with the English aliases
`validate`, `format` and `generate`, plus `--quiet`, `--mask`, `--seed`,
`--count` and `--alphanumeric`.

```bash
pybrdocs --lang en cpf validate 158.813.998-03    # prints "valid", exit 0
pybrdocs --lang en cpf validate 123               # invalid: wrong length (exit 1)
pybrdocs cnpj formatar 12abc34501de35             # 12.ABC.345/01DE-35
pybrdocs --lang en cpf generate -n 3 --mask --seed 7   # 3 masked, reproducible CPFs
cat cpfs.txt | PYBRDOCS_LANG=en pybrdocs cpf validate -q   # reads one value per line
```

The `inscricao_estadual` document also takes a required `--uf` (alias `--state`):
`pybrdocs --lang en inscricao_estadual validate --uf SP 110.042.490.114`. A
missing or unknown state is incorrect usage (exit 2); the help notes that some
states' rules have gaps in the official source. See
[ADR 0028](docs/adr/0028-cli-inscricao-estadual.md).

The `dias_uteis` group (business days) takes ISO dates (`YYYY-MM-DD`): `check`
(also `verificar`; exit 1 if any date is not a business day), `next`,
`add --days N` (-10000 to 10000) and `count START END`, with `--uf` (adds that
state's holidays) and `--optional-days` (Carnival and Corpus Christi). An
invalid date, or one outside 2003 to 9999, is incorrect usage (exit 2). See
[ADR 0029](docs/adr/0029-cli-dias-uteis.md).

```bash
pybrdocs --lang en dias_uteis check 2026-04-03                 # not a business day (exit 1)
pybrdocs --lang en dias_uteis add --days 5 --uf SP 2026-04-02  # 2026-04-10
pybrdocs --lang en dias_uteis count --optional-days 2026-02-01 2026-03-01   # 18
```

The `mascara` group (`mask`, also `mascarar`) hides part of a CPF or CNPJ, and
the `extrair` group (`find`, also `achar`) finds CPF, CNPJ and CEP in free text
taken from the arguments, `--file` or standard input (up to 1,000,000
characters). The output is tab-separated `kind`, `value`, `start`, `end`, or a
JSON list with `--json`; `--mask` masks the CPF and CNPJ found. `find` exits 1
when nothing is found (like `grep`) and 2 when the text is too long or the file
cannot be read. What it finds is personal data: the CLI only writes it to the
output, and handling it is up to the caller. See
[ADR 0035](docs/adr/0035-cli-mascara-e-extrair.md).

```bash
pybrdocs mascara mascarar 158.813.998-03            # ***.813.998-**
pybrdocs extrair achar --mask --json --file notes.txt
echo "CEP 01001-000" | pybrdocs extrair achar       # cep<TAB>01001-000<TAB>4<TAB>13
```

The `boleto parse` command (also `interpretar`) prints bank, currency, amount
and due date, tab-separated or as one JSON object per line with `--json`. The
due-date factor repeats every 9,000 days, so `--reference YYYY-MM-DD` picks the
cycle; **without it, today's date is used** (pass the date for a result that
does not change with the day). `pix_copia_e_cola validate` (also `validar`)
checks the format and CRC16 of the Pix copy-and-paste code (up to 512
characters; quote it because of the spaces; with no arguments it reads one code
per line from standard input) and exits 1 if any is invalid. See
[ADR 0038](docs/adr/0038-cli-boleto-e-pix.md).

The `boleto_arrecadacao` document (48-digit line or 44-digit barcode) has `validate`,
`format` and `parse` (also `validar`, `formatar`, `interpretar`); `parse` prints
segment, value id and amount (tab-separated or JSON) and has no `--reference`,
because it does not read a due date. See [ADR 0042](docs/adr/0042-cli-boleto-de-arrecadacao.md).

```bash
pybrdocs boleto interpretar --referencia 2026-12-18 "10499.00127 00200.001287 70000.000128 1 10990000016000"
# 104<TAB>9<TAB>160.00<TAB>2025-06-01
pybrdocs boleto_arrecadacao interpretar "84670000000-9 10991042202-0 31231000000-4 00000054321-5"
# 4<TAB>6<TAB>10.99
pybrdocs pix_copia_e_cola validar "$CODE"         # valid
```

Exit codes: **0** all good, **1** some value invalid, **2** incorrect usage
(same in both languages). The output never echoes the input value (privacy). In
English the reason is only a category (`wrong length`, `wrong check digit`,
`invalid format`); the Portuguese text keeps the full message. See
[ADR 0025](docs/adr/0025-linha-de-comando.md) and
[ADR 0026](docs/adr/0026-cli-bilingue.md), or run `pybrdocs --lang en --help`.

## Examples

The [`examples/`](examples/) folder has ready-made scripts: validating a form,
cleaning a spreadsheet column of CNPJs, generating test data, using it with
pandas, PySpark, Great Expectations and Pydantic, and the before and after of
the alphanumeric CNPJ.

## Limitations (stated openly)

- **CEP**: format only. Knowing whether it exists requires querying the Correios
  or an API.
- **Plate**: format only. It does not say whether the plate exists or which
  vehicle it belongs to.
- **CPF**: the check-digit algorithm itself does not detect every typing error.
  A swapped digit in the base can, rarely, produce another valid CPF.
- **Leading zero**: a CPF, CNPJ or CEP read as a number (spreadsheet, pandas)
  loses its zero and is refused on purpose. Read the column as text; the
  [guide](https://thevini.github.io/pybrdocs/guia/) (in Portuguese) shows how to
  recover it with `zfill`.
- **Names**: `pybrdocs.nome` only generates; it does not validate names. The
  draw is uniform (it does not follow real frequency) and any common name may
  coincide with a real person's. Use it only in tests.
- **Holidays**: national, and state holidays of AC, AM, BA, CE, DF, ES, GO, MA,
  MG, MS, PA, PB, PE, PI, RJ, RN, RO, RS, SC, SE and SP, from 2003 to 9999.
  Future years follow the law in force when the version was released.
- **`generate`** is not cryptographically secure (and does not need to be) and
  may, by chance, generate the number of a real person or company. Use it only
  in tests.

## Privacy (LGPD)

The library does not log, print or send any data. Error messages do not repeat
the number received, to avoid leaking data into logs. To show a CPF or CNPJ in a
log or report, use `pybrdocs.mascara.mask` (`'***.813.998-**'`); this reduces
exposure but does not anonymize.

When opening an issue or writing tests, **do not use real CPF, CNPJ or other
numbers**: generate examples with `generate` and a fixed seed. For use in
companies (license, hashes, attestations and SBOM), see
[`SECURITY.md`](SECURITY.md#para-quem-usa-em-empresas-registros-de-artefatos).

## Security

Strict input, no ReDoS, no I/O and no dependencies; CI runs `pip-audit`,
`zizmor` and the bandit rules. **Tip:** store the result of `format(...)`, not
the text the user typed. Details and how to report a flaw in
[`SECURITY.md`](SECURITY.md) (in Portuguese).

## Official sources

- [Questions and answers on the alphanumeric CNPJ, Receita Federal](https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/perguntas-e-respostas/cnpj/cnpj-alfanumerico.pdf)
- [Check-digit calculation of the alphanumeric CNPJ, Serpro](https://serpro.gov.br/menu/noticias/videos/calculodvcnpjalfanaumerico.pdf)
- [Contran Resolution 969/2022 (plates)](https://www.gov.br/transportes/pt-br/assuntos/transito/conteudo-contran/resolucoes/resolucao9692022.pdf/@@display-file/file) and [its annexes](https://www.gov.br/transportes/pt-br/assuntos/transito/conteudo-contran/resolucoes/resolucao9692022anexos.pdf/@@display-file/file)
- [Denatran Ordinance 27/2013 (11-digit RENAVAM)](https://www.normasbrasil.com.br/norma/portaria-27-2013_250594.html)
- [SIB-XML loading application algorithms, ANS (CNS)](https://www.gov.br/ans/pt-br/arquivos/assuntos/espaco-da-operadora-de-plano-de-saude/aplicativos-ans/sib/sibalgoritmosxml1002072026.pdf)
- [TSE Resolution 23.659/2021 (voter ID), Art. 36](https://www.tse.jus.br/legislacao/compilada/res/2021/resolucao-no-23-659-de-26-de-outubro-de-2021)
- [CNJ Provision 149/2023, Art. 473 (certificate registry number)](https://www.legjur.com/legislacao/art/out_2026020900001492023-473)
- [Billing barcode specification, Caixa (Febraban standard)](https://tdn.totvs.com.br/download/attachments/271849056/EspecificacaoCodBarrasCobranca_11posicoes_NN.pdf)
- [DICT Operational Manual, Banco Central (random Pix key)](https://www.bcb.gov.br/content/estabilidadefinanceira/pix/Regulamento_Pix/versoes_futuras/X_ManualOperacionaldoDICT-versao8-5.pdf)
- [IBGE localities API (states)](https://servicodados.ibge.gov.br/api/v1/localidades/estados) and [IBGE territorial mesh (neighbors)](https://servicodados.ibge.gov.br/api/v3/malhas/paises/BR?intrarregiao=UF&formato=application/json&qualidade=maxima)
- [State registration check scripts, Sintegra](http://www.sintegra.gov.br/)
- [Names in Brazil, 2022 Census, IBGE (fictitious names)](https://censo2022.ibge.gov.br/nomes/nota_tecnica/notatecnica.pdf)
- [Law 662/1949](https://www.planalto.gov.br/ccivil_03/leis/l0662.htm) (wording from [Law 10.607/2002](https://www.planalto.gov.br/ccivil_03/leis/2002/l10607.htm)), [Law 6.802/1980](https://www.planalto.gov.br/ccivil_03/leis/l6802.htm), [Law 9.093/1995](https://www.planalto.gov.br/ccivil_03/leis/l9093.htm) and [Law 14.759/2023](https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2023/lei/l14759.htm) (national holidays); constitutions of Bahia (art. 6, § 3), Minas Gerais (art. 256) and Rio Grande do Sul (art. 6, sole paragraph) and [São Paulo state Law 9.497/1997](https://www.al.sp.gov.br/repositorio/legislacao/lei/1997/compilacao-lei-9497-05.03.1997.html) (state holidays)
- [Contran Resolution 886/2021 (CNH), Art. 4](https://www.gov.br/transportes/pt-br/assuntos/transito/conteudo-contran/resolucoes/Resolucao8862021F.pdf/@@display-file/file)

## Quality

Every rule has test vectors taken from the official source. Besides unit tests,
the project uses property-based tests (hypothesis), mutation tests (mutmut),
type tests (mypy and pyright in strict mode), doctests and tests of the
installed package. Validating a CPF takes about 4 µs. Details in
[`docs/arquitetura.md`](docs/arquitetura.md) (Portuguese).

## Versions and compatibility

`pybrdocs` follows [Semantic Versioning](https://semver.org/). No function
disappears or changes behavior without first emitting a `DeprecationWarning` for
a period, saying what to use instead. While the version is `0.x`, pin the minor
(`pybrdocs>=0.6,<0.7`). The full rules are in
[`VERSIONAMENTO.md`](VERSIONAMENTO.md), and what changed in each version, in
[`CHANGELOG.md`](CHANGELOG.md) (both in Portuguese).

## Contributing

Contributions are welcome! See [`CONTRIBUTING.md`](CONTRIBUTING.md) and the
[Code of Conduct](CODE_OF_CONDUCT.md). To report a security flaw, see
[`SECURITY.md`](SECURITY.md). Docs and code comments are in Portuguese (code
names are in English).

```bash
pip install -e ".[dev]"
pytest  # tests, doctests and examples, with coverage
ruff check .
mypy && pyright
```

[MIT](LICENSE) license.

## Author

Created by Vinicius. Connect on [LinkedIn](https://www.linkedin.com/in/vinicius-g-9364885a/).
