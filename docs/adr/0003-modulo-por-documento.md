# 0003. Um módulo por documento, com contrato via Protocol

- **Status:** Aceito
- **Data:** 2026-12-15

## Contexto

Documentos não têm estado: validar um CPF é uma função de uma string. Uma
hierarquia de classes (`class CPF(Document)`) traria instâncias, herança e
mais API para manter, sem benefício para o usuário.

## Decisão

Cada documento é um módulo (`cpf`, `cnpj`, `cep`) com funções puras. O
contrato comum é descrito por `pybrdocs.types.Document` e
`GeneratableDocument` (`typing.Protocol`), que mypy e pyright aceitam para
módulos. `tests/test_api.py` confere o contrato em tempo de execução.

## Consequências

Uso simples (`cpf.is_valid(x)`) e código genérico tipado
(`def f(doc: Document)`). Algum código parecido se repete entre módulos; isso
é aceito enquanto for mais claro que uma abstração.
