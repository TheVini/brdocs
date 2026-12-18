# CLAUDE.md

Instruções para o Claude Code (e outras IAs) neste repositório. Para pessoas,
o guia é o `CONTRIBUTING.md`; para quem usa a biblioteca, o `README.md`.

## Projeto

`pybrdocs`: biblioteca Python que valida, formata e gera documentos brasileiros
(CPF, CNPJ numérico e alfanumérico, CEP, PIS/NIT, placa de veículo, RENAVAM, CNH, CNS, título de eleitor, certidão, boleto (cobrança e arrecadação), chave Pix aleatória, inscrição estadual e telefone), confere o Pix copia e cola (`pybrdocs.pix_copia_e_cola`, que não é documento; ADR 0037), e gera nomes
fictícios para testes (`pybrdocs.nome`, que não é documento; ADR 0018), além de feriados nacionais e estaduais calculados por regra (`pybrdocs.feriados`, ADR 0020) e dias úteis (`pybrdocs.dias_uteis`, ADR 0023 e 0027). Layout `src/`, build com hatchling,
versão em `src/pybrdocs/__init__.py`.

Antes de qualquer mudança grande, leia:

- `docs/arquitetura.md`: objetivo, princípios em ordem de prioridade,
  **não-objetivos**, estrutura e estratégia de testes.
- `VERSIONAMENTO.md`: o que é público, SemVer e como descontinuar.
- `docs/adr/`: as decisões e o porquê de cada uma. Não contrarie um ADR
  aceito sem propor um novo ADR que o substitua.
- `README_DETAILED.md` (local, fora do git), se existir: histórico e itens
  a verificar.

## Intenção (o que guiar quando as regras não cobrirem o caso)

1. Correção antes de conveniência: regra sem fonte oficial é sinalizada.
2. Previsibilidade: funções puras, sem estado, sem I/O, sem rede.
3. API pequena: na dúvida, não adicione. Remover custa uma versão major.
4. Zero dependências em tempo de execução.
5. Privacidade (LGPD) por padrão.
6. Simplicidade: o código deve ser legível para quem está aprendendo.
   Não introduza classes, camadas ou padrões de projeto sem um problema
   concreto que os justifique.

## Regras de trabalho (obrigatórias)

1. **Questione antes de mudar.** Antes de qualquer alteração, confira se o
   pedido contradiz os não-objetivos ou princípios de `docs/arquitetura.md`,
   o `VERSIONAMENTO.md` ou uma ADR aceita em `docs/adr/`. Se contradisser,
   **não faça**: explique o conflito (qual regra, por que, e as alternativas
   que respeitam a regra) e espere confirmação explícita. Se a pessoa
   confirmar, registre a decisão num ADR novo antes de mudar o código.
   Exemplos: consultar uma API (não-objetivo), mudar o padrão de um
   parâmetro (quebra o `VERSIONAMENTO.md`), adicionar uma dependência
   (contraria o ADR 0002).
2. **Nunca faça commit, push, tag ou publicação no PyPI sem pedido
   explícito** para aquela ação. Editar arquivos não autoriza commitar; um
   commit autorizado não autoriza push.
3. **Branch e pull request.** Com o repositório criado, todo trabalho
   acontece numa branch própria (nunca direto na `main`) e é entregue por
   pull request, **uma mudança por PR**. Quem faz o merge é a pessoa.

## Comandos

```bash
pip install -e ".[dev]"
pytest              # testes + doctests + examples/, com cobertura (mín. 95%)
ruff check . && ruff format --check .
mypy && pyright     # strict, em src/ e tests/typing/
```

Rode todos antes de dar uma tarefa por concluída. Ao mudar a lógica de um
documento, rode também `pip install -e ".[mutation]" && mutmut run` e trate
todo sobrevivente que não esteja na lista de equivalentes em
`docs/arquitetura.md`.

## Regras de código

- Zero dependências em tempo de execução. Python 3.10+ (ADR 0009).
- Type hints em tudo; o pacote tem `py.typed` e passa no `mypy --strict`.
- API pequena e estável por documento: `is_valid`, `format`, `generate`.
  - `is_valid` retorna `bool` e nunca lança exceção (nem para não-`str`).
  - `format` lança `ValueError` com mensagem útil e `TypeError` para não-`str`.
    Mensagens de erro nunca repetem o valor recebido (LGPD).
  - Aceitar entradas com ou sem pontuação e espaços. Só dígitos e letras ASCII;
    qualquer outro caractere torna a entrada inválida (ver "Segurança").
