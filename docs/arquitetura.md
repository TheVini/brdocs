# Arquitetura e intenção do pybrdocs

Este documento diz **o que o projeto é, o que ele não é e por quê**. Leia
antes de propor uma mudança grande. As decisões estão registradas, uma por
arquivo, em [`adr/`](adr/).

## Objetivo

Ser a forma mais **confiável** e **previsível** de validar, formatar e gerar
documentos brasileiros em Python, com as tabelas de referência que andam junto
com eles (UFs, por exemplo; ADR 0017): pequena, sem dependências, tipada e com
cada regra ligada à sua fonte oficial.

## Princípios (em ordem de prioridade)

1. **Correção antes de tudo.** Cada regra cita a fonte oficial e tem vetores de
   teste tirados dela. Na dúvida entre ser tolerante e ser correto, seja correto.
2. **Previsibilidade.** Funções puras, sem estado e sem I/O. A mesma entrada
   sempre dá a mesma saída.
3. **API pequena e igual para todo documento.** Quem aprendeu `cpf` já sabe usar
   `cnpj`. Toda API nova precisa de um bom motivo, porque remover custa caro.
4. **Zero dependências em tempo de execução.** Instalar o `pybrdocs` nunca pode
   trazer outro pacote.
5. **Privacidade por padrão (LGPD).** A biblioteca não guarda, não registra e
   não envia dados, e as mensagens de erro não repetem o valor recebido.
6. **Simplicidade.** O código deve ser lido por quem está aprendendo Python.
   Desempenho só importa se um benchmark mostrar um problema real.

## Não-objetivos

O que o projeto **não** fará, para que o escopo não cresça sem controle:

- **Consultar serviços externos** (Receita, Correios, APIs de CEP). Isso exige
  rede, chaves e tratamento de falhas; cabe em outro pacote que use o `pybrdocs`.
- **Dizer se um documento existe ou está ativo.** Só se ele é bem formado.
- **Integrações específicas** (Django, Pydantic, pandas, PySpark, Great Expectations) como parte do pacote.
  Elas ficam em `examples/`. Um extra opcional só será criado se houver
  demanda real e o código não puder ficar no lado do usuário.
- **Gerar números para uso real.** `generate` serve só para testes.
- **Tratar nomes de pessoas** (validar, separar nome e sobrenome, dizer o
  sexo). `pybrdocs.nome` só gera nomes fictícios para testes (ADR 0018).
- **Bases grandes ou que mudam o tempo todo**, como ruas, cruzamentos e
  CEPs. Tabelas pequenas e estáveis (UFs, DDD, feriados) entram como dados
  de referência embutidos (ADR 0017).
- **Anonimizar de verdade** (hash, pseudonimização, tokenização) e mascarar
  outros documentos ou texto livre (achar documentos num texto é outra coisa:
  `pybrdocs.extrair`, ADR 0034, que só acha e não altera o texto). Só o mascaramento de CPF e CNPJ
  (ex.: `***.813.998-**`) é objetivo, num módulo próprio que não é validação
  (`pybrdocs.mascara`, ADR 0033).

## Estrutura

