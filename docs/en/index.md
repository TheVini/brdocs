# pybrdocs (English)

> This is the English part of the site (ADR 0043). It covers this page, the
> [usage guide](guide.md) and the [API reference](reference.md). The rest of the
> site (algorithms, ADRs, changelog) is **in Portuguese**, which is the
> reference text. Other English entry points: the
> [README](https://github.com/TheVini/pybrdocs/blob/main/README.en.md) and the
> [PyPI page](https://pypi.org/project/pybrdocs/).

Validate, format and generate Brazilian documents in Python: **CPF**, **CNPJ**
(including the new **alphanumeric** format that the Receita Federal issues since
July 2026), **CEP**, **PIS/PASEP/NIS/NIT**, **vehicle plate** (old and Mercosur),
**RENAVAM**, **CNH**, **CNS**, **voter ID**, **civil registry certificate**,
**boleto** (billing and collection), **random Pix key**, **Pix copy and paste**
(format and CRC16), **state registration (IE)** and **phone**. No dependencies,
typed and tested.

```bash
pip install pybrdocs
```

```python
from pybrdocs import cep, cnpj, cpf

cpf.is_valid("158.813.998-03")  # True
cpf.format("15881399803")  # '158.813.998-03'
cnpj.is_valid("12.ABC.345/01DE-35")  # True (alphanumeric, official example)
cnpj.generate(alphanumeric=True)  # fake CNPJ for tests
cep.format("01001000")  # '01001-000'
```

## Why use it

- **Zero dependencies:** installing `pybrdocs` brings no other package.
- **Alphanumeric CNPJ** with the official Receita algorithm, checked step by
  step against the published example.
- **Typed** (`mypy --strict` and strict `pyright`) with 100% test coverage,
  property-based tests and mutation tests.
- **Safe by default:** it rejects HTML, line breaks and huge inputs, and error
  messages never repeat the number received (privacy, LGPD).
- **Stable:** nothing changes without notice. See the versioning policy
  ([`VERSIONAMENTO.md`](https://github.com/TheVini/pybrdocs/blob/main/VERSIONAMENTO.md),
  in Portuguese).

## Next steps

- [Usage guide](guide.md): how each function behaves, with examples.
- [API reference](reference.md): every public module and function.
- [Início](../index.md): the Portuguese home page, with the full table of
  supported documents and their official sources.