- Funções puras e código legível; nada de "esperteza".
- **Complexidade (Big O), em todo código que você gerar ou alterar** (ADR
  0010): documente tempo e espaço no pior caso (e o esperado, se houver
  sorteio) numa seção `Note:` da docstring, dizendo o que é n e o que o
  limita (ex.: `MAX_INPUT_LENGTH`). Vale para funções públicas e internas;
  em exemplos, testes e scripts, comente quando houver laço sobre dados
  grandes. Ao mudar a lógica, reveja a análise existente. Evite complexidade
  quadrática ou pior sem justificativa e prefira o algoritmo mais simples.
  Piorar a ordem de complexidade, ou remover o limite de entrada (ADR 0008),
  pede um ADR novo (regra de trabalho 1).
- Nomes em inglês no código; docs, docstrings e comentários em português.
  Exceção (ADR 0040 e 0041): `README.en.md`, tradução do `README.md`, e a parte
  em inglês do `PYPI.md`; mudou um, atualize o outro no mesmo PR.
- Docstrings no estilo Google em toda função pública, com exemplo rodável
  por `doctest` (`pytest` já roda os doctests).
- Comentários explicam o porquê e citam a fonte oficial de cada regra. Se a
  regra foi escrita de memória, diga isso no comentário e no
  `README_DETAILED.md`.
- `pybrdocs.nome` não é documento: só gera, fica fora de `DOCUMENTS` e tem
  testes em `tests/test_nome.py`. Mudar `_name_data.py` muda os nomes gerados
  com semente (QUEBRA). Acentos e partículas foram escritos de memória.
- Todo documento segue o contrato `pybrdocs.types.Document` (e
  `GeneratableDocument` se gerar). Documento novo entra em `tests/test_api.py`.
- Inscrição estadual (ADR 0014 e 0015): UF nova entra em `_MASKS` e `_FILL`
  de `inscricao_estadual.py` (e em `_PREFIXES`, se o roteiro exigir prefixo),
  com o exemplo do roteiro do Sintegra em `tests/test_inscricao_estadual.py`,
  uma conferência em números gerados contra outra biblioteca (das conhecidas,
  só o `erpbrasil.base` valida IE) e as lacunas da fonte na docstring do
  módulo, em `docs/algoritmos/inscricao_estadual.md` e no CHANGELOG.
- Toda mudança vem com testes pytest para casos válidos e inválidos. Use
  `hypothesis` para propriedades (ex.: "todo número gerado é válido").
  Regra oficial nova ganha vetor em `tests/test_official_vectors.py` com o link.
- Mudou a API pública? Atualize `PUBLIC_API` em `tests/test_api.py`,
  `tests/typing/` e o CHANGELOG. Remoção só com `@deprecated` antes
  (`pybrdocs._deprecation`).
- Decisão nova de arquitetura, escopo ou testes: escreva um ADR em
  `docs/adr/` a partir de `0000-modelo.md`.
- Novo exemplo em `examples/` precisa rodar sem dependências extras, ou sair
  com código 0 e um aviso quando a dependência opcional faltar.
- Versionamento e compatibilidade: siga o `VERSIONAMENTO.md` à risca.
  Resumo das regras para mudar uma função pública:
  - Parâmetro novo: só depois de `*` (por nome) e com padrão que reproduz o
    comportamento antigo.
  - Nunca mude padrão de parâmetro, tipo de retorno ou exceção lançada.
  - Renomear função: mantenha a antiga com `@deprecated` (`pybrdocs._deprecation`).
  - Renomear parâmetro: `@renamed_parameter`.
  - Remover: só na versão `removed_in` anunciada, numa major.
  - Na dúvida entre minor e major, é major.

## Documentação a cada mudança

- `README.md`: o que muda para quem usa. Nunca instruções para IAs.
- Site (`docs/` + `mkdocs.yml`, ADR 0011): mudou o uso, atualize
  `docs/guia.md`; algoritmo novo ganha página em `docs/algoritmos/` e entra no
  `nav`; documento novo entra em `docs/referencia.md`; exemplo novo entra em
  `docs/exemplos.md` (o teste `tests/test_docs.py` cobra). Confira com
  `pip install -e ".[docs]" && zensical build --strict`. Nos arquivos da raiz
  incluídos no site (CHANGELOG, VERSIONAMENTO, CONTRIBUTING, SECURITY), links
  internos usam URL absoluta do GitHub.
