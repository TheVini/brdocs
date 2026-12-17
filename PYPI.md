# pybrdocs

Biblioteca Python para **validar, formatar e gerar documentos brasileiros**,
sem nenhuma dependência. Instale `pybrdocs`; o import é `brdocs`.

```bash
pip install pybrdocs
```

```python
from brdocs import cep, cnpj, cpf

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
  boleto, chave Pix aleatória, inscrição estadual (as 27 UFs) e telefone.
- **Dados de referência**: UFs, DDD, DDI, meses, feriados nacionais e de
  algumas UFs, e dias úteis. Tudo embutido, sem rede.
- **Nomes fictícios** (`brdocs.nome`) para dados de teste. Não é documento.

Também: tipada (`py.typed`, `mypy --strict`), Python 3.10 ou mais novo, sem
I/O, e as mensagens de erro nunca repetem o número recebido (LGPD).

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
- Enquanto a versão for `0.x`, fixe a minor (`pybrdocs>=0.3,<0.4`).

## Links

- [Documentação](https://thevini.github.io/pybrdocs/)
- [Código-fonte e README completo](https://github.com/TheVini/pybrdocs)
- [Changelog](https://github.com/TheVini/pybrdocs/blob/main/CHANGELOG.md)
- [Política de versionamento](https://github.com/TheVini/pybrdocs/blob/main/VERSIONAMENTO.md)
- [Reportar um problema](https://github.com/TheVini/pybrdocs/issues)
- [Falhas de segurança](https://github.com/TheVini/pybrdocs/blob/main/SECURITY.md)

Licença MIT.
