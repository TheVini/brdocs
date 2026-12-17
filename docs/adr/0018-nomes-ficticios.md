# 0018. Nomes fictícios: um módulo fora do contrato de documento

- **Status:** Aceito
- **Data:** 2026-12-16

## Contexto

O `pybrdocs` foi pensado para documentos (ver `docs/arquitetura.md`): validar,
formatar e gerar números com regra oficial. Quem usa o `generate` monta
pessoas e empresas fictícias para testes e, junto do CPF, quase sempre
precisa de um nome. Nome não é documento: não tem dígito verificador, nem
formato oficial, então não há o que validar. Em 2026-12-16 o Vinicius pediu um
gerador de nomes, sobrenomes e nomes completos "baseado em nomes comuns no
Brasil", com qualquer quantidade de sobrenomes, e escolheu mantê-lo dentro do
`pybrdocs` (em vez de um pacote separado ou de um exemplo). No mesmo dia ele
decidiu ampliar o escopo da biblioteca para dados de referência brasileiros,
decisão registrada no ADR 0017 (em PR próprio). Este ADR trata só das
escolhas do módulo de nomes.

O IBGE publicou em 2025-11-04 o "Nomes no Brasil" do Censo Demográfico 2022:
o ranking nacional de nomes (por sexo) e de sobrenomes, só com frequências
agregadas (nota técnica:
<https://censo2022.ibge.gov.br/nomes/nota_tecnica/notatecnica.pdf>). O IBGE
agrupa os nomes sem acentos e conta como sobrenome tudo o que vem depois do
primeiro nome, inclusive "Maria", "Júnior" e "Filho". Não achamos uma licença
explícita para esses dados (ver "Consequências").

## Decisão

- Um módulo, `pybrdocs.nome`, só com geração: `first_name`, `last_name` e
  `full_name`, todos com parâmetros **só por nome** e `rng` como no ADR 0007.
  Ele **não cumpre** o protocolo `Document`, não tem `is_valid`, `format` nem
  `validate`, e fica fora de `DOCUMENTS` em `tests/test_api.py`.
- `full_name(first_names=1, surnames=2, sex=None, particles=True)`: de 1 a 200
  nomes e de 1 a 200 sobrenomes, sem repetir nenhum dentro do mesmo nome. Num
  nome composto todos os nomes são do mesmo sexo.
- Dados embutidos em `_name_data.py` (privado): os 200 nomes femininos, os 200
  masculinos e os 200 sobrenomes mais frequentes do ranking do IBGE, só os
  nomes, sem frequências. O sorteio é uniforme entre eles, e não ponderado
  pela frequência real: é mais simples, dá dados de teste variados e não
  guarda números que mudam a cada censo.
- O que é decisão nossa, e não do IBGE, fica sinalizado no código e no site:
  os acentos (postos de memória), os filtros da lista de sobrenomes (tirar
  prenomes, Júnior, Filho, Neto, Sobrinho e grafias que parecem erro de
  digitação) e a tabela de partículas ("da Silva", "dos Santos"), também de
  memória. A partícula só entra nos 20 sobrenomes que quase sempre a têm.
- A semente reproduz o nome, como no `generate`. Mudar as listas, a tabela de
  partículas ou o algoritmo de sorteio é mudança incompatível
  (`VERSIONAMENTO.md`).

## Consequências

- O `pybrdocs` passa a ter um módulo que não é documento. Para nomes, o limite
  fica claro: só **geração de dados fictícios**; validar nomes, separar nome e
  sobrenome ou dizer o sexo de um nome continuam fora do escopo.
- O pacote cresce cerca de 8 KB.
- Licença: o IBGE não declara licença nos dados do "Nomes no Brasil" e não
  conseguimos ler os termos de uso do site. Embutimos só 600 nomes comuns,
  sem as frequências; listas de nomes são fatos, e a fonte é citada. Se o IBGE
  publicar termos que proíbam esse uso, as listas precisam ser trocadas.
- Os nomes de um novo censo só entram numa versão major (ou numa minor
  enquanto a versão for `0.x`), com entrada **QUEBRA:** no CHANGELOG.
