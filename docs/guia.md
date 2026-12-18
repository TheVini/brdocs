# Guia de uso

Todo documento é um módulo com a mesma API: `is_valid`, `format` e, quando
faz sentido, `generate`.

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

## Validar: `is_valid`

Retorna `True` ou `False` e **nunca lança exceção**, nem para `None` ou
números. Por isso serve direto em filtros e validadores.

```python
cpf.is_valid("158.813.998-03")  # True
cpf.is_valid("15881399803")  # True, sem máscara
cpf.is_valid(" 158 813 998 03 ")  # True, com espaços
cpf.is_valid("158.813.998-04")  # False, dígito verificador errado
cpf.is_valid("111.111.111-11")  # False, sequência repetida
cpf.is_valid(None)  # False

cnpj.is_valid("12.ABC.345/01DE-35")  # True, alfanumérico
cnpj.is_valid("12abc34501de35")  # True, minúsculas são aceitas
cnpj.is_valid("88.447.294/0557-13")  # True, numérico

cep.is_valid("01001-000")  # True (só o formato)

pis.is_valid("158.81399.86-6")  # True (PIS, PASEP, NIS e NIT)

placa.is_valid("ABC-1234")  # True, padrão antigo
placa.is_valid("abc1c34")  # True, Mercosul (só o formato)

renavam.is_valid("52601815907")  # True
renavam.is_valid("609142720".zfill(11))  # True: código antigo, de 9 dígitos

cnh.is_valid("158 813 998 30")  # True (número de registro da CNH)

cns.is_valid("158 8139 9869 0000")  # True (Cartão Nacional de Saúde)
titulo_eleitor.is_valid("6908 4709 2828")  # True (título de eleitor)
certidao.is_valid("10453901552013100012021000012321")  # True (matrícula, 32 dígitos)
boleto.is_valid("10499.00127 00200.001287 70000.000128 1 10990000016000")  # True
# Valor e vencimento: a data de referência escolhe o ciclo do fator (ADR 0036)
boleto.parse("10499001270020000128770000000128110990000016000", reference=date.today())
# Arrecadação (contas de consumo e tributos, 48 dígitos, começa com 8): módulo próprio
boleto_arrecadacao.is_valid(
    "84670000000-9 10991042202-0 31231000000-4 00000054321-5"
)  # True
boleto_arrecadacao.parse(
    "84670000000109910422023123100000000000054321"
).amount  # Decimal('10.99')
pix_aleatoria.is_valid("123e4567-e12b-12d1-a456-426655440000")  # True
# Inscrição estadual: a UF é obrigatória e só vale por nome
inscricao_estadual.is_valid("110.042.490.114", uf="SP")  # True
```

## Dados de referência: UFs

O módulo `uf` traz a tabela das 27 UFs, embutida e sem rede (ADR 0017):

```python
from pybrdocs import uf

uf.get(
    "Sao Paulo"
)  # UF(abbreviation='SP', name='São Paulo', ibge_code=35, region='Sudeste')
uf.neighbors("DF")  # ('GO', 'MG'): UFs que fazem divisa
uf.is_valid("rj")  # True: é uma sigla de UF
```

Veja as fontes e como os vizinhos foram calculados em
[UFs e vizinhos](algoritmos/uf.md).

Se algum sistema seu ainda guarda o CNPJ como número, use
`cnpj.is_valid(valor, alphanumeric=False)` para recusar os CNPJs com letras
até concluir a migração.

### Entrada estrita

A entrada pode ter só dígitos (e letras, no CNPJ e na placa), espaços, `.`, `-` e `/`,
com no máximo 64 caracteres. Qualquer outra coisa torna a entrada inválida:

```python
cpf.is_valid("CPF: 158.813.998-03")  # False, tem um rótulo
cpf.is_valid("<b>158.813.998-03</b>")  # False, tem HTML
cpf.is_valid("158.813.998-03\n")  # False, tem quebra de linha
```

!!! tip "Guarde o resultado de `format`"
    Depois de validar, guarde `cpf.format(valor)`, e não o texto que o
    usuário digitou. Assim o banco de dados só tem números no formato padrão.

## Formatar: `format`

Devolve a máscara padrão. Só confere o tamanho; valide antes com `is_valid` se
precisar garantir que o número é válido.

```python
cpf.format("15881399803")  # '158.813.998-03'
cnpj.format("12abc34501de35")  # '12.ABC.345/01DE-35'
cep.format("01001000")  # '01001-000'
placa.format("abc1234")  # 'ABC-1234' (a Mercosul fica sem hífen: 'ABC1C34')
```

