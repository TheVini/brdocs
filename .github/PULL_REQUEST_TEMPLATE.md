## O que muda

<!-- Descreva a mudança e o motivo. Se fecha uma issue: "Fecha #123". -->

## Checklist

- [ ] Testes cobrindo casos válidos e inválidos (`pytest` passa, cobertura mantida).
- [ ] Docstring no estilo Google com exemplo rodável (`doctest`) em toda função pública nova.
- [ ] Comentário citando a fonte oficial de qualquer regra nova.
- [ ] Complexidade (Big O) de tempo e espaço documentada na docstring (`Note:`) de toda função nova ou alterada.
- [ ] `ruff check .`, `ruff format --check .`, `mypy` e `pyright` sem erros.
- [ ] Se mudou a lógica de um documento: `mutmut run` sem sobreviventes novos.
- [ ] Se mudou a API pública: `tests/test_api.py`, `tests/typing/` e ADR, se for o caso.
- [ ] `README.md` e `CHANGELOG.md` (seção "Não lançado") atualizados, se mudou algo para quem usa.
- [ ] Nada público foi removido, renomeado ou mudou de padrão sem `@deprecated` / `@renamed_parameter` (ver `VERSIONAMENTO.md`).
- [ ] Nenhum dado pessoal real (CPF, CNPJ, nome) em código, testes ou descrição.
- [ ] Sem novas dependências de tempo de execução.
- [ ] Entradas novas passam pela checagem de `_utils` (tamanho e caracteres).
