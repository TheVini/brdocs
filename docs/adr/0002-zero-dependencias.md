# 0002. Zero dependências em tempo de execução

- **Status:** Aceito
- **Data:** 2026-12-15

## Contexto

Validação de documentos é usada em todo tipo de projeto, inclusive em
ambientes restritos (Lambdas, containers mínimos, sistemas legados). Cada
dependência traz risco de conflito de versão e de cadeia de suprimentos.

## Decisão

O pacote não declara nenhuma dependência em `[project.dependencies]`.
Ferramentas ficam nos extras `dev`, `bench` e `mutation`. O teste
`test_no_runtime_dependencies` garante isso.

## Consequências

Às vezes reimplementamos algo que uma biblioteca faria. Integrações (Pydantic,
pandas, Django) ficam em `examples/`, não no pacote.
