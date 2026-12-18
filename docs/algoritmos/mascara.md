# Mascaramento de CPF e CNPJ

`pybrdocs.mascara` esconde parte de um CPF ou CNPJ para você mostrar o número em
log, relatório ou tela sem expor tudo (LGPD). Não é documento: não valida nem
gera, e fica fora do contrato dos documentos (ver o
[ADR 0033](../adr/0033-mascaramento-de-documentos.md)).

```python
from pybrdocs import mascara

mascara.mask("158.813.998-03")  # '***.813.998-**'
mascara.mask("15881399803")  # '***.813.998-**' (com ou sem máscara)
mascara.mask("12.ABC.345/01DE-35")  # '**.***.345/01DE-**' (CNPJ alfanumérico)
mascara.mask("12abc34501de35")  # '**.***.345/01DE-**'
```

## O padrão

O tamanho decide o documento: 11 dígitos são um CPF e 14 caracteres são um
CNPJ (numérico ou alfanumérico). A saída sempre leva a pontuação, e o que fica
escondido vira `*`.

| Documento | Escondido | Visível |
|---|---|---|
| CPF | 3 primeiros e 2 últimos dígitos | 6 dígitos do meio |
| CNPJ | 5 primeiros e 2 últimos caracteres | 7 caracteres do meio |

## O que a função não faz

- **Não confere os dígitos verificadores.** `mask("158.813.998-04")` mascara
  do mesmo jeito. Chame `cpf.is_valid` antes se precisar dessa garantia.
- **Não anonimiza.** Os dígitos verificadores saem do cálculo, então esconder
  os 2 últimos não esconde nada de fato: sobram cerca de 1.000 CPFs candidatos
  (só os 3 primeiros dígitos ficam em aberto), e o número ainda pode ser
  cruzado com outros dados. Serve para reduzir a exposição, não para tornar o
  dado anônimo no sentido da LGPD.
- **Não mascara texto livre.** Só recebe o número sozinho. Um valor já
  mascarado (com `*`) é recusado, em vez de repetido.

## Erros

A entrada segue as regras dos documentos (ADR 0008): só letras e dígitos
ASCII, espaços, `.`, `-` e `/`, no máximo 64 caracteres. Fora disso, ou com
tamanho diferente de 11 e 14, `mask` lança `InvalidFormat` ou `InvalidLength`
(são `ValueError`), e `TypeError` para quem não é `str`. As mensagens nunca
repetem o valor recebido.

## Fonte

Não existe padrão oficial de máscara. O de CPF segue o costume dos portais do
governo (3 primeiros dígitos e dígitos verificadores escondidos), **escrito de
memória, sem fonte oficial conferida**; o de CNPJ é a mesma ideia e decisão do
projeto. Mudar as posições visíveis é uma **QUEBRA** (ver o
[VERSIONAMENTO](../projeto/versionamento.md)).
