# pybrdocs

> 🇬🇧 [Read in English](#pybrdocs-english) (below, after the Portuguese text).
> Esta página tem duas partes: português (esta) e inglês (no fim).

Biblioteca Python para **validar, formatar e gerar documentos brasileiros**,
sem nenhuma dependência. Instale e importe `pybrdocs`.

```bash
pip install pybrdocs
```

```python
from pybrdocs import cep, cnpj, cpf

cpf.is_valid("158.813.998-03")  # True
cpf.format("15881399803")  # '158.813.998-03'
cnpj.is_valid("12.ABC.345/01DE-35")  # True (alfanumérico, exemplo oficial da Receita)
cnpj.generate(alphanumeric=True)  # CNPJ fictício, para testes
cep.format("01001000")  # '01001-000'
```

## O que tem

- **Documentos**, cada um num módulo com a mesma API (`is_valid`, `format` e,
  quando faz sentido, `generate`): CPF, CNPJ (numérico e o novo **alfanumérico**,
  que a Receita emite desde julho de 2026), CEP, PIS/PASEP/NIS/NIT, placa de
  veículo (antiga e Mercosul), RENAVAM, CNH, CNS, título de eleitor, certidão,
  boleto (cobrança e arrecadação), chave Pix aleatória, Pix copia e cola (formato e CRC16), inscrição estadual (as 27 UFs) e telefone.
- **Dados de referência**: UFs, DDD, DDI, meses, feriados nacionais e de
  algumas UFs, e dias úteis (com Carnaval e Corpus Christi opcionais). Tudo embutido, sem rede.
- **Nomes fictícios** (`pybrdocs.nome`) para dados de teste. Não é documento.

Também: tipada (`py.typed`, `mypy --strict`), Python 3.10 ou mais novo, sem
I/O, e as mensagens de erro nunca repetem o número recebido (LGPD).

## Linha de comando

O pacote instala o comando `pybrdocs` (e também funciona com
`python -m pybrdocs`), com a forma `pybrdocs <documento> <comando> [valores]`:

```bash
pybrdocs cpf validar 158.813.998-03     # válido (saída 0)
pybrdocs cpf validar 123                # inválido: CPF deve ter 11 dígitos... (saída 1)
pybrdocs cnpj formatar 12abc34501de35   # 12.ABC.345/01DE-35
pybrdocs cpf gerar -n 3 --mascara --semente 7
cat cpfs.txt | pybrdocs cpf validar -q  # sem valores, lê uma linha por valor
```

Comandos: `validar`, `formatar` e `gerar` (`--mascara`, `--semente`, `-n`,
`--alfanumerico` no CNPJ). Códigos de saída: **0** tudo certo, **1** algum valor
inválido, **2** uso incorreto. A saída nunca repete o valor recebido (LGPD).
Documentos: os mesmos que têm `is_valid` e `format`, mais a inscrição estadual,
que exige `--uf` (`pybrdocs inscricao_estadual validar --uf SP 110.042.490.114`;
maiúsculas ou minúsculas; UF ausente ou desconhecida é uso incorreto, saída 2).
Em algumas UFs a regra tem lacunas na fonte oficial (veja a página da inscrição
estadual).

Dias úteis: `pybrdocs dias_uteis <comando> ...`, com datas `AAAA-MM-DD`:
`verificar` (saída 1 se alguma não for dia útil), `proximo`, `somar --dias N`
(de -10000 a 10000) e `contar INÍCIO FIM`. `--uf SP` soma os feriados da UF e
`--facultativos` trata Carnaval e Corpus Christi como dias não úteis. Data
inválida ou fora de 2003 a 9999 sai com 2, sem repetir o valor.

```bash
pybrdocs dias_uteis verificar 2026-04-03          # não é dia útil (saída 1)
pybrdocs dias_uteis somar --dias 5 --uf SP 2026-04-02   # 2026-04-10
pybrdocs dias_uteis contar --facultativos 2026-02-01 2026-03-01   # 18
```

Máscara e extração: `pybrdocs mascara mascarar <valores>` esconde parte de CPF
e CNPJ (`pybrdocs.mascara.mask`) e `pybrdocs extrair achar [texto]` acha CPF,
CNPJ e CEP num texto (`pybrdocs.extrair.find`). O texto vem dos argumentos, de
`--arquivo ARQ` (UTF-8) ou da entrada padrão (até 1.000.000 de caracteres). A
saída é `tipo`, `valor`, `início` e `fim` separados por tabulação, ou uma lista
JSON com `--json`; `--mascara` mascara CPF e CNPJ achados. `achar` sai com **1**
se não achar nada (como o `grep`) e com **2** se o texto for longo demais ou o
arquivo não puder ser lido. Os achados são dado pessoal: a CLI só os escreve na
saída, e o cuidado com eles é de quem chama.

```bash
pybrdocs mascara mascarar 158.813.998-03            # ***.813.998-**
pybrdocs extrair achar --mascara --json --arquivo observacoes.txt
echo "CEP 01001-000" | pybrdocs extrair achar       # cep<TAB>01001-000<TAB>4<TAB>13
```

Boleto e Pix: `pybrdocs boleto interpretar <valores>` (`boleto.parse`) escreve
`banco`, `moeda`, `valor` e `vencimento` separados por tabulação, ou um objeto
JSON por linha com `--json`. O fator de vencimento se repete a cada 9.000 dias,
então `--referencia AAAA-MM-DD` escolhe o ciclo; **sem ela vale a data de hoje**
(passe a data para um resultado que não muda com o dia). `pybrdocs
pix_copia_e_cola validar '<código>'` confere o formato e o CRC16 do Pix copia e
cola, que tem até 512 caracteres (entre aspas, por causa dos espaços; sem
argumentos, lê um código por linha da entrada padrão). Sai com **1** se algum
for inválido.

Boleto de arrecadação: `pybrdocs boleto_arrecadacao <validar|formatar|interpretar>`
aceita a linha de 48 dígitos ou o código de barras de 44; `interpretar` escreve
`segmento`, `identificador` e `valor` (vazio se não houver valor em reais), ou JSON
com `--json`. Não lê vencimento, então não há `--referencia` (ADR 0042).

```bash
pybrdocs boleto interpretar --referencia 2026-12-18 "10499.00127 00200.001287 70000.000128 1 10990000016000"
# 104<TAB>9<TAB>160.00<TAB>2025-06-01
pybrdocs boleto_arrecadacao interpretar "84670000000-9 10991042202-0 31231000000-4 00000054321-5"
# 4<TAB>6<TAB>10.99
pybrdocs pix_copia_e_cola validar "$CODIGO"       # válido
```

Idioma: o padrão é o português. `--lang en` (ou `PYBRDOCS_LANG=en`; a opção vence a
variável) troca a ajuda e as mensagens para inglês, e o sistema nunca escolhe
por você. Em inglês valem também `validate`, `format` e `generate` e as opções
`--quiet`, `--mask`, `--seed`, `--count` e `--alphanumeric`.

Veja `pybrdocs --help` (ou `pybrdocs --lang en --help`, para a ajuda em inglês).

## Como se comporta

- `is_valid(valor)` devolve `True` ou `False` e nunca lança exceção. Aceita
  com ou sem máscara; recusa qualquer outro caractere e entradas com mais de
  64 caracteres.
- `validate(valor)` lança `InvalidLength`, `InvalidFormat` ou `InvalidChecksum`
  (todas `ValueError`), que dizem o motivo.
- `format(valor)` devolve a máscara padrão.
- `generate(rng=random.Random(42))` cria números válidos e reproduzíveis.

## Limites que você precisa saber

- Valida o **formato e os dígitos verificadores**; não confirma que o CPF, o
  CNPJ, o CEP, a placa ou a linha existem.
- **Nem toda regra tem fonte oficial.** O CNPJ alfanumérico foi conferido com a
  Receita e o Serpro. Para CPF e CEP não há especificação oficial publicada;
  PIS, CNH, certidão e o título de eleitor seguem implementações de
  referência em partes que a norma não detalha. Cada módulo diz, na sua
  documentação, o que vem de fonte oficial e o que foi escrito de memória.
- `generate` serve só para testes: pode, por acaso, gerar o número de uma
  pessoa ou empresa real.
- Enquanto a versão for `0.x`, fixe a minor (`pybrdocs>=0.6,<0.7`).

## Links

- [Documentação](https://thevini.github.io/pybrdocs/)
- [Código-fonte e README completo](https://github.com/TheVini/pybrdocs)
- [Changelog](https://github.com/TheVini/pybrdocs/blob/main/CHANGELOG.md)
- [Política de versionamento](https://github.com/TheVini/pybrdocs/blob/main/VERSIONAMENTO.md)
- [Reportar um problema](https://github.com/TheVini/pybrdocs/issues)
- [Falhas de segurança](https://github.com/TheVini/pybrdocs/blob/main/SECURITY.md)

Licença MIT.

---

# pybrdocs (English)

> 🇧🇷 [Leia em português](#pybrdocs). This is a translation of the Portuguese
> text above, which is the reference: if they ever differ, the Portuguese one
> wins (ADR 0041). The project documentation (guide, ADRs, docstrings) is in
> Portuguese only.

Python library to **validate, format and generate Brazilian documents**, with no
dependencies. Install and import `pybrdocs`.

```bash
pip install pybrdocs
```

```python
from pybrdocs import cep, cnpj, cpf

cpf.is_valid("158.813.998-03")  # True
cpf.format("15881399803")  # '158.813.998-03'
cnpj.is_valid("12.ABC.345/01DE-35")  # True (alphanumeric, official Receita example)
cnpj.generate(alphanumeric=True)  # fictitious CNPJ, for tests
cep.format("01001000")  # '01001-000'
```

## What is included

- **Documents**, each in a module with the same API (`is_valid`, `format` and,
  where it makes sense, `generate`): CPF, CNPJ (numeric and the new
  **alphanumeric** format, issued by the Receita Federal since July 2026), CEP,
  PIS/PASEP/NIS/NIT, vehicle plate (old and Mercosul), RENAVAM, CNH, CNS, voter
  ID (título de eleitor), certificate (certidão), boleto (billing and tax/utility
  collection), random Pix key, Pix copy and paste (format and CRC16), state
  registration (inscrição estadual, all 27 states) and phone numbers.
- **Reference data**: states (UFs), area codes (DDD), country codes (DDI),
  months, national holidays and those of some states, and business days (with
  optional Carnival and Corpus Christi). All built in, no network.
- **Fictitious names** (`pybrdocs.nome`) for test data. Not a document.

Also: typed (`py.typed`, `mypy --strict`), Python 3.10 or newer, no I/O, and
error messages never repeat the number received (privacy, LGPD).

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

## How it behaves

- `is_valid(value)` returns `True` or `False` and never raises. It accepts
  input with or without punctuation; it rejects any other character and inputs
  longer than 64 characters.
- `validate(value)` raises `InvalidLength`, `InvalidFormat` or `InvalidChecksum`
  (all `ValueError`), which say why.
- `format(value)` returns the standard mask.
- `generate(rng=random.Random(42))` creates valid, reproducible numbers.

## Limits you need to know

- It validates the **format and check digits**; it does not confirm that the
  CPF, CNPJ, CEP, plate or line exist.
- **Not every rule has an official source.** The alphanumeric CNPJ was checked
  against the Receita and Serpro. For CPF and CEP there is no published official
  specification; PIS, CNH, certidão and the voter ID follow reference
  implementations where the standard gives no detail. Each module's
  documentation says what comes from an official source and what was written
  from memory.
- `generate` is for tests only: it may, by chance, produce the number of a real
  person or company.
- While the version is `0.x`, pin the minor (`pybrdocs>=0.6,<0.7`).

## Links

- [Documentation](https://thevini.github.io/pybrdocs/) (Portuguese)
- [Source code and full README](https://github.com/TheVini/pybrdocs) ([English README](https://github.com/TheVini/pybrdocs/blob/main/README.en.md))
- [Changelog](https://github.com/TheVini/pybrdocs/blob/main/CHANGELOG.md) (Portuguese)
- [Versioning policy](https://github.com/TheVini/pybrdocs/blob/main/VERSIONAMENTO.md) (Portuguese)
- [Report a problem](https://github.com/TheVini/pybrdocs/issues)
- [Security issues](https://github.com/TheVini/pybrdocs/blob/main/SECURITY.md)

MIT License.
