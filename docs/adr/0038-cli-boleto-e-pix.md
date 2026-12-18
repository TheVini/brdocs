# 0038. Linha de comando: `boleto interpretar` e `pix_copia_e_cola validar`

- **Status:** Aceito
- **Data:** 2026-12-18

## Contexto

`pybrdocs.boleto.parse` (ADR 0036) e `pybrdocs.pix_copia_e_cola` (ADR 0037)
existem só como biblioteca. O boleto já tinha `validar` e `formatar` na CLI (é
um documento); o Pix copia e cola, não. O pedido: levar os dois para a CLI, como
foi feito com `mascara` e `extrair` (ADR 0035).

Conferido contra as regras do projeto, ele **não contradiz** nenhuma:

- é cálculo local, sem rede (`docs/arquitetura.md`); só `argparse`, `json` e
  `datetime` da biblioteca padrão (ADR 0002);
- `VERSIONAMENTO.md`: só acrescenta um comando, uma opção e um documento na
  CLI; comandos, opções, saídas e códigos de saída que existem não mudam;
- o limite de 512 caracteres do Pix já é exceção aceita ao ADR 0008 (ADR 0037),
  e vale na CLI só para esse módulo;
- ADR 0006: nenhuma mensagem repete o valor recebido.

## Decisão

1. **`boleto interpretar` (apelido `parse`)** chama `boleto.parse` em cada
   valor (linha digitável ou código de barras, nos argumentos ou, sem valores
   ou com `-`, uma linha por valor da entrada padrão, com o limite de 64
   caracteres do ADR 0008).
   - Saída padrão: `banco`, `moeda`, `valor` e `vencimento` separados por
     tabulação, com o valor como `160.00` (ponto, duas casas) e o vencimento
     `AAAA-MM-DD`. Campo vazio quando o boleto não traz o dado.
   - `--json`: um objeto por linha (JSON Lines) com `bank`, `currency`,
     `amount` (texto, para não perder casas decimais) e `due_date`, `null` se
     faltar.
   - `--referencia AAAA-MM-DD` (`--reference`): a data de referência que
     `parse` exige (ADR 0036). **Sem ela vale a data de hoje**, lida na CLI; a
     biblioteca continua sem ler o relógio. Aceita anos de 1 a 9999 (um boleto
     antigo pede uma referência antiga). Data inválida é erro de uso (código 2).
   - Boleto recusado vai para o stderr como `valor N: <motivo>` e a saída é
     **1**, como em `validar` e `formatar`.
2. **`pix_copia_e_cola validar` (apelido `validate`)** chama
   `pix_copia_e_cola.validate`. Não é documento: fica fora de `_DOCUMENTS` e só
   aceita `validar` (`formatar` e `gerar` dão código 2). Também vale
   `pix-copia-e-cola`. A saída é a de `validar` dos outros documentos
   (`válido` ou `inválido: <motivo>`, `-q`, saída 1 se inválido).
3. **Entrada do Pix:** o código vem como **um** argumento entre aspas (tem
   espaços) ou, sem argumentos, uma linha por código na entrada padrão. O
   limite por linha é `MAX_PAYLOAD_LENGTH` (512); linha maior é lida só até o
   limite, descartada e recusada.
4. **Cada opção só onde vale:** `--referencia` só em `interpretar`; `--json` em
   `achar` e em `interpretar`; `--silencioso` e `--mascara` não valem em
   `interpretar`; `interpretar` só existe no `boleto`. Erros de uso saem com 2.
5. **Contrato público:** o comando `interpretar` do `boleto` e seu apelido
   `parse`, `--referencia`/`--reference`, o grupo `pix_copia_e_cola` com
   `validar`/`validate`, as colunas e as chaves do JSON, e os códigos de saída.
   O texto dos motivos e da ajuda não é API.

## Alternativas descartadas

- **`boleto ler`, `boleto parse` só em inglês ou `boleto info`:** `interpretar`
  segue o português da CLI (ADR 0026) e `parse` é o apelido do nome da função.
- **Exigir `--referencia`:** quem só quer olhar um boleto teria de digitar a
  data de hoje toda vez; o padrão "hoje" é o que a pessoa espera, e a opção
  permite fixar a data para resultado repetível.
- **`amount` como número no JSON:** vira `float` na maioria dos leitores e pode
  perder centavos; texto não perde.
- **Pix `formatar`/`gerar`:** o módulo não tem as funções (ADR 0037).
- **Ler o Pix só dos argumentos, sem entrada padrão:** quebraria o padrão da
  CLI e o uso em `cat codigos.txt | pybrdocs ...`.

## Consequências

- Nova superfície pública na CLI; mudar colunas, chaves ou códigos depois é
  **QUEBRA**.
- `interpretar` sem `--referencia` depende do dia em que roda: o mesmo boleto
  pode dar outro vencimento perto da virada de ciclo do fator (ADR 0036). Para
  resultado repetível, passe `--referencia`.
- O Pix copia e cola pode trazer nome e cidade do recebedor; a CLI não os
  escreve, só diz se é válido e por quê.
- Complexidade (ADR 0010): ambos O(k) em tempo e O(1) em espaço, k = valores ou
  linhas; cada `parse` e cada `validate` é O(1) com a entrada limitada (64 e
  512 caracteres).