```
src/pybrdocs/
├── __init__.py      # API pública (módulos importados sob demanda, ADR 0021): os módulos cpf, cnpj, cep, pis, placa, renavam, cnh, cns, titulo_eleitor, certidao, boleto, boleto_arrecadacao, pix_aleatoria, pix_copia_e_cola, inscricao_estadual, telefone, mascara, extrair, meses, uf, types
├── types.py         # contrato (Protocol) que todo documento cumpre
├── cpf.py           # um módulo por documento
├── cnpj.py
├── cep.py
├── pis.py
├── placa.py
├── renavam.py
├── cnh.py
├── feriados.py     # não é documento: feriados nacionais por regra (ADR 0020)
├── cns.py
├── titulo_eleitor.py
├── certidao.py
├── boleto.py
├── boleto_arrecadacao.py # boleto de arrecadação (48 dígitos, começa com 8; ADR 0039)
├── pix_aleatoria.py
├── pix_copia_e_cola.py # confere formato e CRC16 do Pix copia e cola; não é documento (ADR 0037)
├── inscricao_estadual.py
├── telefone.py      # telefone brasileiro (aceita ( ) e + na entrada, ADR 0022)
├── dias_uteis.py    # dias úteis a partir dos feriados (ADR 0023 e 0027)
├── ddi.py           # tabela de consulta (DDI -> países), não documento
├── ddd.py           # tabela de consulta (DDD -> UFs), não documento
├── extrair.py       # acha CPF, CNPJ e CEP em texto livre; não é documento (ADR 0034)
├── mascara.py       # esconde parte de CPF e CNPJ (LGPD); não é documento (ADR 0033)
├── meses.py        # dado de referência, não documento (ADR 0017)
├── nome.py          # nomes fictícios: só gera, não é documento (ADR 0018)
├── _name_data.py    # listas do IBGE usadas por nome.py (interno)
├── uf.py            # dado de referência: UFs e vizinhos (ADR 0017)
├── __main__.py      # python -m pybrdocs (ADR 0025)
├── _cli.py          # linha de comando: validar, formatar, gerar, dias úteis, máscara, extração, boleto e Pix (ADR 0025, 0026, 0028, 0029, 0035 e 0038, interno)
├── _utils.py        # normalização de entrada (interno)
└── _deprecation.py  # aviso de descontinuação (interno)

tools/
└── conferir_dados.py  # avisa se DDI/DDD ficaram desatualizados; fora do pacote (ADR 0031)
```

Cada função pública segue o mesmo fluxo:

```
entrada (str com ou sem máscara)
   └─> checar tamanho (≤ 64) e caracteres permitidos (_utils, ADR 0008)
          └─> normalizar (_utils: só ASCII, sem pontuação, maiúsculas)
          └─> conferir tamanho e casos especiais (sequências repetidas)
                 └─> calcular dígitos verificadores (privado, por documento)
                        └─> bool (is_valid) | str formatada (format)
```

**Por que módulos, e não classes?** Um documento não tem estado; `cpf.is_valid(x)`
é mais simples que `CPF(x).is_valid()` e não cria objetos à toa. O contrato
comum é garantido por `pybrdocs.types.Document` (um `Protocol`), checado pelo mypy,
pelo pyright e por `tests/test_api.py`. Ver [ADR 0003](adr/0003-modulo-por-documento.md).

## Como adicionar um documento

1. Crie `src/pybrdocs/<doc>.py` com `__all__`, `is_valid`, `format` e, se fizer
   sentido, `generate(masked=False, rng=None)`.
2. Cite a fonte oficial no docstring do módulo e no comentário do cálculo.
3. Exporte em `__init__.py` e acrescente em `tests/test_api.py`
   (`PUBLIC_API`, `DOCUMENTS` e, se gerar, `GENERATABLE`).
4. Escreva testes: casos fixos, vetores oficiais com link e propriedades
   com hypothesis.
5. Rode `mutmut run` e mate os mutantes sobreviventes (ou explique por que
   são equivalentes).
6. Atualize `README.md` e `CHANGELOG.md`.

## Complexidade algorítmica (Big O)

Cada função tem a análise de tempo e espaço na seção `Note:` da própria
docstring (ver ADR 0010). Resumo, no pior caso, com n = tamanho da entrada:

