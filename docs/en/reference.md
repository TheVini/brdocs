# API reference (English)

The full reference is generated from the code's docstrings, which are written
in **Portuguese** (the reference text; ADR 0043): see the
[Portuguese reference](../referencia.md). This page is an English index of what
is public. Anything not listed here is not public API (see
[`VERSIONAMENTO.md`](https://github.com/TheVini/pybrdocs/blob/main/VERSIONAMENTO.md),
in Portuguese).

Every document module has the same small API: `is_valid` (returns `bool`, never
raises), `validate` (returns the digits without mask, or raises) and `format`
(raises `ValueError` subclasses, and `TypeError` for non-`str`); many also have
`generate` (test data only).

## Documents

| Module | Functions | What it is |
|---|---|---|
| `cpf` | `is_valid`, `validate`, `format`, `generate` | Individual taxpayer number |
| `cnpj` | `is_valid`, `validate`, `format`, `generate` | Company number, numeric and alphanumeric |
| `cep` | `is_valid`, `validate`, `format` | Postal code (format only) |
| `pis` | `is_valid`, `validate`, `format`, `generate` | PIS/PASEP/NIS/NIT |
| `placa` | `is_valid`, `validate`, `format`, `generate`, `to_mercosul`, `to_old` | Vehicle plate |
| `renavam` | `is_valid`, `validate`, `format`, `generate` | Vehicle registry number |
| `cnh` | `is_valid`, `validate`, `format`, `generate` | Driver's license registry number |
| `cns` | `is_valid`, `validate`, `format`, `generate` | National Health Card |
| `titulo_eleitor` | `is_valid`, `validate`, `format`, `generate` | Voter ID |
| `certidao` | `is_valid`, `validate`, `format`, `generate` | Civil registry certificate (32 digits) |
| `boleto` | `is_valid`, `validate`, `format`, `parse` | Billing boleto (`parse` returns `BoletoInfo`) |
| `boleto_arrecadacao` | `is_valid`, `validate`, `format`, `parse` | Collection boleto, 48 digits (`parse` returns `ArrecadacaoInfo`) |
| `pix_aleatoria` | `is_valid`, `validate`, `format`, `generate` | Random Pix key (UUID) |
| `pix_copia_e_cola` | `is_valid`, `validate` | Pix copy and paste (BR Code): format and CRC16 |
| `inscricao_estadual` | `is_valid`, `validate`, `format`, `generate` | State registration; the `uf=` argument is required |
| `telefone` | `is_valid`, `validate`, `format`, `generate`, `to_e164` | Brazilian phone numbers |

## Not documents

| Module | Functions | What it is |
|---|---|---|
| `ddi` | `is_valid`, `validate`, `countries` | Country calling codes (lookup table) |
| `ddd` | `is_valid`, `validate`, `ufs` | Area codes (lookup table) |
| `uf` | `get`, `is_valid`, `neighbors`, `UF` | The 27 states (IBGE data) |
| `meses` | `name`, `abbreviation`, `number`, `is_valid` | Month names, Portuguese and English |
| `mascara` | `mask` | Hides part of a CPF or CNPJ (does not anonymize) |
| `extrair` | `find`, `Match` | Finds CPF, CNPJ and CEP in free text |
| `feriados` | `holidays`, `is_holiday`, `easter`, `Holiday` | National and state holidays, by rule |
| `dias_uteis` | `is_business_day`, `next_business_day`, `add_business_days`, `count_business_days` | Business days |
| `nome` | `first_name`, `last_name`, `full_name` | Fake names for tests |

## Types and exceptions

- `pybrdocs.types.Document` and `GeneratableDocument`: the contract every
  document follows, for typed generic code.
- `pybrdocs.exceptions.ValidationError` (a `ValueError`), with
  `InvalidFormat`, `InvalidLength` and `InvalidChecksum`.

For the signatures and parameters of each function, see the
[Portuguese reference](../referencia.md) (the signatures are in English; only
the descriptions are in Portuguese) or run `help(pybrdocs.cpf)`.