!!! warning "CNPJ com letra nos dígitos verificadores"
    Os 2 últimos caracteres do CNPJ são sempre números. Se vierem letras,
    `cnpj.format` lança `InvalidFormat` (`ValueError`) desde a 0.4.0 (na 0.3.x
    só emitia `DeprecationWarning`). Valide com `cnpj.is_valid` antes de
    formatar.

Erros de uso lançam exceções com mensagens claras, que nunca repetem o valor
recebido (para não vazar dados pessoais em logs):

| Situação | Exceção | Mensagem |
|---|---|---|
| Tamanho errado | `InvalidLength` (um `ValueError`) | `CPF deve ter 11 dígitos, mas a entrada tem 3.` |
| Caractere não permitido | `InvalidFormat` (um `ValueError`) | `CPF contém caracteres não permitidos; ...` |
| Mais de 64 caracteres | `InvalidLength` (um `ValueError`) | `CPF longo demais: ...` |
| Não é `str` | `TypeError` | `CPF deve ser informado como str, não int` |

!!! note
    O texto exato das mensagens pode mudar entre versões. No seu código,
    trate o **tipo** da exceção, não a mensagem.

## Saber o motivo: `validate`

`is_valid` só diz sim ou não. Para mostrar uma mensagem melhor num formulário,
use `validate`: ele devolve o número sem máscara, pronto para guardar, ou lança
uma exceção que explica o problema.

```python
from pybrdocs import cpf
from pybrdocs.exceptions import InvalidChecksum, InvalidFormat, InvalidLength

try:
    guardar = cpf.validate("158.813.998-04")
except InvalidLength:
    mensagem = "Faltam ou sobram dígitos."
except InvalidChecksum:
    mensagem = "Algum dígito está errado."
except InvalidFormat:
    mensagem = "Use só números, pontos e traço."
```

| Exceção | Quando |
|---|---|
| `InvalidLength` | Quantidade de dígitos errada, ou mais de 64 caracteres. |
| `InvalidFormat` | Caractere não permitido, dígitos todos iguais, `00000-000` ou letra nos dígitos verificadores do CNPJ. |
| `InvalidChecksum` | O formato está certo, mas os dígitos verificadores não conferem. |

Todas herdam de `pybrdocs.exceptions.ValidationError`, que é um `ValueError`:
`except ValueError` continua pegando todas. Como em `format`, o valor recebido
nunca aparece na mensagem, e uma entrada que não seja `str` lança `TypeError`.
`validate` e `is_valid` sempre concordam: `validate` lança se e somente se
`is_valid` devolve `False`.

## Gerar dados de teste: `generate`

Cria números válidos para testes automatizados e dados fictícios.

```python
import random

cpf.generate()  # ex.: '15881399803' (muda a cada chamada)
cpf.generate(masked=True)  # ex.: '698.797.309-17'
cnpj.generate(alphanumeric=True, masked=True)  # ex.: 'X6.RU9.UE7/TUYG-08'

# Com semente, o resultado é sempre o mesmo: bom para testes.
cpf.generate(rng=random.Random(2026))  # '15881399803'
```

A placa sai no padrão Mercosul, o único emitido hoje. Para a antiga, use
`mercosul=False`:

```python
placa.generate()  # ex.: 'DKQ8U13'
placa.generate(masked=True, mercosul=False)  # ex.: 'DKQ-8139'
```

!!! warning "Só para testes"
    Os números são matematicamente válidos, mas aleatórios: podem coincidir
    com o de uma pessoa ou empresa real. O gerador não é criptograficamente
    seguro (e não precisa ser).

### Nomes fictícios

Para montar uma pessoa de teste completa, `pybrdocs.nome` sorteia nomes entre os
mais comuns do Censo 2022 do IBGE. Escolha quantos nomes e sobrenomes quiser
(de 1 a 200 cada), o sexo e se quer partículas como "dos Santos":

```python
import random

from pybrdocs import cpf, nome

rng = random.Random(2026)
pessoa = {
    "nome": nome.full_name(first_names=2, surnames=3, sex="F", rng=rng),
    "cpf": cpf.generate(masked=True, rng=rng),
}
nome.last_name(particles=False)  # ex.: 'Santos'
```

Nome não é documento: o módulo não valida nem formata nomes. A fonte e o que
foi escrito de memória estão em [Nomes fictícios](algoritmos/nome.md).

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