| Função | Tempo | Espaço | Por quê |
|---|---|---|---|
| `is_valid`, `format`, `validate` (CPF, CNPJ, CEP, PIS, placa, RENAVAM, CNH, CNS, título de eleitor, certidão, boleto, boleto de arrecadação, chave Pix aleatória, inscrição estadual, telefone) e `placa.to_mercosul`, `telefone.to_e164`, `placa.to_old` | O(1) | O(1) | `len` é O(1) e recusa entradas acima de 64 caracteres antes de varrê-las (ADR 0008); o cálculo do DV percorre uma quantidade fixa de caracteres. |
| `cpf.generate`, `cnpj.generate`, `pis.generate`, `renavam.generate`, `cnh.generate`, `cns.generate` | O(1) esperado | O(1) | Cada tentativa tem custo fixo; só repete se a base tiver todos os caracteres iguais (10^-8 no CPF e na CNH, 10^-9 no PIS e no RENAVAM, 10^-11 no CNPJ numérico; no CNS provisório, 1/11 por tentativa), então o esperado é cerca de 1 tentativa. Sem limite superior no pior caso. |
| `placa.generate` | O(1) | O(1) | 7 sorteios, sem nova tentativa: toda combinação sorteada já é uma placa válida. |
| `titulo_eleitor.generate` | O(1) | O(1) | 2 sorteios (sequencial de 1 a 99999999 e UF de 1 a 28), sem nova tentativa: toda base sorteada é válida. |
| `certidao.generate` | O(1) | O(1) | 7 sorteios (serventia, acervo, ano, livro, livro, folha e termo), sem nova tentativa: toda base sorteada é válida. |
| `pix_aleatoria.generate` | O(1) | O(1) | Um sorteio de 128 bits, sem nova tentativa: todo UUID é uma chave válida. |
| `inscricao_estadual.generate` | O(1) | O(1) | Um sorteio de prefixo (nas UFs que exigem) e até 14 sorteios de dígito, sem nova tentativa: os dígitos verificadores são recalculados sobre qualquer base. |
| `telefone.generate` | O(1) | O(1) | Um sorteio de DDD, mais 8 ou 9 de dígito, sem nova tentativa: toda combinação sorteada é válida. |
| `ddi.is_valid`, `ddi.validate`, `ddi.countries` | O(1) | O(1) | Mesma recusa antecipada pelo tamanho; a busca num dicionário de 206 entradas é O(1). |
| `ddd.is_valid`, `ddd.validate`, `ddd.ufs` | O(1) | O(1) | Mesma recusa antecipada pelo tamanho; a busca num dicionário de 67 entradas é O(1). |
| `nome.first_name`, `nome.last_name` | O(1) | O(1) | Um ou dois sorteios em listas de tamanho fixo (200). |
| `nome.full_name` | O(k) | O(k) | k = nomes + sobrenomes, limitado a 400; `random.sample` copia no máximo uma lista de 200. |
| `boleto.parse` | O(1) | O(1) | Valida como `validate` (tamanho limitado a 64 antes da varredura); depois lê campos de posição fixa e escolhe o ciclo do fator de vencimento por aritmética de inteiros, sem laço (ADR 0036). |
| `boleto_arrecadacao.parse` | O(1) | O(1) | Valida como `validate` (tamanho limitado a 64 antes da varredura, no máximo 48 dígitos); depois lê fatias de tamanho fixo (ADR 0039). |
| `mascara.mask` | O(1) | O(1) | Entrada acima de 64 caracteres é recusada por `len` antes de qualquer varredura; depois são fatias de tamanho fixo (11 ou 14 caracteres). |
| `pix_copia_e_cola.is_valid`, `validate` | O(n) | O(n) | n = tamanho do código, limitado a `MAX_PAYLOAD_LENGTH` (512, ADR 0037; é a exceção ao limite de 64 do ADR 0008) e checado por `len` antes de varrer; os campos são lidos por índice, uma passagem, e o CRC16 faz 8 passos por caractere. Na prática é O(1). |
| `extrair.find` | O(n) | O(m) | n = tamanho do texto, limitado a `MAX_TEXT_LENGTH` (1.000.000, ADR 0034; é a exceção ao limite de 64 do ADR 0008) e checado por `len` antes de varrer; m = documentos achados (no máximo n / 9). São 3 varreduras de regex sem retrocesso e cada candidato custa O(1). |
| `meses.number`, `name`, `abbreviation`, `is_valid` | O(1) | O(1) | O tamanho é checado (≤ 64) antes de copiar a entrada; a busca é num dicionário fixo de cerca de 70 chaves. |
| `uf.get`, `uf.is_valid`, `uf.neighbors` | O(1) | O(1) | Entrada acima de 64 caracteres é recusada por `len`; a normalização percorre no máximo 64 caracteres e a busca é num dicionário de tamanho fixo. |
| `feriados.holidays`, `is_holiday`, `easter` | O(1) | O(1) | No máximo 10 feriados por ano, e a Páscoa são cerca de 20 operações inteiras, sem laço. |
| `dias_uteis.is_business_day`, `next_business_day` | O(1) | O(1) | Uma consulta a `feriados.is_holiday` (O(1)); o próximo dia útil passa por, no máximo, uns dez dias seguidos. |
| `dias_uteis.add_business_days` | O(n) | O(1) | n = `abs(days)`, limitado a 10.000 (cerca de 40 anos, 50 ms): o laço anda um dia corrido por vez, e cada dia custa O(1). |
| `dias_uteis.count_business_days` | O(y) | O(1) | y = anos do intervalo (no máximo 7.997): semanas inteiras por aritmética, e uma chamada a `feriados.holidays` por ano. Com `optional_days=True`, mais um cálculo da Páscoa (O(1)) por dia consultado ou por ano (ADR 0027). |
| `_cli.main` | O(k) | O(1) | k = valores, linhas da entrada padrão ou `--quantidade` (no máximo 1000); cada validação, formatação ou geração é O(1); escolher o idioma é O(a), a = argumentos; conferir `--uf` é O(27) fixo; `dias_uteis somar` é O(d), d = `--dias` (até 10.000), e `contar` é O(y), y = anos do intervalo; `extrair achar` é O(n) em tempo e espaço, n = texto, limitado a `MAX_TEXT_LENGTH`; `boleto interpretar`, `boleto_arrecadacao` e `pix_copia_e_cola validar` são O(k) (entradas de até 64, 64 e 512 caracteres) (ADR 0025, 0026, 0028, 0029, 0035, 0038 e 0042). |
| `_utils.only_digits`, `only_alnum` | O(n) | O(n) | Uma passagem da regex, sem retrocesso. Só são chamadas depois da checagem de tamanho, então n <= 64 na prática. |
| `_deprecation.*` | O(1) por chamada | O(1) | Custo fixo de um `warnings.warn`; o repasse de argumentos é O(k), com k = número de argumentos nomeados. |

