# 0021. Importação preguiçosa dos módulos no `__init__`

- **Status:** Aceito
- **Data:** 2026-12-17

## Contexto

O `__init__.py` importava os 21 módulos. Com a chegada dos dados de
referência (ADR 0017, 0018 e 0020), o `import pybrdocs` ficou mais pesado: entre
os commits `7aea2b4` e `c2bda1c` o import quente foi de 25,5 para 33,0 ms
(+30%), a memória alocada no import de 946 para 1.461 KiB e o wheel de 58,0
para 91,1 KiB (`medicao-peso/`, mediana de 15 execuções). Quem só valida um
CPF pagava pelas listas de nomes, de DDI, de feriados e de inscrição estadual.
O princípio 6 de `docs/arquitetura.md` deixa o desempenho para quando um
benchmark mostra problema real; a medição mostrou, e cada módulo novo piora.

Quase todo o resto do tempo de import vem da biblioteca padrão (`re`, `enum`,
`typing`), que um módulo de documento continua precisando. A importação
preguiçosa não elimina isso.

## Decisão

- O `__init__.py` deixa de importar os submódulos. Um `__getattr__` de módulo
  (PEP 562) importa cada um na primeira vez que `pybrdocs.<nome>` é usado, e
  `__dir__` continua listando todos.
- `from pybrdocs import cpf`, `import pybrdocs.cpf`, `pybrdocs.cpf` e
  `from pybrdocs import *` funcionam como antes. Os imports sob `TYPE_CHECKING`
  mantêm tipos e autocompletar no mypy, no pyright e nos editores.
- `__all__` não muda. Nenhuma função pública muda de nome, parâmetro ou
  retorno, então não é mudança de API pelo `VERSIONAMENTO.md`.
- Sem dependências e sem estado novo: o dicionário `sys.modules` já faz o
  papel de cache.

## Consequências

- Medido neste PR (Python 3.13, processo inteiro, mediana de 15, container na
  nuvem): `python -c pass` 12,1 ms; `import pybrdocs` de 30,0 para 15,9 ms;
  `from pybrdocs import cpf` 22,2 ms (o `re` e o `typing` continuam).
- `import pybrdocs` sozinho fica bem mais leve; cada módulo é pago só por quem o
  usa. Módulos de dados futuros (municípios, por exemplo) não precisam de
  decisão nova sobre peso no import.
- Quem dependia do efeito colateral de `import pybrdocs` ter carregado todos os
  módulos (por exemplo, olhar `sys.modules`) vê outro estado. Isso não é
  garantia pública.
- Um erro de importação de um módulo aparece no primeiro acesso, e não no
  `import pybrdocs`. Os testes importam todos os módulos para pegar isso.
