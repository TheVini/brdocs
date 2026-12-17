# Nomes fictícios

`pybrdocs.nome` gera nomes, sobrenomes e nomes completos para dados de teste.
Nome **não é documento**: não tem dígito verificador nem formato oficial, então
o módulo só gera e não valida (ver o [ADR 0018](../adr/0018-nomes-ficticios.md)).

```python
import random

from pybrdocs import nome

nome.first_name()  # ex.: 'Leandro'
nome.first_name(sex="F")  # ex.: 'Eliane'
nome.last_name()  # ex.: 'dos Santos'
nome.full_name()  # ex.: 'Érica da Trindade Diniz'
nome.full_name(first_names=2, surnames=4, sex="M")
# ex.: 'Pedro Henrique Lima Alves Cardoso da Costa'

# Com semente, o nome é sempre o mesmo: bom para testes.
nome.full_name(rng=random.Random(2026))  # 'Érica da Trindade Diniz'
```

## De onde vêm os nomes

Do **Censo Demográfico 2022** do IBGE, no levantamento
"[Nomes no Brasil](https://censo2022.ibge.gov.br/nomes/)" (divulgado em
4/11/2025). Usamos o ranking nacional da API pública do IBGE, consultado em
16/12/2026:

- nomes femininos: `https://servicodados.ibge.gov.br/api/v3/nomes/2022/localidade/0/ranking/nome?sexo=F`
- nomes masculinos: o mesmo, com `sexo=M`
- sobrenomes: `https://servicodados.ibge.gov.br/api/v3/nomes/2022/localidade/0/ranking/sobrenome`

O pacote guarda só os **200 primeiros nomes femininos, os 200 masculinos e
200 sobrenomes**, sem as frequências. O menos comum de cada lista é usado por
mais de 60 mil pessoas, então nenhum nome identifica alguém (LGPD).

Como o IBGE conta (segundo a
[nota técnica](https://censo2022.ibge.gov.br/nomes/nota_tecnica/notatecnica.pdf)):

- só o primeiro nome entra no ranking de nomes;
- todo o resto do nome conta como sobrenome, sem considerar a ordem;
- as partículas (da, das, de, do, dos...) ficam de fora;
- acentos e cedilha são ignorados ("joao" e "joão" são o mesmo nome).

## O que é decisão do `pybrdocs`

!!! warning "Escrito de memória, sem fonte oficial"
    - **Acentos.** O IBGE devolve os nomes sem acento. Pusemos a grafia mais
      comum (João, Antônio, Conceição, Araújo) de memória.
    - **Partículas.** "dos Santos", "da Silva", "das Graças": a tabela com os
      20 sobrenomes que quase sempre levam partícula também é de memória. Os
      outros sobrenomes vêm sem partícula. Use `particles=False` para não ter
      nenhuma.

- **Filtros dos sobrenomes.** Como o IBGE conta como sobrenome tudo o que vem
  depois do primeiro nome, o ranking traz "Maria", "José" e "Júnior". Tiramos
  os que também estão entre os 210 primeiros nomes de cada sexo, os sufixos
  Júnior, Filho, Neto e Sobrinho, cinco grafias que parecem erro de digitação
  (Perreira, Texeira, Fereira, Viera, Santoa) e "Santo" (pedaço de "do
  Espírito Santo"). Algumas perdas são reais: Rosa, Paula e Vicente também são
  sobrenomes.
- **Sorteio uniforme.** Cada nome tem a mesma chance: Maria sai 1 vez em 200,
  e não 1 em cada 17 mulheres, como no censo. Para dados de teste, variedade
  vale mais que realismo.
- **Sem repetição.** Um nome completo não repete nome nem sobrenome (nada de
  "Silva Silva"), por isso o máximo é 200 nomes e 200 sobrenomes.
- **Nome composto.** Com `first_names=2` ou mais, todos os nomes são do mesmo
  sexo.

## Licença dos dados

O IBGE não declara licença para os dados do "Nomes no Brasil", e não
conseguimos confirmar os termos de uso do site. Guardamos só nomes comuns,
sem frequências, citando a fonte. Se o IBGE publicar termos que proíbam esse
uso, as listas serão trocadas.

## Complexidade

`first_name` e `last_name` são O(1). `full_name` é O(k), com k = nomes +
sobrenomes; como k <= 400 e as listas têm tamanho fixo, o custo é limitado.