Medição (Python 3.10): `cpf.is_valid` leva cerca de 0,24 µs com entradas de
mil a dez milhões de caracteres, enquanto uma varredura linear (`only_digits`)
leva 7 µs para mil e 7 ms para um milhão. A diferença é a recusa antecipada.

## Estratégia de testes

| Camada | Onde | O que garante |
|---|---|---|
| Unitários (exemplos) | `tests/test_documents.py` | Casos válidos, inválidos e de borda. |
| Vetores oficiais | `tests/test_official_vectors.py` | O cálculo bate, passo a passo, com o exemplo da Receita e do Serpro. |
| Propriedades | `tests/test_properties.py` | Invariantes para milhares de entradas (hypothesis). |
| Site | `tests/test_docs.py` + workflow `docs.yml` | Todo exemplo e todo documento aparecem no site; o build estrito falha com link quebrado (ADR 0011). |
| Changelog | `tests/test_changelog.py` | Formato do CHANGELOG, ordem das versões e seção para a versão atual. |
| Contrato e API | `tests/test_api.py` | Todo documento cumpre o protocolo; a API pública não muda por acidente. |
| Documentação | doctests em `src/` | Os exemplos das docstrings funcionam. |
| Exemplos | `tests/test_examples.py` | Os scripts de `examples/` rodam. |
| Tipos | `tests/typing/` (mypy e pyright) | Os tipos públicos aceitam o uso certo e rejeitam o errado. |
| Pacote (integração) | `tests/test_packaging.py` + job `package` | O wheel instalado num ambiente limpo traz `py.typed`, a versão certa e nenhuma dependência. |
| Segurança | `tests/test_security.py` + job `security` | HTML, quebras de linha, bytes nulos e entradas gigantes são recusados; `pip-audit`, `zizmor` e regras S (bandit) do ruff. |
| Mutação | `mutmut` (job semanal) | Os testes pegam erros de verdade, não só passam pelas linhas. |
| Complexidade | `tests/test_complexity.py` | Entradas acima do limite são recusadas sem serem varridas (o custo não cresce com o tamanho da entrada). |
| Desempenho | `benchmarks/` | Referência para comparar antes e depois; o workflow semanal compara com a execução anterior e falha se algum caso ficar 2x mais lento. |

### Testes de mutação: telefone, dias úteis e feriados (2026-12-17)

Primeira rodada em `telefone`, `dias_uteis` e `feriados`: 59 sobreviventes,
quase todos em mensagens de erro (os testes só conferiam o tipo da exceção), mais
o `uf` repassado por `next_business_day` e o sorteio de zeros em
`telefone.generate`. Os testes novos comparam a mensagem inteira e matam todos
esses. Sobraram 5 sobreviventes **equivalentes**:

