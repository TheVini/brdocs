# Usage guide (English)

> English translation of the [Portuguese guide](../guia.md), which is the
> reference text (ADR 0043). Links to the algorithm pages and ADRs lead to
> pages in Portuguese.

Every document is a module with the same API: `is_valid`, `format` and, when it
makes sense, `generate`.

```python
from datetime import date

from pybrdocs import (
    boleto,
    boleto_arrecadacao,
    cep,
    certidao,
    cnh,
    cnpj,
    cns,
    cpf,
    feriados,
    inscricao_estadual,
    pis,
    pix_aleatoria,
    placa,
    renavam,
    titulo_eleitor,
)
```

## Validate: `is_valid`

Returns `True` or `False` and **never raises**, not even for `None` or numbers.
That makes it fit directly in filters and validators.

```python
cpf.is_valid("158.813.998-03")  # True
cpf.is_valid("15881399803")  # True, without mask
cpf.is_valid(" 158 813 998 03 ")  # True, with spaces
cpf.is_valid("158.813.998-04")  # False, wrong check digit
cpf.is_valid("111.111.111-11")  # False, repeated sequence
cpf.is_valid(None)  # False

cnpj.is_valid("12.ABC.345/01DE-35")  # True, alphanumeric
cnpj.is_valid("12abc34501de35")  # True, lowercase is accepted
cnpj.is_valid("88.447.294/0557-13")  # True, numeric

cep.is_valid("01001-000")  # True (format only)

pis.is_valid("158.81399.86-6")  # True (PIS, PASEP, NIS and NIT)

placa.is_valid("ABC-1234")  # True, old pattern
placa.is_valid("abc1c34")  # True, Mercosur (format only)

renavam.is_valid("52601815907")  # True
renavam.is_valid("609142720".zfill(11))  # True: old 9-digit code

cnh.is_valid("158 813 998 30")  # True (CNH registry number)

cns.is_valid("158 8139 9869 0000")  # True (National Health Card)
titulo_eleitor.is_valid("6908 4709 2828")  # True (voter ID)
certidao.is_valid("10453901552013100012021000012321")  # True (32 digits)
boleto.is_valid("10499.00127 00200.001287 70000.000128 1 10990000016000")  # True
# Amount and due date: the reference date picks the cycle of the factor (ADR 0036)
boleto.parse("10499001270020000128770000000128110990000016000", reference=date.today())
# Collection boleto (utility bills and taxes, 48 digits, starts with 8): own module
boleto_arrecadacao.is_valid(
    "84670000000-9 10991042202-0 31231000000-4 00000054321-5"
)  # True
boleto_arrecadacao.parse(
    "84670000000109910422023123100000000000054321"
).amount  # Decimal('10.99')
pix_aleatoria.is_valid("123e4567-e12b-12d1-a456-426655440000")  # True
# State registration: the UF is required and only accepted by keyword
inscricao_estadual.is_valid("110.042.490.114", uf="SP")  # True
```

## Reference data: states (UFs)

The `uf` module has the table of the 27 states, built in and offline (ADR 0017):

```python
from pybrdocs import uf

uf.get(
    "Sao Paulo"
)  # UF(abbreviation='SP', name='São Paulo', ibge_code=35, region='Sudeste')
uf.neighbors("DF")  # ('GO', 'MG'): states that share a border
uf.is_valid("rj")  # True: it is a state abbreviation
```

See the sources and how neighbors were computed in
[UFs and neighbors](../algoritmos/uf.md) (Portuguese).

If any of your systems still stores the CNPJ as a number, use
`cnpj.is_valid(value, alphanumeric=False)` to reject CNPJs with letters until
the migration is done.

### Strict input

The input may only have digits (and letters, in the CNPJ and the plate), spaces,
`.`, `-` and `/`, with at most 64 characters. Anything else makes the input
invalid:

```python
cpf.is_valid("CPF: 158.813.998-03")  # False, has a label
cpf.is_valid("<b>158.813.998-03</b>")  # False, has HTML
cpf.is_valid("158.813.998-03\n")  # False, has a line break
```

!!! tip "Store the result of `format`"
    After validating, store `cpf.format(value)`, not the text the user typed.
    That way the database only has numbers in the standard format.

## Format: `format`

Returns the standard mask. It only checks the length; validate first with
`is_valid` if you need to be sure the number is valid.

```python
cpf.format("15881399803")  # '158.813.998-03'
cnpj.format("12abc34501de35")  # '12.ABC.345/01DE-35'
cep.format("01001000")  # '01001-000'
placa.format("abc1234")  # 'ABC-1234' (Mercosur has no hyphen: 'ABC1C34')
```

!!! warning "CNPJ with a letter in the check digits"
    The last 2 characters of a CNPJ are always numbers. If letters come,
    `cnpj.format` raises `InvalidFormat` (a `ValueError`) since 0.4.0 (in 0.3.x
    it only emitted a `DeprecationWarning`). Validate with `cnpj.is_valid`
    before formatting.

Usage errors raise exceptions with clear messages that never repeat the value
received (so personal data does not leak into logs). The message text is in
Portuguese (the command line has an English mode):

| Situation | Exception | Message (Portuguese) |
|---|---|---|
| Wrong length | `InvalidLength` (a `ValueError`) | `CPF deve ter 11 dígitos, mas a entrada tem 3.` |
| Character not allowed | `InvalidFormat` (a `ValueError`) | `CPF contém caracteres não permitidos; ...` |
| More than 64 characters | `InvalidLength` (a `ValueError`) | `CPF longo demais: ...` |
| Not a `str` | `TypeError` | `CPF deve ser informado como str, não int` |

!!! note
    The exact message text may change between versions. In your code, handle the
    exception **type**, not the message.

## Find out why: `validate`

`is_valid` only says yes or no. To show a better message in a form, use
`validate`: it returns the number without mask, ready to store, or raises an
exception that explains the problem.

```python
from pybrdocs import cpf
from pybrdocs.exceptions import InvalidChecksum, InvalidFormat, InvalidLength

try:
    to_store = cpf.validate("158.813.998-04")
except InvalidLength:
    message = "Missing or extra digits."
except InvalidChecksum:
    message = "Some digit is wrong."
except InvalidFormat:
    message = "Use only numbers, dots and hyphen."
```

| Exception | When |
|---|---|
| `InvalidLength` | Wrong number of digits, or more than 64 characters. |
| `InvalidFormat` | Character not allowed, all digits equal, `00000-000`, or a letter in the CNPJ check digits. |
| `InvalidChecksum` | The format is right, but the check digits do not match. |

All inherit from `pybrdocs.exceptions.ValidationError`, which is a `ValueError`:
`except ValueError` still catches all of them. As with `format`, the value
received never appears in the message, and a non-`str` input raises
`TypeError`. `validate` and `is_valid` always agree: `validate` raises if and
only if `is_valid` returns `False`.

## Generate test data: `generate`

Creates valid numbers for automated tests and fake data.

```python
import random

cpf.generate()  # e.g. '15881399803' (changes on every call)
cpf.generate(masked=True)  # e.g. '698.797.309-17'
cnpj.generate(alphanumeric=True, masked=True)  # e.g. 'X6.RU9.UE7/TUYG-08'

# With a seed the result is always the same: good for tests.
cpf.generate(rng=random.Random(2026))  # '15881399803'
```

The plate comes out in the Mercosur pattern, the only one issued today. For the
old one, use `mercosul=False`:

```python
placa.generate()  # e.g. 'DKQ8U13'
placa.generate(masked=True, mercosul=False)  # e.g. 'DKQ-8139'
```

!!! warning "For tests only"
    The numbers are mathematically valid but random: they may coincide with
    those of a real person or company. The generator is not cryptographically
    secure (and does not need to be).

### Fake names

