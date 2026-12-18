# Extração de CPF, CNPJ e CEP de texto livre

`pybrdocs.extrair` acha documentos **dentro** de um texto, útil para limpar
dados (observações de cadastro, e-mails, logs). Não é documento e fica fora do
contrato dos documentos (ver o
[ADR 0034](../adr/0034-extracao-de-texto-livre.md)).

```python
from pybrdocs import extrair

extrair.find("CPF 158.813.998-03, CEP 01001-000.")
# (Match(kind='cpf', value='158.813.998-03', start=4, end=18),
#  Match(kind='cep', value='01001-000', start=24, end=33))
```

Cada `Match` traz o tipo (`"cpf"`, `"cnpj"` ou `"cep"`), o trecho como está no
texto e as posições `start` e `end` (`texto[start:end] == value`). Para padronizar,
use o `format` do módulo; para esconder, `mascara.mask` com as posições.

## O que conta como documento

| Documento | Aceito | Conferência |
|---|---|---|
| CPF | `158.813.998-03` ou 11 dígitos | dígitos verificadores |
| CNPJ | `12.ABC.345/01DE-35` ou 14 caracteres (letras maiúsculas) | dígitos verificadores |
| CEP | só `01001-000` (com hífen) | formato; não é `00000-000` |

O CEP só vale com hífen porque não tem dígito verificador: sem o hífen, qualquer
número de 8 dígitos (matrícula, valor, data) seria candidato.

## Como evita falsos positivos

- Sem letra ou dígito ASCII colado antes ou depois: `1158.813.998-03`,
  `158.813.998-031` e `A158.813.998-03` não dão CPF.
- Sem fazer parte de uma sequência maior ligada por `.`, `-` ou `/`:
  `1.158.813.998-03` não dá CPF e `91234-5678` (telefone) não dá CEP.
- Um candidato com dígito verificador errado é descartado. Ainda assim, um
  número de 11 dígitos de outra origem passa no CPF por acaso em cerca de 1 de
  cada 100 casos: achar não é confirmar que é um CPF.

## Limite e custo

O texto pode ter até `MAX_TEXT_LENGTH` = 1.000.000 de caracteres; acima disso
`find` lança `InvalidLength`, sem repetir o texto. Quem tem arquivos maiores lê em
pedaços (por linha). Tempo O(n) e espaço O(m), com n = tamanho do texto e m =
documentos achados. As expressões regulares usam só classes de caracteres e
lookarounds de largura fixa (sem retrocesso, sem ReDoS). É a única função da
biblioteca fora do limite de 64 caracteres do ADR 0008.

`find` só acha: não mascara nem remove nada do texto. `TypeError` para quem não
é `str`.

## Fonte

As regras de cada documento estão nas páginas de [CPF](cpf.md), [CNPJ](cnpj.md)
e [CEP](cep.md). Os limites de palavra e a exigência do hífen no CEP são decisão
do projeto, **sem fonte oficial**.