- `feriados.easter`: `+ 15` trocado por `- 15` (30 é múltiplo do módulo 30) e
  `(b + 8) // 25` trocado por `(b + 9) // 25` (conferido: nenhum ano de 2003 a
  9999 muda de resultado).
- `telefone._national_parts`: `find` trocado por `rfind` ao achar `(` ou `)`
  (nesse ponto há no máximo um de cada, então a posição é a mesma).
- `dias_uteis.add_business_days`: `days > 0` trocado por `days >= 0` (com
  `days == 0` o laço não roda e o passo não é usado).

Para rodar aqui foi preciso `also_copy` dos arquivos da raiz e da pasta `docs`,
e deixar de fora (`-k`) os testes de aviso de descontinuação e os de entradas
com quebra de linha no nome, que o `mutmut` não consegue reexecutar de dentro
da pasta `mutants/`. Esses testes seguem rodando no `pytest` normal.

### Testes de mutação: CLI de máscara e extração (2026-12-18)

Rodada em `_cli._mask_all`, `_cli._find_all` e `_cli._read_text` (ADR 0035), só
com `tests/test_cli.py`. Os testes novos mataram os mutantes das mensagens de
erro. Sobraram 13 sobreviventes **equivalentes**, sem efeito visível: `limit`
trocado por `MAX_TEXT_LENGTH + 2` ou `None` (o `find` continua recusando o
excesso; só muda quanto se lê), `encoding` omitido ou `"UTF-8"` (mesmo
codec; o omitido só difere em sistemas com outro codec padrão), e
`ensure_ascii` e `strict` do `zip` (os valores achados são ASCII e as tuplas têm
sempre 4 itens).

### Testes de mutação: CLI de boleto e Pix (2026-12-18)

Rodada em `_cli.py` (ADR 0038), só com `tests/test_cli.py`. No arquivo todo
sobraram 115 mutantes; 21 estão em linhas que o ADR 0038 criou ou mudou. Os
testes novos mataram 3: a chave de mensagem do `boleto` em `main` (um comando de
outro grupo caía em `KeyError`) e o limite de `_read_lines` trocado por
`max_length - 3`. Sobraram 18 sobreviventes, **equivalentes** ou só de texto:

- `_parse_boleto`: `holiday_years=None` no lugar de `False` (os dois são falsos)
  e `ensure_ascii` `None`, omitido ou `True` (os campos do JSON são ASCII).
- `_read_lines`: `limit` como `None` ou `max_length + 4` (a linha longa continua
  recusada; só muda quanto se lê) e o enchimento `"x" * (max_length + 1)`
  trocado por outro texto ou por `max_length + 2` (a checagem de tamanho recusa
  antes de olhar os caracteres).
- `_build_parser`: `metavar` e `help` de `--referencia`, a lista de documentos
  na ajuda e o `choices` do comando (o `main` recusa em seguida, com saída 2).
  Só mudam a ajuda e a mensagem, que não são API.

### Testes de mutação: Pix copia e cola (2026-12-18)

Rodada em `pix_copia_e_cola` (ADR 0037), só com `tests/test_pix_copia_e_cola.py`
(284 mutantes: 221 mortos e 63 sobreviventes). Os testes novos mataram 58:
as pontas da faixa 26 a 51 (o 51 entra, o 80 não), o limite de `MAX_PAYLOAD_LENGTH + 64`
na checagem antes do `strip`, os caracteres que o `strip` tira (`\v`, `\f`, `X`),
os valores no limite (valor de 13 caracteres, nome de 25), o campo 00 fora do
início e o texto inteiro de cada mensagem de erro. Sobraram 5 sobreviventes
**equivalentes**:

- `_crc16`: `"ascii"` trocado por `"ASCII"` (o mesmo codec).
- `_check_pix_account`: o padrão de `account.get("25", "")` trocado por `None`,
  omitido ou `"XXXX"` (3 mutantes): o laço só chega lá quando existe exatamente
  um entre o 01 e o 25, então o padrão nunca é usado.
- `_check_structure`: `fields.get("52", "")` trocado por `"XXXX"`: o `XXXX`
  também não passa por `[0-9]{4}`, e o resultado é o mesmo erro.

Para rodar aqui foi preciso o mesmo `also_copy` das rodadas anteriores.

### Testes de mutação nos módulos antigos (2026-12-17, antes da primeira publicação)

