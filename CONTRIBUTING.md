# Como contribuir

Obrigado pelo interesse! Contribuições de todos os níveis são bem-vindas,
inclusive melhorias na documentação. Ao participar, você concorda com o
[Código de Conduta](https://github.com/TheVini/pybrdocs/blob/main/CODE_OF_CONDUCT.md).

Antes de uma mudança grande, leia [`docs/arquitetura.md`](https://github.com/TheVini/pybrdocs/blob/main/docs/arquitetura.md)
(objetivos e **não-objetivos**), a [política de versionamento](https://github.com/TheVini/pybrdocs/blob/main/VERSIONAMENTO.md) e
as [decisões registradas](https://github.com/TheVini/pybrdocs/tree/main/docs/adr). Na dúvida, abra uma issue primeiro.

## Preparar o ambiente

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate   |   Linux/macOS: source .venv/bin/activate
pip install -e ".[dev]"
pre-commit install     # roda ruff e mypy antes de cada commit
```

## Antes de abrir o pull request

```bash
pytest                 # testes, doctests e examples/, com cobertura
ruff check .           # lint
ruff format .          # formatação
mypy && pyright        # tipos (modo strict), inclusive tests/typing/
```

Se mexeu na documentação, gere o site e confira no navegador
(<http://localhost:8000>):

```bash
pip install -e ".[docs]"   # Python 3.11+
zensical serve
```

Se mexeu na lógica de um documento, rode também os testes de mutação, que
mostram se os testes pegam erros de verdade:

```bash
pip install -e ".[mutation]"
mutmut run && mutmut results
```

Benchmarks (opcional): `pip install -e ".[bench]"` e `pytest benchmarks --no-cov`.

## Regras do projeto

1. **Zero dependências em tempo de execução.** Ferramentas só no extra `[dev]`.
2. **API pequena e igual para todo documento:** um módulo em `src/pybrdocs/` com
   `is_valid`, `format` e, se fizer sentido, `generate`.
   - `is_valid` retorna `bool` e **nunca** lança exceção.
   - `format` lança `ValueError` com mensagem útil (sem repetir o valor
     recebido, por causa da LGPD).
   - Aceite entradas com ou sem pontuação e com espaços.
3. **Docstring no estilo Google** em toda função pública, com um exemplo que
   rode no `doctest`.
4. **Comentários explicam o porquê** e citam a **fonte oficial** da regra
   (Receita Federal, Correios, etc.). Se não achou fonte oficial, diga isso
   no comentário.
5. **Testes** para casos válidos e inválidos. A cobertura mínima é 95%.
   Regra oficial nova ganha um vetor em `tests/test_official_vectors.py`.
   Documento novo entra em `tests/test_api.py` (veja "Como adicionar um
   documento" em `docs/arquitetura.md`).
6. **Nunca use dados reais.** Gere números com `cpf.generate()` e
   `cnpj.generate()`.
7. **Nunca quebre o código de quem já usa a biblioteca.** Siga o
   [`VERSIONAMENTO.md`](https://github.com/TheVini/pybrdocs/blob/main/VERSIONAMENTO.md): parâmetros novos são opcionais e só
   por nome; renomear ou remover passa antes por `DeprecationWarning`
   (`@deprecated` e `@renamed_parameter` em `pybrdocs._deprecation`).
8. Registre a mudança em `CHANGELOG.md`, na seção "Não lançado", na
   categoria certa. Mudança incompatível começa com **QUEBRA:** e diz como
   migrar.
9. Decisão de arquitetura nova? Escreva um ADR em `docs/adr/`.

## Conferir as tabelas de DDI e DDD

As tabelas de `ddi` e `ddd` não se atualizam sozinhas (o pacote não usa rede).
Um workflow mensal (`conferir-dados.yml`, ADR 0031) roda
`python tools/conferir_dados.py`, que compara os **códigos** com o
`libphonenumber` e abre uma issue se houver diferença. Você também pode rodar
o script à mão. Ele é uma fonte **secundária**; a conferência oficial é manual:

1. **DDI:** abra a lista da UIT (Anexo ao Boletim Operacional,
   <https://www.itu.int/pub/T-SP-E.164D>) e compare os códigos de país com
   `ddi.is_valid`. Última conferência: edição de 15/12/2016.
2. **DDD:** abra o painel da Anatel
   (<https://informacoes.anatel.gov.br/paineis/areas-tarifarias/codigos-nacionais>)
   e compare os códigos e as UFs com `ddd.ufs`. Última conferência: Resolução
   749/2022. O script não compara UFs.
3. Se mudou algo, corrija a tabela, o docstring do módulo (fonte e data da
   conferência) e o CHANGELOG ("Corrigido" ou "Adicionado"), com teste.

## Boas primeiras contribuições

Melhorias na documentação e documentos novos que
caibam no escopo (ver `docs/arquitetura.md`). Procure as issues marcadas com `good first issue`.
