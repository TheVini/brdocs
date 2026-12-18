# 0042. Linha de comando: `boleto_arrecadacao` (`validar`, `formatar`, `interpretar`)

- **Status:** Aceito
- **Data:** 2026-12-18

## Contexto

O módulo `pybrdocs.boleto_arrecadacao` (ADR 0039) deixou a linha de comando para
outro PR. O ADR 0038 levou `boleto interpretar` e `pix_copia_e_cola validar` para
a CLI. O pedido do Vinicius: levar o boleto de arrecadação para a CLI com os três
comandos de uma vez (`validar`, `formatar` e `interpretar`).

Conferido contra `docs/arquitetura.md`, `VERSIONAMENTO.md` e os ADRs: **não
contradiz** nenhum. É cálculo local, sem rede, só com a biblioteca padrão (ADR
0002); só acrescenta um documento na CLI, sem mudar nada que existe
(`VERSIONAMENTO.md`); a entrada segue o limite de 64 caracteres (ADR 0008, que
comporta 48 dígitos com separadores); nenhuma mensagem repete o valor recebido
(ADR 0006).

## Decisão

1. **Novo documento `boleto_arrecadacao`** (também `boleto-arrecadacao`), com os
   comandos `validar`, `formatar` e `interpretar` (apelido `parse`). Não tem
   `gerar`, como o `boleto`: `gerar` sai com código 2.
2. **`validar` e `formatar`** são os de qualquer documento (ADR 0025): aceitam a
   linha digitável de 48 dígitos ou o código de barras de 44. `formatar` devolve
   a linha em 4 blocos `00000000000-0`; o código de barras volta só com os
   dígitos (ADR 0039).
3. **`interpretar`** chama `boleto_arrecadacao.parse` em cada valor, nos
   argumentos ou, sem valores ou com `-`, uma linha por valor da entrada padrão.
   - Saída padrão: `segmento`, `identificador` e `valor`, separados por
     tabulação, com o valor como `10.99`. Valor vazio quando o boleto não traz
     valor em reais (identificador 7 ou 9, ou campo zerado).
   - `--json`: um objeto por linha com `segment`, `value_id` e `amount` (texto,
     `null` se faltar).
   - Boleto recusado vai para o stderr como `valor N: <motivo>` e a saída é 1.
4. **Sem `--referencia`:** o boleto de arrecadação não tem fator de vencimento e
   `parse` não lê data (ADR 0039). `--referencia` junto com
   `boleto_arrecadacao` é erro de uso (código 2).
5. **Contrato público:** o documento `boleto_arrecadacao` com seus três comandos
   (e o apelido `parse`), as colunas e as chaves do JSON, e os códigos de saída.
   O texto dos motivos e da ajuda não é API.

## Alternativas descartadas

- **Só `validar` e `formatar` agora e `interpretar` depois:** o pedido foi levar
  tudo junto, e `interpretar` reaproveita a rotina do `boleto`.
- **Aceitar 48 dígitos em `boleto validar`:** mudaria o resultado de uma função
  existente (ADR 0039); a CLI segue a biblioteca, com um documento por módulo.
- **Mostrar o vencimento:** a posição depende da empresa e `parse` não a lê
  (ADR 0039).

## Consequências

- Nova superfície pública na CLI; mudar colunas, chaves ou códigos depois é
  **QUEBRA**.
- Quem lida com os dois boletos escolhe `boleto` ou `boleto_arrecadacao` pelo
  primeiro dígito; a CLI não adivinha.
- Complexidade (ADR 0010): O(k) em tempo e O(1) em espaço, k = valores ou linhas;
  cada validação, formatação e `parse` é O(1) com a entrada limitada a 64
  caracteres.