Rodada nos módulos de CPF, CNPJ, CEP, PIS, placa, RENAVAM, CNH, CNS, título de
eleitor, certidão, boleto, chave Pix, inscrição estadual, `_utils` e `uf`:
1.885 mutantes mortos, 4 por *timeout* e 101 sobreviventes. Para rodar foi preciso
o mesmo `also_copy` e os mesmos `-k` da rodada anterior, mais `--ignore` de
`tests/test_complexity.py` (o `mutmut` não reencontra os testes com acento no
nome). Os sobreviventes:

- **Equivalentes** (já conhecidos): `digits[0]` trocado por `digits[1]` na
  checagem de sequência repetida (15), `zip(strict=...)` (29), `index` por
  `rindex` em `placa.to_old`, `10119997` por `10119998` em `_fill_go`, `or`
  por `and` em `cnpj.is_valid`, `digits[33:48]` no `boleto` (a linha tem 47
  dígitos) e o padrão de `masked` em `generate` (CNH e RENAVAM).
- **Avisos de descontinuação de `cnpj.format`** (14): o `-k` da rodada
  deixa de fora os testes de aviso; no `pytest` normal eles rodam.
- **Texto das mensagens de erro** (28): só a caixa ou o prefixo muda (ex.:
  `cpf inválido`). O texto não é API (`VERSIONAMENTO.md`, seção 2).
- **Gaps reais, de baixo risco**: o limite superior de `randint` mais 1 em
  `certidao.generate` (serventia, livro, termo) e `titulo_eleitor.generate`
  (probabilidade de cerca de 1 em 10^5 a 10^8 por sorteio, e só um RNG falso
  mata o mutante), e `continue` trocado por `break` na repetição do
  `generate` de CNH, RENAVAM, PIS e CPF (chance de 10^-8 a 10^-9).

### Resultado dos testes de mutação (2026-12-15, após a revisão de segurança)

282 mutantes: 275 mortos, 2 por *timeout* (laço infinito, também detectados) e
5 sobreviventes **equivalentes**, isto é, que não mudam o comportamento e por
isso nenhum teste pode matá-los:

- `digits[0] * N` trocado por `digits[1] * N` na checagem de sequência repetida
  (em `cpf.is_valid`, `cnpj.is_valid`, `cpf.generate`, `cnpj.generate`): se todos
  os caracteres são iguais, o 1º e o 2º são o mesmo.
- `or` trocado por `and` em `cnpj.is_valid` na checagem de tamanho: com tamanho
  errado, `chars[12:]` nunca tem 2 caracteres e a comparação final dá `False`.
- `cast(F, wrapper)` trocado por `cast(None, wrapper)`: `cast` não faz nada em
  tempo de execução.
- `_CONVERSION.index` trocado por `_CONVERSION.rindex` em `placa.to_old`: as
  letras de A a J aparecem uma vez só na tabela, então as duas buscas dão o
  mesmo resultado.
- Em `renavam`: `zip(..., strict=True)` trocado por `strict=False` ou sem
  `strict` no cálculo do DV (a base sempre tem os mesmos 10 dígitos dos
  pesos), e o padrão de `masked` em `generate` trocado (o RENAVAM não tem
  máscara, então `masked` não muda o resultado).
- Em `inscricao_estadual`: `zip(..., strict=True)` trocado por
  `strict=False` ou sem `strict` em `_weighted` (os pesos têm sempre o tamanho
  da base); e, em `_fill_go`, o
  limite `10119997` trocado por `10119998` (10119998 tem resto 3, então a
  exceção do resto 1 nunca se aplica a ele).
- Em `cnh`: `zip(..., strict=True)` trocado por `strict=False` ou sem `strict`
  (a base sempre tem os 9 dígitos dos pesos), e o padrão de `masked` em
  `generate` trocado (a CNH não tem máscara, então `masked` não muda nada).

- Em `feriados.easter`: `(b + 8) // 25` trocado por `(b + 9) // 25` (só
  muda `f` nos séculos 41, 66 e 91, e nesses o `g` dá o mesmo resultado) e
  `+ 15` trocado por `- 15` no cálculo de `h` (15 e -15 são iguais módulo 30).
  O teste compara a Páscoa de todos os anos de 2003 a 9999 com a
  `python-dateutil`.

Um sobrevivente **fora** desta lista indica um teste faltando.
