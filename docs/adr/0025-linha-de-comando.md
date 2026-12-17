# 0025. Linha de comando: `pybrdocs <documento> <comando>`

- **Status:** Aceito
- **Data:** 2026-12-17

## Contexto

Quem quer conferir um CPF no terminal, num `Makefile` ou num script de shell
hoje precisa abrir o Python. Uma linha de comando pequena cobre esse uso sem
tirar nada da biblioteca.

Conferido contra as regras do projeto, ela **não contradiz** nenhuma:

- não é um não-objetivo de `docs/arquitetura.md` (não consulta serviço
  externo, não é integração com outro pacote, não anonimiza);
- usa só `argparse`, da biblioteca padrão: zero dependências (ADR 0002);
- reaproveita `validate` e `format`, então a entrada continua estrita e
  limitada a 64 caracteres (ADR 0008) e as mensagens não repetem o valor
  (ADR 0006);
- as funções `is_valid`, `format` e `generate` seguem sem I/O (ADR 0004 e
  princípio 2): o I/O fica só em `pybrdocs._cli`, que a biblioteca nunca
  importa. A regra "nada de I/O no pacote" é sobre a API, e a CLI é a borda.

## Decisão

Comando `pybrdocs` (entry point em `[project.scripts]`, além de
`python -m pybrdocs`), com a forma `pybrdocs <documento> <comando> [valores]`:

| Comando | O que faz | Saída |
|---|---|---|
| `validar` | `validate` em cada valor | `válido` ou `inválido: <motivo>`, uma linha por valor, sem repetir o valor; `-q` não escreve nada |
| `formatar` | `format` em cada valor | o valor formatado; erro no stderr (`valor N: <motivo>`) |
| `gerar` | `generate` | um número por linha; `--mascara`, `--semente N`, `-n/--quantidade` (1 a 1000), `--alfanumerico` (só `cnpj`) |

- **Códigos de saída:** 0 tudo certo; 1 algum valor inválido; 2 uso
  incorreto (documento ou comando desconhecido, opção que não vale no
  comando, `gerar` num documento que não gera).
- **Entrada:** sem valores (ou com `-`), lê uma linha por valor da entrada
  padrão. Cada linha é lida em pedaços de no máximo 67 caracteres; o resto de
  uma linha longa é descartado e a linha é recusada (ADR 0008), sem guardar
  tudo na memória.
- **Documentos:** os que cumprem `pybrdocs.types.Document`, com o nome do
  módulo (`titulo_eleitor` também como `titulo-eleitor`). A inscrição estadual
  (UF obrigatória; entrou no ADR 0028) e os dados de referência (`uf`, `feriados`, `nome`...) ficam
  de fora; entram depois se houver pedido.
- **Idioma:** comandos, ajuda e mensagens em português, como o resto da
  documentação. Os nomes no código seguem em inglês.
- **Contrato público:** só os comandos, as opções, os códigos de saída e o
  formato `válido` / `inválido: ...` da saída. O texto do motivo não é API
  (como as mensagens de erro, `VERSIONAMENTO.md` seção 2). `pybrdocs._cli`
  é interno.

## Alternativas descartadas

- **`pybrdocs validar cpf ...`** (comando primeiro): o pedido original e a
  leitura natural ("cpf validar") põem o documento primeiro.
- **Sem entry point**, só `python -m pybrdocs`: funciona, mas `pipx install
  pybrdocs` e `uv tool install pybrdocs` ficam sem o comando `pybrdocs`. O
  entry point custa uma linha no `pyproject.toml` e não traz dependência.
- **Repetir o valor na saída** (`158.813.998-03: válido`): ajuda a ler lotes,
  mas põe CPFs em logs de CI e de shell. A saída segue a ordem da entrada, e
  quem precisa casar usa `paste` ou `-q` por linha.
- **`click`, `typer` ou `rich`:** dependências (ADR 0002).
- **Saída em JSON, `--formato`, `--json`:** API maior sem pedido concreto.

## Consequências

- Nova superfície pública (a CLI) e um módulo sem I/O a menos na regra "nada
  de I/O no pacote": o I/O é só `print` e leitura da entrada padrão em
  `_cli.py`.
- `python -m pybrdocs cpf validar 158.813.998-03` passa o CPF pelo histórico
  do shell; é escolha de quem usa, e a ajuda sugere a entrada padrão para
  lotes.
- Cada documento novo que cumprir o contrato precisa entrar em `_DOCUMENTS`
  em `_cli.py` (`tests/test_cli.py` percorre a lista).
- Complexidade: O(k) em tempo e O(1) em espaço, com k = valores (ou linhas),
  ou a `--quantidade`, limitada a 1000 (ADR 0010).
