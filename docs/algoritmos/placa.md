# Placa de veículo

A placa tem **7 caracteres** e existe em dois padrões, que convivem nas ruas.
As regras estão na [Resolução Contran nº 969/2022](https://www.gov.br/transportes/pt-br/assuntos/transito/conteudo-contran/resolucoes/resolucao9692022.pdf/@@display-file/file)
e nos [seus anexos](https://www.gov.br/transportes/pt-br/assuntos/transito/conteudo-contran/resolucoes/resolucao9692022anexos.pdf/@@display-file/file).

| Padrão | Sequência | Exemplo | Fonte |
|---|---|---|---|
| Antigo (placa cinza) | 3 letras e 4 números | `ABC-1234` | Art. 2º, § 3º: "padrão AAA-1111" |
| Mercosul | letra, letra, letra, número, letra, número, número (`LLLNLNN`) | `ABC1C34` | Anexo I, item 1.2 |

A placa **não tem dígito verificador**. Por isso a biblioteca só confere o
formato: não diz se a placa existe nem a que veículo pertence, o que exigiria
consultar o Senatran ou um Detran (fora do escopo, veja os não-objetivos em
[Arquitetura](../arquitetura.md)).

```python
from pybrdocs import placa

placa.is_valid("ABC-1234")  # True, antiga
placa.is_valid("ABC1C34")  # True, Mercosul
placa.format("abc1234")  # 'ABC-1234'
placa.format("abc1c34")  # 'ABC1C34': a Mercosul não tem hífen
```

## Converter a placa antiga para a Mercosul

Quando a placa antiga é trocada pela Mercosul, o **5º caractere** (o
antepenúltimo) passa de número para letra, pela tabela do Anexo II:

| Número | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|---|
| Letra | A | B | C | D | E | F | G | H | I | J |

O exemplo da própria resolução: `ABC1234` vira **`ABC1C34`** (o 2 vira C).

```python
placa.to_mercosul("ABC-1234")  # 'ABC1C34'
placa.to_old("ABC1C34")  # 'ABC1234'
```

O Anexo II diz que a faixa de A a J nessa posição serve só para a conversão,
para que os dois modelos convivam e o veículo possa ser achado pelos dois.
Por isso a volta para o padrão antigo só existe quando o 5º caractere está
entre A e J; com outra letra, `to_old` lança `InvalidFormat`.

!!! note "Placas Mercosul com A a J no 5º caractere"
    `is_valid` aceita qualquer letra no 5º caractere, inclusive de A a J:
    essas são exatamente as placas convertidas, que circulam normalmente.

## O que a biblioteca não confere

- Letras reservadas a cada estado na placa antiga, placas especiais
  (diplomáticas, de coleção) e cores: nada disso muda os 7 caracteres.
- Placas Mercosul de outros países (como `AB 123 CD`, da Argentina): o
  módulo cobre só o padrão brasileiro.
