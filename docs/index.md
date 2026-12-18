# pybrdocs

> 🇬🇧 [Guide and API reference in English](en/index.md) (ADR 0043).

Valide, formate e gere documentos brasileiros em Python: **CPF**, **CNPJ**
(inclusive o novo formato **alfanumérico**, que a Receita Federal emite desde
julho de 2026), **CEP**, **PIS/PASEP/NIS/NIT**, **placa de veículo** (antiga e
Mercosul), **RENAVAM**, **CNH**, **CNS**, **título de eleitor**, **certidão** (matrícula), **boleto** (cobrança e arrecadação), **chave Pix aleatória** e o **Pix copia e cola** (formato e CRC16), **inscrição estadual** (algumas UFs) e **telefone**. Sem dependências,
tipada e testada.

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
| CNPJ alfanumérico | ✅ | ✅ | ✅ `alphanumeric=True` | Regra da IN RFB 2.229/2024. |
| CEP | ✅ (só formato) | ✅ | | Não confirma se o CEP existe. |
| PIS/PASEP/NIS/NIT | ✅ | ✅ | ✅ | Mesmo número de 11 dígitos. Regra sem fonte oficial (ver [algoritmo](algoritmos/pis.md)). |
| Placa de veículo | ✅ (só formato) | ✅ | ✅ | Antiga e Mercosul, com conversão entre os dois (ver [como funciona](algoritmos/placa.md)). |
| RENAVAM | ✅ | ✅ | ✅ | Portaria Denatran 27/2013; parte da regra conferida só com outras bibliotecas (ver [algoritmo](algoritmos/renavam.md)). |
| CNH (número de registro) | ✅ | ✅ | ✅ | Parte da regra sem fonte oficial (ver [algoritmo](algoritmos/cnh.md)). |
| CNS (Cartão SUS) | ✅ | ✅ | ✅ | Cálculo do guia da ANS; primeiro dígito e máscara sem fonte oficial (ver [algoritmo](algoritmos/cns.md)). |
| Título de eleitor | ✅ | ✅ | ✅ | Estrutura da Resolução TSE 23.659/2021; os pesos e a exceção de SP e MG **não têm fonte oficial** (ver [algoritmo](algoritmos/titulo_eleitor.md)). |
| Certidão (matrícula de 32 dígitos) | ✅ | ✅ | ✅ | Estrutura do Provimento CNJ 149/2023; o cálculo do DV **não tem fonte oficial** e não foi conferido com uma segunda biblioteca (ver [algoritmo](algoritmos/certidao.md)). |
| Boleto de cobrança (linha digitável e código de barras) | ✅ | ✅ | | Só tamanho e dígitos verificadores; regra de uma especificação bancária que segue o padrão Febraban (ver [como funciona](algoritmos/boleto.md)). |
| Boleto de arrecadação (48 dígitos, contas de consumo e tributos) | ✅ | ✅ | | Tamanho, identificador de valor e dígitos verificadores, pelo layout público da Febraban (ver [como funciona](algoritmos/boleto_arrecadacao.md)). |
| Chave Pix aleatória | ✅ (só formato) | ✅ | ✅ | UUID do DICT, formato do Banco Central (ver [como funciona](algoritmos/pix_aleatoria.md)). Só esta chave: as outras têm módulo próprio ou não têm regra única. |
| Pix copia e cola | ✅ (formato e CRC16) | | | Não é documento: confere o código do BR Code (ver [como funciona](algoritmos/pix_copia_e_cola.md)). Até 512 caracteres. Não confirma se a chave ou a cobrança existe. |
| Inscrição estadual (todas as 27 UFs) | ✅ | ✅ | ✅ | A UF é obrigatória (`uf="SP"`); as outras UFs entram aos poucos. Regras do Sintegra, com lacunas sinalizadas (ver [como funciona](algoritmos/inscricao_estadual.md)). |

Além dos documentos, o módulo `uf` traz a tabela das 27 UFs (sigla, nome,
código do IBGE, região e UFs vizinhas), com dados do IBGE (ver
[UFs e vizinhos](algoritmos/uf.md)).

## Dados de referência

- **Meses:** `meses.name("March")` dá `'março'`, `meses.abbreviation(9, lang="en")`
  dá `'Sep'`. Aceita número, nome ou abreviação em português ou inglês (ver o
  [guia](guia.md#meses-portugues-e-ingles)).

Além dos documentos, `pybrdocs.feriados` calcula os **feriados nacionais** (e os
estaduais de AC, AM, BA, CE, DF, ES, GO, MA, MG, MS, PA, PB, PE, PI, RJ, RN, RO, RS, SC, SE e SP) de 2003 a 9999 por regra, sem tabela (ver [como funciona](algoritmos/feriados.md)).

## Por que usar

- **Zero dependências:** instalar o `pybrdocs` não traz nenhum outro pacote.
- **CNPJ alfanumérico** pelo algoritmo oficial da Receita, conferido passo a
  passo contra o exemplo publicado. [Veja como funciona](algoritmos/cnpj.md).
- **Tipada** (`mypy --strict` e `pyright` strict) e com 100% de cobertura de
  testes, testes de propriedade e de mutação.
- **Segura por padrão:** recusa HTML, quebras de linha e entradas gigantes, e
  as mensagens de erro nunca repetem o número recebido (LGPD).
- **Estável:** nada muda sem aviso prévio. Veja a
  [política de versionamento](projeto/versionamento.md).

## Próximos passos

- [Guia de uso](guia.md): o comportamento de cada função, com exemplos.
- [Exemplos](exemplos.md): formulários, planilhas, pandas, Pydantic e mais.
- [Referência da API](referencia.md): gerada das docstrings do código.
