# 0017. Dados de referência brasileiros, embutidos e sem rede

- **Status:** Aceito
- **Data:** 2026-12-16

## Contexto

O objetivo do `pybrdocs` (ver `docs/arquitetura.md`) é validar, formatar e gerar
**documentos**. Em 2026-12-16 o Vinicius pediu tabelas que não são documentos,
mas que quem valida documentos usa junto: as UFs (sigla, nome, código do IBGE,
região e UFs vizinhas), DDD e DDI de telefone, feriados federais e estaduais,
nomes dos meses e nomes brasileiros para dados de teste. A inscrição estadual
(ADR 0014) e o título de eleitor já dependem de UFs, e outras threads iam
repetir a mesma lista. Nenhum dos não-objetivos proíbe tabelas, desde que não
consultem serviços externos. O Vinicius aprovou a ampliação de escopo com um
ADR único para todos esses dados.

Ficaram **fora**: municípios e vizinhança entre municípios (decidir depois),
ruas e cruzamentos (milhões de registros que mudam todo mês, só cabem numa
base externa) e consulta de CEP (exige rede; é não-objetivo).

## Decisão

- O `pybrdocs` passa a ter **dados de referência**: tabelas pequenas e estáveis,
  embutidas no código como constantes Python (tuplas e dicionários), sem
  arquivo de dados, sem I/O e sem rede. Zero dependências continua valendo
  (ADR 0002).
- Cada tabela fica num módulo próprio (`uf`, e depois os de DDD/DDI, feriados,
  meses e nomes), com funções puras de busca. Esses módulos **não cumprem** o
  protocolo `Document` e ficam fora de `DOCUMENTS` em `tests/test_api.py`.
- Busca que não acha nada lança `ValueError` (`TypeError` para tipo errado);
  `is_valid`, quando existir, segue o ADR 0004 e nunca lança. Mensagens não
  repetem o valor recebido (ADR 0006), e entradas acima de 64 caracteres são
  recusadas antes de qualquer varredura (ADR 0008).
- Um registro com vários campos é um `typing.NamedTuple` (imutável, tipado e
  desempacotável), não uma classe com comportamento.
- Cada tabela cita a fonte oficial e a data da conferência no docstring do
  módulo e no site. A **única** lista de UFs é a de `pybrdocs.uf`; os outros
  módulos importam dela em vez de repetir siglas.
- Os dados mudam quando a fonte oficial muda. Corrigir um dado errado é
  **Corrigido** no CHANGELOG (versão patch); um item novo é minor; remover ou
  renomear segue o `VERSIONAMENTO.md` (precisa de aviso antes).

## Consequências

- Quem precisa de UFs, DDDs ou feriados não instala outro pacote, e os módulos
  do `pybrdocs` passam a compartilhar a mesma tabela de UFs.
- O pacote cresce um pouco a cada tabela; tabelas grandes (municípios) pedem
  um ADR próprio que avalie o tamanho do wheel.
- Os dados envelhecem: cada tabela precisa ser reconferida contra a fonte em
  toda manutenção, e o teste deve travar invariantes (por exemplo, vizinhança
  simétrica) para pegar erros de digitação.