- `CHANGELOG.md`: entrada na seção "Não lançado", só com o que afeta quem
  usa, nas seções Adicionado, Alterado, Descontinuado, Removido, Corrigido,
  Segurança (nessa ordem). Mudança incompatível começa com **QUEBRA:** e diz
  como migrar. `tests/test_changelog.py` confere o formato.
- `README_DETAILED.md` (fora do git): changelog interno, decisões,
  trade-offs, testes e itens a verificar.

## Segurança

- Toda função pública passa pela checagem de entrada de `_utils`
  (`is_well_formed` em `is_valid`, `check_input` em `format`): só caracteres de
  máscara e no máximo `MAX_INPUT_LENGTH`. Documento novo também (ADR 0008).
- Regex só com classes de caracteres simples (nada de grupos aninhados com
  `*` ou `+`, que causam ReDoS).
- Caso de entrada maliciosa novo vai para `tests/test_security.py`.
- Actions sempre fixadas por hash de commit, com o tag em comentário, e
  `persist-credentials: false`. Rode `zizmor --offline .github/` ao mexer nos
  workflows.
- Nunca use `eval`, `exec`, `pickle`, `subprocess` ou I/O no pacote.

## Dependências e vulnerabilidades

Ao gerar ou mudar código, e em toda manutenção, valide o que o projeto usa. O
pacote não tem dependências de execução, então o foco é o que roda no
desenvolvimento, no CI e na publicação: as ferramentas dos extras `dev`,
`bench` e `mutation` (e as dependências delas), o `hatchling`, as GitHub
Actions de `.github/workflows/` e as versões de Python do CI.

1. **Procure avisos recentes** de segurança e bugs graves nesses itens:
   `pip-audit --skip-editable` (rode também no menor Python suportado, porque
   a correção pode exigir um Python mais novo), alertas do Dependabot, a GitHub
   Advisory Database, changelogs e notícias de pacotes ou actions
   comprometidos em outros projetos.
2. **Avalie o impacto neste projeto:** a versão afetada é a que usamos? O
   caminho vulnerável é usado aqui? Entra no pacote publicado ou só no
   desenvolvimento e no CI? Diga o que concluiu, com a fonte, e o que não
   conseguiu verificar.
3. **Se afetar negativamente, corrija:** numa branch, com pull request (regra
   de trabalho 3), atualizando a versão, trocando o hash da action ou
   removendo o uso. Rode os comandos da seção "Comandos" e, se afetar quem usa
   a biblioteca, registre no CHANGELOG em "Segurança". Esta regra autoriza o
   commit e o push da correção nessa branch; merge, tag e publicação no PyPI
   continuam só com pedido explícito. Se a correção contrariar um ADR ou o
   `VERSIONAMENTO.md` (por exemplo, adicionar dependência de execução ou
   subir o Python mínimo), pare e consulte a pessoa (regra de trabalho 1).
4. **Se não afetar,** registre a conclusão no `README_DETAILED.md`.
5. **Incidente grave** (pacote ou action comprometido que o projeto usa, ou
   segredo exposto): avise a pessoa na hora, sem esperar a próxima manutenção.

## Publicação no PyPI

Só com pedido explícito (regra de trabalho 2). Ao preparar ou fazer uma
publicação, siga os
[Termos de Serviço](https://policies.python.org/pypi.org/Terms-of-Service/) e a
Política de Uso Aceitável do PyPI:

- Publique só conteúdo próprio ou com licença compatível com a MIT, e cite a
  origem de qualquer trecho de terceiros.
- Nada de dados pessoais reais, tokens ou segredos no código, nos testes, nos
  exemplos nem no pacote (ver "Cuidados").
- Use Trusted Publishing, sem token salvo, e nunca compartilhe tokens de API.
- A conta no PyPI é de uma pessoa e é só dela: não crie contas nem automações
  em nome do autor, e não faça requisições abusivas à API.
- Não escolha nome parecido com o de outro projeto do PyPI.
- O pacote só valida números e não faz criptografia; se isso mudar, reveja as
  regras de exportação dos Termos.
- Confira o que vai no pacote com `python -m build` e `twine check --strict
  dist/*` antes de publicar.

## Cuidados

- LGPD: nunca registrar, imprimir nem enviar dados pessoais reais. Nos
  testes e exemplos, use números gerados pela biblioteca com semente fixa.
  Exceção: `12.ABC.345/01DE-35`, exemplo oficial da Receita.
- Conferir regras em fontes oficiais (Receita Federal, Serpro, Correios) e
  sinalizar o que foi escrito de memória.
