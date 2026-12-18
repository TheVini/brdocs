# pybrdocs

> 🇬🇧 [Read in English](README.en.md) (tradução deste README; veja o [ADR 0040](docs/adr/0040-readme-em-ingles.md)).

[![CI](https://github.com/TheVini/pybrdocs/actions/workflows/ci.yml/badge.svg)](https://github.com/TheVini/pybrdocs/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/pybrdocs)](https://pypi.org/project/pybrdocs/)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![Dependências](https://img.shields.io/badge/depend%C3%AAncias-zero-brightgreen)
![Tipado](https://img.shields.io/badge/tipos-mypy%20strict-blue)
![Cobertura](https://img.shields.io/badge/cobertura-100%25-brightgreen)
[![Licença MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-green)](LICENSE)
[![Documentação](https://img.shields.io/badge/docs-thevini.github.io%2Fpybrdocs-blue)](https://thevini.github.io/pybrdocs/)

Valide, formate e gere documentos brasileiros: **CPF**, **CNPJ** (inclusive o
novo formato **alfanumérico**, que a Receita emite desde julho de 2026),
**CEP**, **PIS/PASEP/NIS/NIT**, **placa de veículo** (antiga e Mercosul),
**RENAVAM**, **CNH**, **CNS**, **título de eleitor**, **certidão** (matrícula de 32 dígitos), **boleto** (cobrança e arrecadação), **chave Pix aleatória** e o **Pix copia e cola** (formato e CRC16), **inscrição estadual** (algumas UFs) e **telefone** brasileiro. Traz também a tabela das **UFs** (sigla, nome, código do IBGE, região e UFs vizinhas). Também calcula os **feriados nacionais e estaduais** (algumas UFs) de 2003 a 9999, e os **dias úteis** (próximo dia útil, soma e contagem, com Carnaval e Corpus Christi opcionais). Sem dependências, tipada e testada.

📖 **Documentação completa:** <https://thevini.github.io/pybrdocs/>

```bash
pip install pybrdocs
```

```python
from pybrdocs import cep, cnpj, cpf

cpf.is_valid("158.813.998-03")  # True
cpf.format("15881399803")  # '158.813.998-03'
cnpj.is_valid("12.ABC.345/01DE-35")  # True (alfanumérico, exemplo oficial)
cnpj.generate(alphanumeric=True)  # CNPJ fictício para testes
cep.format("01001000")  # '01001-000'
```

## O que é suportado

| Documento | `is_valid` | `format` | `generate` | Observação |
|---|:-:|:-:|:-:|---|
| CPF | ✅ | ✅ | ✅ | Rejeita sequências repetidas (`111.111.111-11`). |
| CNPJ numérico | ✅ | ✅ | ✅ | |
| CNPJ alfanumérico | ✅ | ✅ | ✅ `alphanumeric=True` | Regra da IN RFB 2.229/2024. `is_valid(x, alphanumeric=False)` recusa letras (sistemas ainda numéricos). |
| CEP | ✅ (só formato) | ✅ | | Não confirma se o CEP existe. |
| PIS/PASEP/NIS/NIT | ✅ | ✅ | ✅ | Mesmo número de 11 dígitos. Regra **sem fonte oficial** encontrada; conferida contra `validate-docbr` e `brutils`. |
| Placa de veículo | ✅ (só formato) | ✅ | ✅ `mercosul=False` para a antiga | Antiga (`ABC-1234`) e Mercosul (`ABC1D23`), Resolução Contran 969/2022. `to_mercosul` e `to_old` convertem entre os padrões. Não confirma se a placa existe. |
| RENAVAM | ✅ | ✅ (11 dígitos, sem máscara) | ✅ | Portaria Denatran 27/2013 (módulo 11, peso 9). O tratamento dos restos 0 e 1 **não está na portaria**; conferido contra `validate-docbr` e `brutils`. Código antigo de 9 dígitos: complete com zeros à esquerda. |
| CNH (número de registro) | ✅ | ✅ (11 dígitos, sem máscara) | ✅ | Resolução Contran 886/2021 dá o tamanho e o módulo 11, mas **não os pesos**. O cálculo segue o `validate-docbr`, inclusive o "desconto" do 2º dígito, que **não tem fonte oficial**. |
| CNS (Cartão Nacional de Saúde) | ✅ | ✅ (`000 0000 0000 0000`) | ✅ | Definitivo (começa com 1 ou 2, baseado no PIS) e provisório (7, 8 ou 9). O cálculo vem do documento "Algoritmos Aplicativo de carga SIB-XML", da ANS; a regra do primeiro dígito e a máscara **não têm fonte oficial** (seguem o `validate-docbr`). |
| Título de eleitor | ✅ | ✅ (`0000 0000 0000`) | ✅ | Resolução TSE 23.659/2021, Art. 36, define as partes (8 sequenciais, 2 da UF, 2 dígitos verificadores, módulo 11), mas **não os pesos**. Segue o `brutils`, inclusive a exceção de SP e MG (resto 0 vira DV 1), que **não tem fonte oficial**; o `validate-docbr` não a aplica. |
| Certidão (matrícula de 32 dígitos) | ✅ | ✅<br>`000000.00.00`<br>`.0000.0.00000`<br>`.000.0000000-00` | ✅ | Vale para nascimento, casamento, óbito e as demais certidões. A estrutura é do Provimento CNJ 149/2023, Art. 473 (código do serviço 55 e tipo do livro de 1 a 7 são conferidos). O cálculo dos dígitos verificadores **não tem fonte oficial**: segue o `validate-docbr`, a única implementação que achei, e **não foi conferido** com uma segunda biblioteca nem com uma certidão real. |
| Boleto de cobrança | ✅ | ✅ (linha digitável com máscara) | | Linha digitável (47 dígitos) e código de barras (44). `is_valid` só confere tamanho e dígitos verificadores; `boleto.parse(valor, reference=data)` lê banco, moeda, valor e vencimento (o fator de vencimento se repete a cada 9.000 dias, então a data de referência escolhe o ciclo). Nada diz se o boleto existe, venceu ou foi pago. A Febraban só publica o padrão para associados: as regras vêm da especificação da Caixa, que diz segui-lo. Arrecadação (contas de consumo, começa com 8) tem módulo próprio, `boleto_arrecadacao`. |
| Boleto de arrecadação (`pybrdocs.boleto_arrecadacao`) | ✅ | ✅ (linha digitável com máscara) | | Contas de consumo e tributos: linha digitável (48 dígitos) e código de barras (44), começam com 8. `is_valid` confere tamanho, identificador de valor e dígitos verificadores (módulo 10 ou 11); `parse(valor)` lê segmento, identificador e valor em reais (só quando é valor efetivo). Não lê vencimento nem empresa (dependem do campo livre) e não diz se o boleto existe ou foi pago. Regras do layout público da Febraban (versão 8); o único exemplo completo conferido é o de outra biblioteca. |
| Chave Pix aleatória | ✅ (só formato) | ✅ (UUID com hífens, minúsculas) | ✅ | UUID do DICT (formato do Manual Operacional do DICT, RFC 4122). Aceita qualquer versão de UUID e qualquer caixa. Só esta chave: CPF e CNPJ têm módulo próprio, e telefone e e-mail não têm regra única. Não confirma se a chave existe. |
| Pix copia e cola (`pybrdocs.pix_copia_e_cola`) | | | | Não é documento: `is_valid` e `validate` conferem o código do BR Code (o texto do QR Code do Pix): campos, GUI `br.gov.bcb.pix`, moeda `986`, país `BR` e o **CRC16** (CCITT-FALSE), com os exemplos do manual do Pix como vetores. Até 512 caracteres, só ASCII imprimível (ADR 0037). Alguns limites **foram escritos de memória** (EMV). Não confirma se a chave ou a cobrança existe e não lê os campos. |
| Telefone | ✅ (só formato) | ✅ `(11) 99999-9999` (`to_e164` dá `+5511999999999`) | ✅ `mobile=False` para fixo | Só números do Brasil: DDD de `pybrdocs.ddd`, celular de 9 dígitos (começa em 9) e fixo de 8 (começa de 2 a 6); `+55` opcional. Aceita `(`, `)` e `+`, só aqui (ADR 0022). Não cobre outros países, `0800`, `4004` nem códigos curtos. Regras conferidas com a Resolução 749/2022 da Anatel; o celular aceita só o 9, embora a norma reserve também 7 e 8. Não confirma se a linha existe. |
| Nomes fictícios (`pybrdocs.nome`) | | | ✅ `full_name`, `first_name`, `last_name` | Não é documento: só gera nomes para dados de teste, com quantos nomes e sobrenomes quiser (`full_name(first_names=2, surnames=3)`). Sorteio entre os 200 nomes femininos, 200 masculinos e 200 sobrenomes mais comuns do Censo 2022 do IBGE. Acentos e partículas ("dos Santos") **foram postos de memória**. |
| Mascaramento (`pybrdocs.mascara`) | | | | Não é documento: `mask` esconde parte de **CPF** e **CNPJ** (`158.813.998-03` vira `***.813.998-**`) para logs e relatórios. Não confere os dígitos verificadores e **não anonimiza**. Padrão sem fonte oficial (ADR 0033). |
| Extração de texto livre (`pybrdocs.extrair`) | | | | Não é documento: `find(texto)` acha **CPF**, **CNPJ** (inclusive alfanumérico) e **CEP** dentro de um texto, com a posição de cada um. Só devolve os de dígito verificador correto (CEP: só com hífen) e que não estejam dentro de um número maior. Texto de até 1.000.000 de caracteres (ADR 0034). Não confirma que o documento existe. |
| Inscrição estadual | ✅ | ✅ (máscara da UF) | ✅ | **todas as 27 UFs**; a UF é obrigatória e só por nome (`is_valid(valor, uf="SP")`), e uma UF sem regra lança `ValueError`. BA aceita 8 ou 9 dígitos, RN 9 ou 10, PE o e-Fisco (9) e o antigo CACEPE (14), e RO e TO também o formato antigo. Regras dos roteiros do Sintegra (e, em GO, da secretaria), com lacunas sinalizadas (RJ e DF sem roteiro oficial legível; MG, SP, BA, GO, PE, AM, MA, MT, MS, PB, RN, TO, RR e AP com lacunas). Só inscrições numéricas (sem a de produtor rural de SP). |

## UFs (dado de referência)

O módulo `uf` traz as 27 UFs, embutidas e sem acesso à rede, com dados do
IBGE (códigos e regiões da API de localidades; vizinhos calculados da malha
territorial oficial, conferidos em 2026-12-16):

```python
from pybrdocs import uf

uf.get(
    "Sao Paulo"
)  # UF(abbreviation='SP', name='São Paulo', ibge_code=35, region='Sudeste')
uf.get(53).abbreviation  # 'DF' (código do IBGE)
uf.neighbors("DF")  # ('GO', 'MG'): UFs que fazem divisa
uf.is_valid("rj")  # True: é uma sigla de UF
uf.ABBREVIATIONS  # as 27 siglas, em ordem alfabética
```

`get` aceita sigla, nome (com ou sem acento) ou código do IBGE e lança
`ValueError` se nada corresponder. Municípios ainda não entram; ruas e CEPs
estão fora do escopo.

## Telefone: DDI

`ddi.countries` diz a que país ou território pertence um código de país
(Recomendação ITU-T E.164); `ddi.is_valid` e `ddi.validate` conferem se o
código existe:

```python
from pybrdocs import ddi

ddi.countries("55")  # ('Brasil',)
ddi.countries("7")  # ('Rússia', 'Cazaquistão'): código compartilhado
ddi.is_valid("+55")  # False: informe sem o "+" (entrada estrita)
```

Só códigos de país: os de serviços globais (800, 870, 881...) são recusados.
Os nomes em português vêm do Unicode CLDR e a divisão em territórios do
`libphonenumber`; os códigos foram conferidos com a lista da UIT de dezembro de
2016 (mudanças posteriores não foram conferidas).
## Telefone: DDD

`ddd.ufs` diz em que UF um DDD é usado; `ddd.is_valid` e `ddd.validate`
conferem se o código existe no plano da Anatel (67 códigos):

```python
from pybrdocs import ddd

ddd.ufs("11")  # ('SP',)
ddd.ufs("61")  # ('DF', 'GO'): Brasília e o entorno goiano
ddd.ufs("42")  # ('PR', 'SC'): Porto União (SC) usa o DDD paranaense
ddd.is_valid("20")  # False, código não usado
```

Não lista os municípios de cada DDD (são mais de 5.500 e mudam quando a
Anatel revisa o plano). A tabela por UF foi escrita de memória e depois
conferida, município por município, com o Plano Geral de Códigos Nacionais da
Resolução Anatel 749/2022: os 67 códigos e as UFs de cada um batem. Essa versão
do plano foi republicada depois e a republicação não foi conferida; códigos
novos ou mudanças posteriores a 2022 podem faltar.
## Meses: português e inglês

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

### Feriados nacionais e estaduais

`pybrdocs.feriados` não é documento: calcula por regra (a lei e a Páscoa) os
feriados nacionais de qualquer ano de **2003 a 9999**, sem tabela e sem rede.

```python
from datetime import date

from pybrdocs import feriados

feriados.is_holiday(date(2026, 4, 3))  # True (Paixão de Cristo)
feriados.holidays(2026)  # 10 feriados, cada um Holiday(date, name)
feriados.easter(2026)  # datetime.date(2026, 4, 5)
feriados.is_holiday(date(2026, 9, 20), uf="RS")  # True (estadual)
```

**Anos futuros assumem a lei de hoje**: se uma lei criar ou mudar um feriado,
uma versão nova muda a resposta (como o 20 de novembro, nacional desde 2024).
Carnaval e Corpus Christi são ponto facultativo, não feriado federal, e não
entram. Com `uf=` entram os estaduais, por ora de **AC, AM, BA, CE, DF, ES, GO, MA, MG, MS, PA, PB, PE, PI, RJ, RN, RO, RS, SC, SE e SP**
(as outras UFs virão aos poucos; uma UF sem regra lança `ValueError`).
Municipais ficam de fora.

## Como a API se comporta

- **`is_valid(value)`** retorna `True` ou `False` e **nunca lança exceção**,
  nem para `None` ou números. Aceita com ou sem máscara, espaços e, no CNPJ,
  letras minúsculas. Por segurança, recusa qualquer outro caractere (HTML,
  quebras de linha, rótulos como `"CPF: "`) e entradas com mais de 64
  caracteres.
- **`validate(value)`** devolve o número sem máscara ou lança uma exceção que
  diz o motivo (`InvalidLength`, `InvalidFormat` ou `InvalidChecksum`, de
  `pybrdocs.exceptions`, todas `ValueError`). Útil para mensagens melhores em
  formulários.
- **`format(value)`** devolve a máscara padrão. Lança `ValueError` se o
  tamanho estiver errado e `TypeError` se não receber `str`. Só confere o
  tamanho: valide antes com `is_valid` se precisar. No CNPJ, letras nos 2
  últimos caracteres (os dígitos verificadores) lançam `InvalidFormat`
  (`ValueError`) desde a 0.4.0.
- **`generate(masked=False, rng=None)`** cria números válidos para testes.
  Passe `rng=random.Random(42)` para resultados reproduzíveis.

Todo documento segue o mesmo contrato, `pybrdocs.types.Document`, então dá para
escrever código genérico e tipado:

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

Veja `pybrdocs --help` (em inglês: `--lang en`), o [ADR 0025](docs/adr/0025-linha-de-comando.md) e o [ADR 0026](docs/adr/0026-cli-bilingue.md).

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
[ADR 0028](docs/adr/0028-cli-inscricao-estadual.md).

The `dias_uteis` group (business days) takes ISO dates: `check` (also
`verificar`; exit 1 if any date is not a business day), `next`, `add --days N`
(-10000 to 10000) and `count START END`, with `--uf` and `--optional-days`
(Carnival and Corpus Christi). An invalid date, or one outside 2003 to 9999, is
incorrect usage (exit 2). See [ADR 0029](docs/adr/0029-cli-dias-uteis.md).

The `mascara` group (`mask`, also `mascarar`) hides part of a CPF or CNPJ, and the
`extrair` group (`find`, also `achar`) finds CPF, CNPJ and CEP in free text taken
from the arguments, `--file` or standard input (up to 1,000,000 characters). The
output is tab-separated `kind`, `value`, `start`, `end`, or a JSON list with
`--json`; `--mask` masks the CPF and CNPJ found. `find` exits 1 when nothing is
found (like `grep`) and 2 when the text is too long or the file cannot be read.
See [ADR 0035](docs/adr/0035-cli-mascara-e-extrair.md).

The `boleto parse` command (also `interpretar`) prints bank, currency, amount
and due date, tab-separated or as one JSON object per line with `--json`;
`--reference YYYY-MM-DD` picks the cycle of the due-date factor (default: today).
`pix_copia_e_cola validate` (also `validar`) checks the Pix copy-and-paste code
(format and CRC16, up to 512 characters). See
[ADR 0038](docs/adr/0038-cli-boleto-e-pix.md).

The `boleto_arrecadacao` document (48-digit line or 44-digit barcode) has `validate`,
`format` and `parse` (also `validar`, `formatar`, `interpretar`); `parse` prints
segment, value id and amount (tab-separated or JSON) and has no `--reference`,
because it does not read a due date. See [ADR 0042](docs/adr/0042-cli-boleto-de-arrecadacao.md).

Exit codes: **0** all good, **1** some value invalid, **2** incorrect usage
(same in both languages). The output never echoes the input value (privacy). In
English the reason is only a category (`wrong length`, `wrong check digit`,
`invalid format`); the Portuguese text keeps the full message. See
[ADR 0026](docs/adr/0026-cli-bilingue.md).

## Exemplos

A pasta [`examples/`](examples/) tem scripts prontos: validar um formulário,
limpar uma coluna de CNPJs de uma planilha, gerar dados de teste, usar com
pandas, PySpark, Great Expectations e Pydantic, e o antes e depois do CNPJ alfanumérico.

## Limitações (com transparência)

- **CEP**: só o formato. Saber se existe exige consultar os Correios ou uma API.
- **Placa**: só o formato. Não diz se a placa existe nem de que veículo é.
- **CPF**: o próprio algoritmo do dígito verificador não detecta todo erro de
  digitação. Um dígito trocado na base pode, raramente, gerar outro CPF válido.
- **Zero à esquerda**: um CPF, CNPJ ou CEP lido como número (planilha, pandas)
  perde o zero e é recusado de propósito. Leia a coluna como texto; o
  [guia](https://thevini.github.io/pybrdocs/guia/) mostra como recuperar com `zfill`.
- **Nomes**: `pybrdocs.nome` só gera; não valida nomes. O sorteio é uniforme
  (não segue a frequência real) e qualquer nome comum pode coincidir com o de
  uma pessoa real. Use só em testes.
- **Feriados**: nacionais e os estaduais de AC, AM, BA, CE, DF, ES, GO, MA, MG, MS, PA, PB, PE, PI, RJ, RN, RO, RS, SC, SE e SP, de 2003 a 9999. Anos futuros seguem a lei
  vigente quando a versão saiu.
- **`generate`** não é criptograficamente seguro (nem precisa ser) e pode,
  por acaso, gerar o número de uma pessoa ou empresa real. Use só em testes.

## Privacidade (LGPD)

A biblioteca não registra, não imprime e não envia nenhum dado. As mensagens
de erro não repetem o número recebido, para não vazar dados em logs. Para
mostrar um CPF ou CNPJ em log ou relatório, use `pybrdocs.mascara.mask`
(`'***.813.998-**'`); isso reduz a exposição, mas não anonimiza.

Ao abrir uma issue ou escrever testes, **não use CPF, CNPJ ou outros números
reais**: gere exemplos com `generate` e uma semente fixa. Para uso em empresas
(licença, hashes, atestados e SBOM), veja
[`SECURITY.md`](SECURITY.md#para-quem-usa-em-empresas-registros-de-artefatos).

## Segurança

Entrada estrita, sem ReDoS, sem I/O e sem dependências; o CI roda `pip-audit`,
`zizmor` e as regras do bandit. **Dica:** guarde o resultado de `format(...)`,
não o texto que o usuário digitou. Detalhes e como reportar uma falha em
[`SECURITY.md`](SECURITY.md).

## Fontes oficiais

- [Perguntas e respostas sobre o CNPJ alfanumérico, Receita Federal](https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/perguntas-e-respostas/cnpj/cnpj-alfanumerico.pdf)
- [Cálculo do DV do CNPJ alfanumérico, Serpro](https://serpro.gov.br/menu/noticias/videos/calculodvcnpjalfanaumerico.pdf)
- [Resolução Contran nº 969/2022 (placas)](https://www.gov.br/transportes/pt-br/assuntos/transito/conteudo-contran/resolucoes/resolucao9692022.pdf/@@display-file/file) e [seus anexos](https://www.gov.br/transportes/pt-br/assuntos/transito/conteudo-contran/resolucoes/resolucao9692022anexos.pdf/@@display-file/file)
- [Portaria Denatran nº 27/2013 (RENAVAM com 11 dígitos)](https://www.normasbrasil.com.br/norma/portaria-27-2013_250594.html)
- [Algoritmos do aplicativo de carga SIB-XML, ANS (CNS)](https://www.gov.br/ans/pt-br/arquivos/assuntos/espaco-da-operadora-de-plano-de-saude/aplicativos-ans/sib/sibalgoritmosxml1002072026.pdf)
- [Resolução TSE nº 23.659/2021 (título de eleitor), Art. 36](https://www.tse.jus.br/legislacao/compilada/res/2021/resolucao-no-23-659-de-26-de-outubro-de-2021)
- [Provimento CNJ nº 149/2023, Art. 473 (matrícula da certidão)](https://www.legjur.com/legislacao/art/out_2026020900001492023-473)
- [Especificação do código de barras de cobrança, Caixa (padrão Febraban)](https://tdn.totvs.com.br/download/attachments/271849056/EspecificacaoCodBarrasCobranca_11posicoes_NN.pdf)
- [Manual Operacional do DICT, Banco Central (chave Pix aleatória)](https://www.bcb.gov.br/content/estabilidadefinanceira/pix/Regulamento_Pix/versoes_futuras/X_ManualOperacionaldoDICT-versao8-5.pdf)
- [API de localidades do IBGE (UFs)](https://servicodados.ibge.gov.br/api/v1/localidades/estados) e [malha territorial do IBGE (vizinhos)](https://servicodados.ibge.gov.br/api/v3/malhas/paises/BR?intrarregiao=UF&formato=application/json&qualidade=maxima)
- [Roteiros de crítica da inscrição estadual, Sintegra](http://www.sintegra.gov.br/)
- [Nomes no Brasil, Censo Demográfico 2022, IBGE (nomes fictícios)](https://censo2022.ibge.gov.br/nomes/nota_tecnica/notatecnica.pdf)
- [Lei nº 662/1949](https://www.planalto.gov.br/ccivil_03/leis/l0662.htm) (redação da [Lei nº 10.607/2002](https://www.planalto.gov.br/ccivil_03/leis/2002/l10607.htm)), [Lei nº 6.802/1980](https://www.planalto.gov.br/ccivil_03/leis/l6802.htm), [Lei nº 9.093/1995](https://www.planalto.gov.br/ccivil_03/leis/l9093.htm) e [Lei nº 14.759/2023](https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2023/lei/l14759.htm) (feriados nacionais); constituições da Bahia (art. 6º, § 3º), de Minas Gerais (art. 256) e do Rio Grande do Sul (art. 6º, parágrafo único) e [Lei estadual nº 9.497/1997 de São Paulo](https://www.al.sp.gov.br/repositorio/legislacao/lei/1997/compilacao-lei-9497-05.03.1997.html) (feriados estaduais)
- [Resolução Contran nº 886/2021 (CNH), Art. 4º](https://www.gov.br/transportes/pt-br/assuntos/transito/conteudo-contran/resolucoes/Resolucao8862021F.pdf/@@display-file/file)

## Qualidade

Cada regra tem vetores de teste tirados da fonte oficial. Além dos testes
unitários, o projeto usa testes de propriedade (hypothesis), testes de
mutação (mutmut), testes de tipos (mypy e pyright em modo strict), doctests e
testes do pacote instalado. Validar um CPF leva cerca de 4 µs.
Detalhes em [`docs/arquitetura.md`](docs/arquitetura.md).

## Versões e compatibilidade

O `pybrdocs` segue o [Versionamento Semântico](https://semver.org/lang/pt-BR/).
Nenhuma função some ou muda de comportamento sem antes emitir um
`DeprecationWarning` por um período, dizendo o que usar no lugar. Enquanto a
versão for `0.x`, fixe a minor (`pybrdocs>=0.6,<0.7`). As regras completas
estão em [`VERSIONAMENTO.md`](VERSIONAMENTO.md), e o que mudou em cada versão,
no [`CHANGELOG.md`](CHANGELOG.md).

## Contribuindo

Contribuições são bem-vindas! Veja o [`CONTRIBUTING.md`](CONTRIBUTING.md) e o
[Código de Conduta](CODE_OF_CONDUCT.md).
Para reportar uma falha de segurança, veja o [`SECURITY.md`](SECURITY.md).

```bash
pip install -e ".[dev]"
pytest  # testes, doctests e exemplos, com cobertura
ruff check .
mypy && pyright
```

Licença [MIT](LICENSE).

## Autor

Criado por Vinicius. Conecte-se no [LinkedIn](https://www.linkedin.com/in/vinicius-g-9364885a/).
