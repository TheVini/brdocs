# Política de versionamento e compatibilidade

**A promessa (a partir da versão 1.0.0):** se o seu código funciona com uma
versão `X.Y` do `pybrdocs`, ele continua funcionando, sem mudanças, com qualquer
versão `X.*` mais nova. Nada some ou muda de comportamento sem antes avisar,
em tempo de execução, por pelo menos duas versões minor e seis meses. Na fase
`0.x` atual, as regras são um pouco mais curtas (seção 1).

Este documento diz o que está coberto por essa promessa, como as funções
evoluem e o que fazer para atualizar com segurança.

## 1. Números de versão

O `pybrdocs` segue o [Versionamento Semântico 2.0](https://semver.org/lang/pt-BR/):
`MAJOR.MINOR.PATCH`.

| Parte | Quando sobe | Seu código pode quebrar? |
|---|---|---|
| **PATCH** (`1.2.3` → `1.2.4`) | Correção de bug, documentação, desempenho. | Não. |
| **MINOR** (`1.2.3` → `1.3.0`) | Função, parâmetro opcional ou documento novo; descontinuação (com aviso). | Não. Pode aparecer um `DeprecationWarning`. |
| **MAJOR** (`1.2.3` → `2.0.0`) | Remoção do que já estava descontinuado, ou mudança de comportamento documentado. | Sim, e o CHANGELOG diz como migrar. |

### Fase `0.x` (atual)

Enquanto a versão for `0.x`, a API ainda está se estabilizando. Nessa fase:

- uma versão **minor** (`0.2` → `0.3`) pode quebrar compatibilidade, mas só
  depois de pelo menos **uma** versão minor com `DeprecationWarning`;
- a exceção são correções de **segurança**, que podem mudar comportamento
  imediatamente, sempre marcadas com **QUEBRA:** no CHANGELOG;
- **recomendação:** fixe a minor: `pybrdocs>=0.3,<0.4`.

A versão `1.0.0` sai quando a API de CPF, CNPJ e CEP passar por duas minors
seguidas sem nenhuma mudança incompatível. A partir dela vale a promessa do
topo deste documento.

## 2. O que é API pública (coberto pela promessa)

- Os nomes no `__all__` de `pybrdocs`, de cada módulo de documento (`pybrdocs.cpf`,
  `pybrdocs.cnpj`, `pybrdocs.cep`, `pybrdocs.pis`, `pybrdocs.placa`,
  `pybrdocs.renavam`, `pybrdocs.cnh`, `pybrdocs.cns`, `pybrdocs.titulo_eleitor`,
  `pybrdocs.certidao`, `pybrdocs.boleto`, `pybrdocs.pix_aleatoria`,
  `pybrdocs.inscricao_estadual`), dos módulos `pybrdocs.nome`, `pybrdocs.uf` e `pybrdocs.feriados` (nomes
  fictícios e dados de referência), de `pybrdocs.exceptions`
  e `pybrdocs.types`. O teste `tests/test_api.py` trava essa lista.
- A linha de comando `pybrdocs` (comandos, opções, apelidos em inglês, `--lang`, `PYBRDOCS_LANG` e códigos de saída; ADR 0025 e 0026). O texto do motivo de invalidez na saída não é API.
- Os nomes, a ordem e os valores padrão dos parâmetros dessas funções.
- Os tipos de retorno e as exceções documentadas (`ValueError`, `TypeError`).
- O comportamento documentado nas docstrings:
  - `is_valid` nunca lança exceção;
  - quais entradas são aceitas como válidas;
  - o formato de saída de `format`;
  - o número gerado por `generate(rng=random.Random(semente))`, e o nome
    gerado pelas funções de `pybrdocs.nome` com semente, porque testes de quem
    usa a biblioteca podem depender deles.

Exceção, nos feriados (`pybrdocs.feriados`): a lista de um ano segue a lei. Se
uma lei criar, mudar ou extinguir um feriado (nacional ou estadual), a versão seguinte muda a
resposta para os anos afetados como versão **minor**, com entrada em
"Alterado" no CHANGELOG citando a lei. É o dado que muda, não a API
([ADR 0020](https://github.com/TheVini/pybrdocs/blob/main/docs/adr/0020-feriados-por-regra.md)).

### O que **não** é API pública (pode mudar a qualquer momento)

- Tudo que começa com `_`: módulos (`_utils`, `_deprecation`), funções
  (`cpf._check_digit`) e constantes (`cnpj._FIRST_WEIGHTS`).
- O texto exato das mensagens de erro. Use o tipo da exceção, não a
  mensagem, para tomar decisões no seu código.
- O texto e a categoria de avisos que não sejam `DeprecationWarning`.
- Desempenho (mas regressões grandes são tratadas como bug).

## 3. Como os métodos evoluem sem quebrar código existente

Regras para quem mantém a biblioteca. Cada uma tem um exemplo.

### 3.1 Parâmetro novo: sempre opcional e só por nome

```python
# Antes
def format(value: str) -> str: ...


# Depois (minor): o padrão reproduz o comportamento antigo
def format(value: str, *, strict: bool = False) -> str: ...
```

Parâmetros novos vêm depois de `*` (só por nome), para que a ordem dos
parâmetros posicionais nunca mude.

### 3.2 Nunca mudar o padrão de um parâmetro, o tipo de retorno ou a exceção

Mudar `masked=False` para `masked=True`, ou fazer `is_valid` retornar outra
coisa além de `bool`, quebra código silenciosamente. Se for mesmo necessário:
crie uma função ou parâmetro novo, descontinue o antigo e remova-o só na
próxima major.

### 3.3 Renomear uma função: alias com aviso

```python
from ._deprecation import deprecated


def mask(value: str) -> str:  # nome novo
    ...


@deprecated(since="1.3.0", removed_in="2.0.0", alternative="cpf.mask")
def format(value: str) -> str:  # nome antigo continua funcionando
    return mask(value)
```

### 3.4 Renomear um parâmetro: aceitar os dois nomes por um tempo

```python
from ._deprecation import renamed_parameter


@renamed_parameter("masked", "with_mask", since="1.3.0", removed_in="2.0.0")
def generate(with_mask: bool = False, rng: random.Random | None = None) -> str: ...


generate(masked=True)  # funciona e emite DeprecationWarning
```

### 3.5 Mudar um comportamento: opção nova primeiro, troca do padrão depois

1. **Minor:** adicione a opção nova, com o padrão antigo. Quando o código do
   usuário depender do comportamento que vai mudar, emita
   `DeprecationWarning` explicando como optar pelo novo.
2. **Major:** troque o padrão. O CHANGELOG diz **QUEBRA:** e como manter o
   comportamento antigo, se ainda for possível.

### 3.6 Remover

Só numa versão **major**, e só o que já estava descontinuado há pelo menos
**duas versões minor e seis meses** (na fase `0.x`: uma minor). A versão de
remoção é a que foi anunciada em `removed_in`, nunca antes.

## 4. Como você fica sabendo de uma descontinuação

- Um `DeprecationWarning` em tempo de execução, apontando para a linha do
  **seu** código que precisa mudar, dizendo desde quando, até quando e o que
  usar no lugar.
- A seção **Descontinuado** do [CHANGELOG](https://github.com/TheVini/pybrdocs/blob/main/CHANGELOG.md).
- A docstring da função, com a mesma informação.

O Python esconde `DeprecationWarning` fora do `__main__`. Para vê-los:

```bash
python -W default::DeprecationWarning seu_script.py
```

No pytest eles já aparecem no resumo. Para que quebrem o seu CI (recomendado),
no `pyproject.toml` do seu projeto:

```toml
[tool.pytest.ini_options]
filterwarnings = ["error::DeprecationWarning:pybrdocs.*"]
```

## 5. Versões de Python

- Suportamos todas as versões do Python que ainda recebem correções de
  segurança ([calendário oficial](https://devguide.python.org/versions/)),
  e a mínima declarada em `requires-python`.
- Deixar de suportar uma versão do Python acontece só numa **minor**, depois
  que ela chega ao fim da vida, e é anunciado no CHANGELOG uma versão antes.
  Como o `requires-python` é atualizado junto, o `pip` de quem usa a versão
  antiga continua instalando a última versão compatível: nada quebra.

## 6. Correções para versões antigas

Quando sair uma nova **major**, a última minor da major anterior continua
recebendo correções de **segurança** por seis meses.

## 7. Como atualizar com segurança (para quem usa)

1. Fixe o intervalo compatível: `pybrdocs>=1.2,<2` (ou `>=0.3,<0.4` na fase `0.x`).
2. Leia as seções **Alterado**, **Descontinuado** e **Removido** do CHANGELOG.
3. Rode seus testes com avisos visíveis (seção 4) e resolva os
   `DeprecationWarning` antes da próxima major.

## 8. Checklist de lançamento (para quem mantém)

1. Mova as entradas de **[Não lançado]** para uma nova seção
   `## [X.Y.Z] - AAAA-MM-DD` no `CHANGELOG.md`.
2. Escolha o número com a tabela da seção 1. Na dúvida entre minor e major,
   é major.
3. Atualize `__version__` em `src/pybrdocs/__init__.py`.
4. Rode `pytest`: `tests/test_changelog.py` confere se a versão do pacote
   tem uma seção no CHANGELOG.
5. Procure `removed_in="X.Y.Z"` no código: tudo marcado para remoção nesta
   versão sai agora (e só agora).
6. Crie a tag `vX.Y.Z` e publique.
