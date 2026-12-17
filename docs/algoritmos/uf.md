# UFs e vizinhos

O módulo `pybrdocs.uf` não valida um documento: é a tabela de referência das 26
UFs e do Distrito Federal (ADR 0017), embutida no pacote, sem acesso à rede.

```python
from pybrdocs import uf

uf.get("sp")  # UF(abbreviation='SP', name='São Paulo', ibge_code=35, region='Sudeste')
uf.get("Sao Paulo").name  # 'São Paulo' (busca sem acento e sem diferenciar maiúsculas)
uf.get(53).abbreviation  # 'DF' (código do IBGE, int ou str)
uf.neighbors("DF")  # ('GO', 'MG')
uf.is_valid("rj")  # True (só a sigla)
uf.ABBREVIATIONS  # ('AC', 'AL', 'AM', ..., 'TO')
```

`get` e `neighbors` lançam `ValueError` quando nenhuma UF corresponde, e
`TypeError` para algo que não seja `str` nem `int`. `is_valid` nunca lança.

## Fontes

| Dado | Fonte oficial | Conferido em |
|---|---|---|
| Sigla, nome, código e região | [API de localidades do IBGE](https://servicodados.ibge.gov.br/api/v1/localidades/estados) | 2026-12-16 |
| Vizinhos | [Malha territorial do IBGE, API de malhas v3](https://servicodados.ibge.gov.br/api/v3/malhas/paises/BR?intrarregiao=UF&formato=application/json&qualidade=maxima) | 2026-12-16 |

## Como os vizinhos foram calculados

A malha do IBGE vem em TopoJSON: cada trecho de divisa (arco) é guardado uma
vez e referenciado pelos polígonos das duas UFs que ele separa. Duas UFs são
vizinhas quando compartilham pelo menos um arco, ou seja, um trecho de divisa
terrestre (tocar num único ponto não conta). A tabela resultante foi copiada
para o código e um teste confere que ela é simétrica (se A é vizinha de B, B é
vizinha de A).

Alguns casos que costumam gerar dúvida:

- **DF:** faz divisa só com Goiás e Minas Gerais.
- **AP, RS e RN** têm poucos vizinhos: AP só com o PA; RS só com SC; RN com CE
  e PB.
- **AC, AM, RR e RO** fazem divisa entre si e com outros países, mas só as
  divisas com outras UFs entram.
- **BA** é a UF com mais vizinhos (8).
- Nenhuma UF é só ilha: todas têm pelo menos um vizinho.
- Áreas em litígio (por exemplo, entre PI e CE) não mudam quem é vizinho de
  quem; o `pybrdocs` usa a divisa da malha oficial vigente.

!!! note "Municípios e ruas"
    Municípios e vizinhança entre municípios ficam para uma decisão futura.
    Ruas e cruzamentos estão fora do escopo: são milhões de registros que
    mudam o tempo todo e só cabem numa base externa (ver o ADR 0017).