To build a complete test person, `pybrdocs.nome` draws names among the most
common in the IBGE 2022 Census. Pick how many first names and surnames you want
(1 to 200 each), the sex and whether you want particles such as "dos Santos":

```python
import random

from pybrdocs import cpf, nome

rng = random.Random(2026)
person = {
    "name": nome.full_name(first_names=2, surnames=3, sex="F", rng=rng),
    "cpf": cpf.generate(masked=True, rng=rng),
}
nome.last_name(particles=False)  # e.g. 'Santos'
```

A name is not a document: the module neither validates nor formats names. The
source and what was written from memory are in
[Fake names](../algoritmos/nome.md) (Portuguese).

## Command line

The package installs a `pybrdocs` command (also `python -m pybrdocs`):
`pybrdocs <document> <command> [values]`. Help and messages are in Portuguese
by default (so existing scripts keep working); use `--lang en` or the
`PYBRDOCS_LANG=en` environment variable for English (the flag wins over the
variable; the system locale is never used). The commands are `validar`,
`formatar` and `gerar`, with the English aliases `validate`, `format` and
`generate`, plus `--quiet`, `--mask`, `--seed`, `--count` and `--alphanumeric`.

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
[ADR 0028](https://github.com/TheVini/pybrdocs/blob/main/docs/adr/0028-cli-inscricao-estadual.md).

The `dias_uteis` group (business days) takes ISO dates: `check` (also
`verificar`; exit 1 if any date is not a business day), `next`, `add --days N`
(-10000 to 10000) and `count START END`, with `--uf` and `--optional-days`
(Carnival and Corpus Christi). An invalid date, or one outside 2003 to 9999, is
incorrect usage (exit 2). See [ADR 0029](https://github.com/TheVini/pybrdocs/blob/main/docs/adr/0029-cli-dias-uteis.md).

The `mascara` group (`mask`, also `mascarar`) hides part of a CPF or CNPJ, and the
`extrair` group (`find`, also `achar`) finds CPF, CNPJ and CEP in free text taken
from the arguments, `--file` or standard input (up to 1,000,000 characters). The
output is tab-separated `kind`, `value`, `start`, `end`, or a JSON list with
`--json`; `--mask` masks the CPF and CNPJ found. `find` exits 1 when nothing is
found (like `grep`) and 2 when the text is too long or the file cannot be read.
See [ADR 0035](https://github.com/TheVini/pybrdocs/blob/main/docs/adr/0035-cli-mascara-e-extrair.md).

The `boleto parse` command (also `interpretar`) prints bank, currency, amount
and due date, tab-separated or as one JSON object per line with `--json`;
`--reference YYYY-MM-DD` picks the cycle of the due-date factor (default: today).
`pix_copia_e_cola validate` (also `validar`) checks the Pix copy-and-paste code
(format and CRC16, up to 512 characters). See
[ADR 0038](https://github.com/TheVini/pybrdocs/blob/main/docs/adr/0038-cli-boleto-e-pix.md).

The `boleto_arrecadacao` document (48-digit line or 44-digit barcode) has `validate`,
`format` and `parse` (also `validar`, `formatar`, `interpretar`); `parse` prints
segment, value id and amount (tab-separated or JSON) and has no `--reference`,
because it does not read a due date. See [ADR 0042](https://github.com/TheVini/pybrdocs/blob/main/docs/adr/0042-cli-boleto-de-arrecadacao.md).

Exit codes: **0** all good, **1** some value invalid, **2** incorrect usage
(same in both languages). The output never echoes the input value (privacy). In
English the reason is only a category (`wrong length`, `wrong check digit`,
`invalid format`); the Portuguese text keeps the full message. See
[ADR 0026](https://github.com/TheVini/pybrdocs/blob/main/docs/adr/0026-cli-bilingue.md).

## Convert plates: `to_mercosul` and `to_old`

When an old plate is swapped for a Mercosur one, the 5th character goes from
number to letter: 0 becomes A, 1 becomes B, up to 9, which becomes J (Contran
Resolution 969/2022, Annex II). So the same vehicle can show up with both plates
in different systems. To compare, convert everything to the same pattern:

```python
placa.to_mercosul("ABC-1234")  # 'ABC1C34'
placa.to_mercosul("ABC1C34")  # 'ABC1C34', it already was Mercosur
placa.to_old("ABC1C34")  # 'ABC1234'
placa.to_old("ABC1K34")  # InvalidFormat: Mercosur-origin plate, no old one
```

A way back only exists when the 5th character is between A and J. Both functions
return the plate without hyphen; use `placa.format` to display it.

## Generic, typed code

Every document follows the `pybrdocs.types.Document` contract (and
`GeneratableDocument`, if it generates numbers), so you can write functions that
accept any document, with type checking:

```python
from pybrdocs.types import Document


def normalize(doc: Document, value: str) -> str | None:
    return doc.format(value) if doc.is_valid(value) else None


normalize(cpf, "15881399803")  # '158.813.998-03'
normalize(cnpj, "123")  # None
```

## When the leading zero vanished

CPF, CNPJ, CEP and RENAVAM can start with zero (the old 9-digit RENAVAM gets two
leading zeros when it becomes 11). Spreadsheets and libraries such as pandas read
a column of numbers as integers, and the zero disappears: the CPF `07981933102`
becomes `7981933102`, with 10 digits. `pybrdocs` rejects that value on purpose
(`is_valid` returns `False`, and `validate` raises `InvalidLength`): it cannot
know whether a zero is missing or the user got the number wrong.

The best is to **not let the zero vanish**: read the column as text
(`pd.read_csv(file, dtype=str)` in pandas, or the `csv` module, which always
returns `str`) and never store a document in a numeric database column.

If you only have the number and know the zeros were lost, pad with zeros and
**validate right after**; the check digits catch almost every error:

```python
from pybrdocs import cnpj, cpf

cpf.is_valid(7981933102)  # False: not a str (and the zero is already gone)
cpf.is_valid(str(7981933102).zfill(11))  # True: '07981933102'
cnpj.is_valid(str(2931375858480).zfill(14))  # True: '02931375858480'
```

!!! warning "Only use `zfill` when you are sure of the origin"
    Padding with zeros a value that did *not* lose zeros can turn a wrong number
    into a valid one by coincidence. Prefer fixing how the data is read over
    repairing it afterwards.

## Phone: validate, format and generate

The `telefone` module validates Brazilian numbers (ADR 0022). It accepts `(`, `)`
and `+` in the input, which the other modules do not.

```python
from pybrdocs import telefone

telefone.is_valid("(11) 99999-9999")  # True, mobile
telefone.is_valid("+55 11 3333-4444")  # True, landline, with country code
telefone.is_valid("(11) 7333-4444")  # False: landlines start with 2 to 6
telefone.format("11999999999")  # '(11) 99999-9999'
telefone.to_e164("(11) 3333-4444")  # '+551133334444'
telefone.validate("(20) 99999-9999")  # InvalidFormat: area code that does not exist
telefone.generate(masked=True, rng=random.Random(1))  # test mobile number
telefone.generate(mobile=False)  # test landline
```

Other countries, `0800`, `4004` and short codes (`190`) are left out. The
numbering rules come from Anatel Resolution 749/2022 (see
[how it works](../algoritmos/telefone.md), in Portuguese).

## Phone: country code (DDI)

The `ddi` module is not a document: it is a lookup table (ADR 0017). It has
`is_valid`, `validate` and `countries`, but no `format` or `generate`.

```python
from pybrdocs import ddi

ddi.is_valid("55")  # True
ddi.is_valid("+55")  # False: no "+" (strict input, ADR 0008)
ddi.validate(" 351 ")  # '351'
ddi.countries("55")  # ('Brasil',)
ddi.countries("44")  # ('Reino Unido', 'Guernsey', 'Ilha de Man', 'Jersey')
ddi.countries("800")  # InvalidFormat: global service, not a country
```

`countries` returns a tuple because several countries can share a code (`+1`
covers the United States, Canada and much of the Caribbean). The first is the
code's main country; the others come in alphabetical order. Country names are in
Portuguese. Telling which one a `+1` number belongs to would need the whole
number, which is out of the module's scope.

## Phone: area code (DDD)

The `ddd` module is not a document: it is a lookup table (ADR 0017). It has
`is_valid`, `validate` and `ufs`, but no `format` or `generate`.

```python
from pybrdocs import ddd

ddd.is_valid("11")  # True
ddd.is_valid("(11)")  # False: parentheses are not accepted (strict input)
ddd.validate(" 21 ")  # '21'
ddd.ufs("11")  # ('SP',)
ddd.ufs("61")  # ('DF', 'GO')
ddd.ufs("42")  # ('PR', 'SC'): Porto União (SC) uses the Paraná area code
ddd.ufs("20")  # InvalidFormat: the code is not used in Brazil
```

`ufs` returns a tuple because an area code can cover more than one state: 61 is
used in Brasília and in nearby municipalities of Goiás. The list of
municipalities of each area code is left out on purpose (over 5,500
municipalities, which change when Anatel revises the plan).

## Hide part of the number: `mask`

To show a CPF or CNPJ in a log or report without exposing all of it,
`mascara.mask` hides the ends and keeps the middle. The length decides the
document (11 digits, CPF; 14 characters, numeric or alphanumeric CNPJ).

```python
from pybrdocs import mascara

mascara.mask("158.813.998-03")  # '***.813.998-**'
mascara.mask("12abc34501de35")  # '**.***.345/01DE-**'
mascara.mask("123")  # InvalidLength (without repeating the value)
```

It does not check the check digits and **does not anonymize**: see
[Masking](../algoritmos/mascara.md) (Portuguese).

## Find documents in a text: `find`

To clean data, `extrair.find` looks for CPF, CNPJ (numeric and alphanumeric) and
CEP inside free text and returns each with its position. Only those with correct
check digits are included (the CEP, only with a hyphen).

```python
from pybrdocs import extrair

text = "Cliente 158.813.998-03, CEP 01001-000, protocolo 1.158.813.998-03"
for m in extrair.find(text):
    print(m.kind, m.value, m.start, m.end)
# cpf 158.813.998-03 8 22
# cep 01001-000 28 37  (the protocol, part of a longer number, is left out)
```

The text can have up to 1,000,000 characters; above that, `InvalidLength`. See
[Free text extraction](../algoritmos/extrair.md) (Portuguese).

## Pix copy and paste

`pix_copia_e_cola` checks the BR Code (the text of the Pix QR Code): fields, GUI
`br.gov.bcb.pix`, currency, country and the CRC16. It accepts up to 512
characters and ignores spaces and line breaks at the ends. It is not a document
(no `format` or `generate`) and only checks the format.

```python
from pybrdocs import pix_copia_e_cola

code = (
    "00020126580014br.gov.bcb.pix0136123e4567-e12b-12d1-a456-426655440000"
    "5204000053039865802BR5913Fulano de Tal6008BRASILIA62070503***63041D3D"
)
pix_copia_e_cola.is_valid(code)  # True
pix_copia_e_cola.validate(
    code[:-4] + "0000"
)  # InvalidChecksum: the CRC16 does not match
```

See [Pix copy and paste](../algoritmos/pix_copia_e_cola.md) (Portuguese).

## Months: Portuguese and English

The `meses` module translates the month name between Portuguese and English and
gives the abbreviation. It accepts the number, the name or the abbreviation, in
both languages, ignoring case and with or without accents.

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

The table with the names and abbreviations of the 12 months, in both languages
and in the ABNT form, is in the
[Portuguese guide](../guia.md#meses-portugues-e-ingles). The three-letter
abbreviations follow common usage (`strftime`'s `%b`); the ABNT ones come from
Annex A of NBR 6023:2025, which is paid: the Portuguese was checked against a
copy published by a university, but part of the English (`Jan.`, `May`, `June`,
`July`, `Oct.`, `Dec.`) was written **from memory**. An unrecognized month
raises `ValueError` (in practice `InvalidFormat`), without repeating the value in
the message.

## National and state holidays

`pybrdocs.feriados` is not a document: it computes the national holidays of any
year from 2003 to 9999, by rule (law and Easter), without a table and without
network. With `uf=`, it adds the state's (for now AC, AM, BA, CE, DF, ES, GO, MA,
MG, MS, PA, PB, PE, PI, RJ, RN, RO, RS, SC, SE and SP).

```python
from datetime import date

from pybrdocs import feriados

feriados.is_holiday(date(2026, 11, 20))  # True, since 2024
good_friday = feriados.holidays(2026)[1]
# Holiday(date=datetime.date(2026, 4, 3), name='Paixão de Cristo')
feriados.easter(2026)  # datetime.date(2026, 4, 5)
feriados.is_holiday(date(2026, 7, 9), uf="SP")  # True
feriados.holidays(2002)  # ValueError: outside 2003 to 9999
```

Future years assume today's law: if a law changes a holiday, a new version
changes the answer. Carnival and Corpus Christi are optional days off and are not
included ([details](../algoritmos/feriados.md), in Portuguese).

## Business days

`pybrdocs.dias_uteis` walks and counts business days: Monday to Friday, outside
the holidays of `pybrdocs.feriados` (ADR 0023). It accepts `uf=`, like
`feriados`.

```python
from datetime import date

from pybrdocs import dias_uteis

dias_uteis.is_business_day(date(2026, 4, 3))  # False: Good Friday
dias_uteis.next_business_day(date(2026, 4, 2))  # datetime.date(2026, 4, 6)
dias_uteis.add_business_days(date(2026, 4, 2), 5)  # datetime.date(2026, 4, 10)
dias_uteis.add_business_days(date(2026, 4, 6), -1)  # datetime.date(2026, 4, 2)
dias_uteis.count_business_days(date(2026, 4, 1), date(2026, 5, 1))  # 20
dias_uteis.is_business_day(date(2026, 7, 9), uf="SP")  # False: July 9th
```

`count_business_days` counts from `start` up to `end`, not counting `end`, like
`range`. `add_business_days` walks from -10,000 to 10,000 business days.

Carnival and Corpus Christi are not included by default, because they are not
holidays by federal law, but optional days off. If your case treats them as days
without business hours (banks, for example), pass `optional_days=True`, by name
only, to any of the four functions:

```python
dias_uteis.is_business_day(date(2026, 6, 4))  # True: Corpus Christi
dias_uteis.is_business_day(date(2026, 6, 4), optional_days=True)  # False
dias_uteis.next_business_day(date(2026, 2, 13), optional_days=True)
# datetime.date(2026, 2, 18): Carnival Monday and Tuesday are left out
```

Carnival Monday and Tuesday and Corpus Christi come out of the count; Ash
Wednesday stays a business day (the optional day off only lasts until 2 pm). With
`uf="RJ"`, Carnival Tuesday, which already is a state holiday, is not counted
twice ([ADR 0027](https://github.com/TheVini/pybrdocs/blob/main/docs/adr/0027-dias-uteis-pontos-facultativos.md)).

## Limitations

- **CEP:** format only. Knowing whether a CEP exists requires querying the post
  office or an API, which is outside the library's scope.
- **Plate:** format only. It does not say whether the plate exists or which
  vehicle it belongs to.
- **CPF:** the check digit algorithm itself does not detect every typing error.
  Rarely, a swapped digit produces another valid CPF
  ([details](../algoritmos/cpf.md#limitacao), in Portuguese).
