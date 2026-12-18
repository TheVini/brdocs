# 0035. Linha de comando: `mascara mascarar` e `extrair achar`

- **Status:** Aceito
- **Data:** 2026-12-18

## Contexto

Os ADR 0033 (`pybrdocs.mascara.mask`) e 0034 (`pybrdocs.extrair.find`) deixaram
a linha de comando "para outro PR". O pedido veio: mascarar um CPF ou CNPJ e
achar documentos num texto sem abrir o Python (limpeza de planilhas e logs,
`Makefile`, shell).

Conferido contra as regras do projeto, ele **não contradiz** nenhuma:

- mascarar é objetivo para CPF e CNPJ (ADR 0033) e achar documentos em texto
  também (ADR 0034); a CLI só expõe essas funções (ADR 0025, 0026, 0028, 0029);
- só `argparse`, `json` e `open` da biblioteca padrão (ADR 0002); as funções
  da biblioteca seguem sem I/O, e o I/O fica na borda, em `_cli.py` (ADR 0025);
- `VERSIONAMENTO.md`: só acrescenta grupos, comandos e opções; nada do que
  existe muda;
- a saída em JSON é a exceção ao ADR 0025, que a descartou "sem pedido
  concreto": agora há pedido, e só para `achar`, onde a saída tem campos
  (tipo, valor, posições).

## Decisão

1. **Dois grupos de comandos**, como `dias_uteis` (ADR 0029): `mascara` e
   `extrair`, com um comando cada, e apelidos em inglês (ADR 0026).

   | Grupo e comando (apelido) | Função | Saída |
   |---|---|---|
   | `mascara mascarar` (`mask`) | `mascara.mask` | um número mascarado por linha |
   | `extrair achar` (`find`) | `extrair.find` | uma linha por achado: `tipo`, `valor`, `início` e `fim` separados por tabulação |

2. **`mascarar`:** valores nos argumentos ou, sem valores (ou com `-`), uma
   linha por valor da entrada padrão, com o limite de 64 caracteres por linha
   (ADR 0008 e 0025). Valor recusado (tamanho, formato, já mascarado) vai para
   o stderr como `valor N: <motivo>`, sem repetir o valor (ADR 0006), e a
   saída é **1**, como no `validar`.
3. **`achar`:** o texto vem dos argumentos (juntados por um espaço), de
   `--arquivo ARQ` (`--file`; UTF-8, bytes inválidos viram `U+FFFD`; `-` é a
   entrada padrão) ou, sem nenhum dos dois (ou com `-`), da entrada padrão
   inteira. Argumentos junto com `--arquivo` é uso incorreto. A leitura para
   em `MAX_TEXT_LENGTH + 1` caracteres (ADR 0034), então um arquivo enorme não
   vai todo para a memória; acima do limite sai **2** com a mensagem "texto
   longo demais", sem repetir o texto.
4. **Opções de `achar`:** `--json` escreve uma lista JSON de objetos com
   `kind`, `value`, `start` e `end` (uma linha, `[]` se nada for achado);
   `--mascara` (`--mask`) mostra CPF e CNPJ mascarados (o CEP não é dado a
   esconder e sai como achado; as posições não mudam); `-q` não escreve nada.
5. **Códigos de saída de `achar`, como o `grep`:** **0** achou algo, **1** não
   achou nada, **2** uso incorreto, texto longo demais ou arquivo ilegível (a
   mensagem não traz o caminho nem o conteúdo). O "1" aqui é "resultado
   negativo", o mesmo papel do `validar` e do `verificar`.
6. **Cada opção só onde vale:** `--json` e `--arquivo` só em `achar`;
   `--mascara` em `gerar` e em `achar`; `--silencioso` em `validar`,
   `verificar` e `achar`; os comandos de um grupo não valem nos outros (código
   2).
7. **Privacidade (LGPD):** a entrada pode ter dado pessoal. A CLI não registra
   nada e não escreve nada além dos achados (e, com `--mascara`, só mascarados);
   mensagens de erro nunca repetem o texto, o valor nem o nome do arquivo.
   Quem não quer o número inteiro na saída usa `--mascara`.
8. **Contrato público:** os grupos, os comandos e apelidos, `--json`,
   `--arquivo`/`--file`, o formato de saída (colunas separadas por tabulação e
   as chaves do JSON) e os códigos de saída. O texto dos motivos e da ajuda
   não é API.

## Alternativas descartadas

- **Comandos `mask` e `find` de primeiro nível** (`pybrdocs find ...`): quebra
  o padrão `<documento> <comando>` (ADR 0025 e 0029).
- **`achar` sempre com saída 0:** quem usa em `if` ou `&&` não distinguiria
  "achou" de "não achou" sem ler a saída.
- **Um PR para cada comando:** os dois mexem nas mesmas partes de `_cli.py` e
  na mesma ajuda; juntos o PR continua pequeno.
- **Ler o arquivo em pedaços e achar por pedaço:** um documento cortado na
  fronteira do pedaço se perderia; o limite de 1.000.000 já é pequeno.
- **Remover ou substituir o trecho no texto** (`--redigir`): "mascarar texto
  livre" segue fora (ADR 0033 e 0034).

## Consequências

- Nova superfície pública na CLI; mudar colunas, chaves ou códigos depois é
  **QUEBRA**.
- `achar` lê até 1.000.001 caracteres na memória (cerca de 4 MB no pior caso);
  é o único comando da CLI que não processa linha a linha.
- Os valores achados são escritos no stdout: se ele for para um log, o CPF
  vai junto. A ajuda e a documentação sugerem `--mascara`.
- Complexidade (ADR 0010): `mascarar` O(k) em tempo e O(1) em espaço, k =
  valores; `achar` O(n) em tempo e O(n) em espaço, n = texto, limitado a
  `MAX_TEXT_LENGTH`.