Veja `pybrdocs --help` (em inglês: `--lang en`), o [ADR 0025](https://github.com/TheVini/pybrdocs/blob/main/docs/adr/0025-linha-de-comando.md) e o [ADR 0026](https://github.com/TheVini/pybrdocs/blob/main/docs/adr/0026-cli-bilingue.md).

### Command line (English)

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

## Converter placas: `to_mercosul` e `to_old`

Na troca da placa antiga pela Mercosul, o 5º caractere passa de número para
letra: 0 vira A, 1 vira B, até 9, que vira J (Resolução Contran 969/2022,
Anexo II). Assim, um mesmo veículo pode aparecer com as duas placas em
sistemas diferentes. Para comparar, converta tudo para o mesmo padrão:

```python
placa.to_mercosul("ABC-1234")  # 'ABC1C34'
placa.to_mercosul("ABC1C34")  # 'ABC1C34', já era Mercosul
placa.to_old("ABC1C34")  # 'ABC1234'
placa.to_old("ABC1K34")  # InvalidFormat: placa Mercosul de origem, sem antiga
```

Só existe volta quando o 5º caractere está entre A e J. As duas funções
devolvem a placa sem hífen; use `placa.format` para mostrar.

## Código genérico e tipado

Todo documento cumpre o contrato `pybrdocs.types.Document` (e
`GeneratableDocument`, se gerar números), então dá para escrever funções que
aceitam qualquer documento, com checagem de tipos:

```python
from pybrdocs.types import Document


def normalizar(doc: Document, valor: str) -> str | None:
    return doc.format(valor) if doc.is_valid(valor) else None


normalizar(cpf, "15881399803")  # '158.813.998-03'
normalizar(cnpj, "123")  # None
```

## Quando o zero à esquerda sumiu

CPF, CNPJ, CEP e RENAVAM podem começar com zero (o RENAVAM antigo, de 9
dígitos, ganha dois zeros à esquerda ao virar 11). Planilhas e bibliotecas como o pandas
leem uma coluna de números como inteiros, e o zero some: o CPF
`07981933102` vira `7981933102`, com 10 dígitos. O `pybrdocs` recusa esse valor
(`is_valid` devolve `False`, e `validate` lança `InvalidLength`) de propósito:
ele não pode saber se faltou um zero ou se o usuário errou o número.

O melhor é **não deixar o zero sumir**: leia a coluna como texto
(`pd.read_csv(arquivo, dtype=str)` no pandas, ou o módulo `csv`, que sempre
devolve `str`) e nunca guarde documento em coluna numérica do banco.

Se você só tem o número e sabe que os zeros se perderam, complete com zeros e
**valide em seguida**; os dígitos verificadores pegam quase todos os erros:

```python
from pybrdocs import cnpj, cpf

cpf.is_valid(7981933102)  # False: não é str (e o zero já sumiu)
cpf.is_valid(str(7981933102).zfill(11))  # True: '07981933102'
cnpj.is_valid(str(2931375858480).zfill(14))  # True: '02931375858480'
```

!!! warning "Só use `zfill` quando tiver certeza da origem"
    Completar com zeros um valor que *não* perdeu zeros pode transformar um
    número errado em um válido por coincidência. Prefira corrigir a leitura
    dos dados a consertar depois.

## Telefone: validar, formatar e gerar

O módulo `telefone` valida números do Brasil (ADR 0022). Aceita `(`, `)` e
`+` na entrada, o que os outros módulos não fazem.

```python
from pybrdocs import telefone

telefone.is_valid("(11) 99999-9999")  # True, celular
telefone.is_valid("+55 11 3333-4444")  # True, fixo, com o código do país
telefone.is_valid("(11) 7333-4444")  # False: fixo começa de 2 a 6
telefone.format("11999999999")  # '(11) 99999-9999'
telefone.to_e164("(11) 3333-4444")  # '+551133334444'
telefone.validate("(20) 99999-9999")  # InvalidFormat: DDD que não existe
telefone.generate(masked=True, rng=random.Random(1))  # celular de teste
telefone.generate(mobile=False)  # fixo de teste
```

Outros países, `0800`, `4004` e códigos curtos (`190`) ficam de fora. As
regras de numeração vêm da Resolução 749/2022 da Anatel (veja
[como funciona](algoritmos/telefone.md)).

## Telefone: DDI

O módulo `ddi` não é um documento: é uma tabela de consulta (ADR 0017). Tem
`is_valid`, `validate` e `countries`, mas não `format` nem `generate`.

```python
from pybrdocs import ddi

ddi.is_valid("55")  # True
ddi.is_valid("+55")  # False: sem o "+" (entrada estrita, ADR 0008)
ddi.validate(" 351 ")  # '351'
ddi.countries("55")  # ('Brasil',)
ddi.countries("44")  # ('Reino Unido', 'Guernsey', 'Ilha de Man', 'Jersey')
ddi.countries("800")  # InvalidFormat: serviço global, não é país
```

`countries` devolve uma tupla porque vários países podem dividir um código
(o `+1` cobre Estados Unidos, Canadá e boa parte do Caribe). O primeiro é o
país principal do código; os outros vêm em ordem alfabética. Para saber qual
deles é o de um número do `+1`, seria preciso o número inteiro, o que fica
fora do módulo.
## Telefone: DDD

O módulo `ddd` não é um documento: é uma tabela de consulta (ADR 0017). Tem
`is_valid`, `validate` e `ufs`, mas não `format` nem `generate`.

```python
from pybrdocs import ddd

ddd.is_valid("11")  # True
ddd.is_valid("(11)")  # False: parênteses não são aceitos (entrada estrita)
ddd.validate(" 21 ")  # '21'
ddd.ufs("11")  # ('SP',)
ddd.ufs("61")  # ('DF', 'GO')
ddd.ufs("42")  # ('PR', 'SC'): Porto União (SC) usa o DDD paranaense
ddd.ufs("20")  # InvalidFormat: o código não é usado no Brasil
```

`ufs` devolve uma tupla porque um DDD pode cobrir mais de uma UF: o 61 é
usado em Brasília e em municípios goianos do entorno. A lista de municípios de
cada DDD fica de fora de propósito (mais de 5.500 municípios, que mudam
quando a Anatel revisa o plano).
## Esconder parte do número: `mask`

Para mostrar um CPF ou CNPJ em log ou relatório sem expor tudo, `mascara.mask`
esconde as pontas e deixa o meio. O tamanho decide o documento (11 dígitos, CPF;
14 caracteres, CNPJ numérico ou alfanumérico).

```python
from pybrdocs import mascara

mascara.mask("158.813.998-03")  # '***.813.998-**'
mascara.mask("12abc34501de35")  # '**.***.345/01DE-**'
mascara.mask("123")  # InvalidLength (sem repetir o valor)
```

Não confere os dígitos verificadores e **não anonimiza**: veja
[Mascaramento](algoritmos/mascara.md).

## Achar documentos num texto: `find`

Para limpar dados, `extrair.find` procura CPF, CNPJ (numérico e alfanumérico) e
CEP dentro de um texto livre e devolve cada um com a posição. Só entram os que
têm os dígitos verificadores corretos (o CEP, só com hífen).

```python
from pybrdocs import extrair

texto = "Cliente 158.813.998-03, CEP 01001-000, protocolo 1.158.813.998-03"
for m in extrair.find(texto):
    print(m.kind, m.value, m.start, m.end)
# cpf 158.813.998-03 8 22
# cep 01001-000 28 37  (o protocolo, parte de um número maior, fica de fora)
```

O texto pode ter até 1.000.000 de caracteres; acima disso, `InvalidLength`. Veja
[Extração de texto livre](algoritmos/extrair.md).

## Pix copia e cola

`pix_copia_e_cola` confere o código do BR Code (o texto do QR Code do Pix):
campos, GUI `br.gov.bcb.pix`, moeda, país e o CRC16. Aceita até 512
caracteres e ignora espaços e quebras de linha nas pontas. Não é documento
(sem `format` nem `generate`) e só confere o formato.

```python
from pybrdocs import pix_copia_e_cola

codigo = (
    "00020126580014br.gov.bcb.pix0136123e4567-e12b-12d1-a456-426655440000"
    "5204000053039865802BR5913Fulano de Tal6008BRASILIA62070503***63041D3D"
)
pix_copia_e_cola.is_valid(codigo)  # True
pix_copia_e_cola.validate(codigo[:-4] + "0000")  # InvalidChecksum: o CRC16 não confere
```

Veja [Pix copia e cola](algoritmos/pix_copia_e_cola.md).

## Meses: português e inglês {#meses-portugues-e-ingles}

O módulo `meses` traduz o nome do mês entre português e inglês e dá a
abreviação. Aceita o número, o nome ou a abreviação, nos dois idiomas, sem
diferenciar maiúsculas e com ou sem acento.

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

| Nº | Português | Inglês | Abrev. pt | Abrev. en | ABNT pt | ABNT en |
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

As abreviações de três letras seguem o uso comum (o `%b` do `strftime`); as
da ABNT vêm do Anexo A da NBR 6023:2025, que é paga: o português foi
conferido numa cópia publicada por uma universidade, mas parte do inglês
(`Jan.`, `May`, `June`, `July`, `Oct.`, `Dec.`) foi escrita **de memória**. Um mês não reconhecido lança
`ValueError` (na prática `InvalidFormat`), sem repetir o valor na mensagem.


## Feriados nacionais e estaduais

`pybrdocs.feriados` não é documento: calcula os feriados nacionais de qualquer
ano de 2003 a 9999, por regra (lei e Páscoa), sem tabela e sem rede. Com
`uf=`, soma os da UF (por ora AC, AM, BA, CE, DF, ES, GO, MA, MG, MS, PA, PB, PE, PI, RJ, RN, RO, RS, SC, SE e SP).

```python
from datetime import date

from pybrdocs import feriados

feriados.is_holiday(date(2026, 11, 20))  # True, desde 2024
paixao = feriados.holidays(2026)[1]
# Holiday(date=datetime.date(2026, 4, 3), name='Paixão de Cristo')
feriados.easter(2026)  # datetime.date(2026, 4, 5)
feriados.is_holiday(date(2026, 7, 9), uf="SP")  # True
feriados.holidays(2002)  # ValueError: fora de 2003 a 9999
```

Anos futuros assumem a lei de hoje: se uma lei mudar um feriado, uma versão
nova muda a resposta. Carnaval e Corpus Christi são ponto facultativo e não
entram ([detalhes](algoritmos/feriados.md)).

## Dias úteis

`pybrdocs.dias_uteis` anda e conta dias úteis: de segunda a sexta, fora dos
feriados de `pybrdocs.feriados` (ADR 0023). Aceita `uf=`, como `feriados`.

```python
from datetime import date

from pybrdocs import dias_uteis

dias_uteis.is_business_day(date(2026, 4, 3))  # False: Sexta-feira da Paixão
dias_uteis.next_business_day(date(2026, 4, 2))  # datetime.date(2026, 4, 6)
dias_uteis.add_business_days(date(2026, 4, 2), 5)  # datetime.date(2026, 4, 10)
dias_uteis.add_business_days(date(2026, 4, 6), -1)  # datetime.date(2026, 4, 2)
dias_uteis.count_business_days(date(2026, 4, 1), date(2026, 5, 1))  # 20
dias_uteis.is_business_day(date(2026, 7, 9), uf="SP")  # False: 9 de julho
```

`count_business_days` conta de `start` até `end`, sem contar `end`, como
`range`. `add_business_days` anda de -10.000 a 10.000 dias úteis.

Carnaval e Corpus Christi não entram por padrão, porque não são feriados por
lei federal, e sim pontos facultativos. Se o seu caso os trata como dia sem
expediente (bancos, por exemplo), passe `optional_days=True`, só por nome, a
qualquer uma das quatro funções:

```python
dias_uteis.is_business_day(date(2026, 6, 4))  # True: Corpus Christi
dias_uteis.is_business_day(date(2026, 6, 4), optional_days=True)  # False
dias_uteis.next_business_day(date(2026, 2, 13), optional_days=True)
# datetime.date(2026, 2, 18): segunda e terça de Carnaval ficam de fora
```

A segunda e a terça de Carnaval e o Corpus Christi saem da conta; a
Quarta-feira de Cinzas continua útil (o ponto facultativo vale só até as 14
horas). Com `uf="RJ"` a terça de Carnaval, que já é feriado estadual, não é
contada duas vezes ([ADR 0027](https://github.com/TheVini/pybrdocs/blob/main/docs/adr/0027-dias-uteis-pontos-facultativos.md)).

## Limitações

- **CEP:** só o formato. Saber se o CEP existe exige consultar os Correios ou
  uma API, o que está fora do escopo da biblioteca.
- **Placa:** só o formato. Não diz se a placa existe nem a que veículo
  pertence.
- **CPF:** o próprio algoritmo do dígito verificador não detecta todo erro de
  digitação. Raramente, um dígito trocado gera outro CPF válido
  ([detalhes](algoritmos/cpf.md#limitacao)).
