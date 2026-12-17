# Inscrição estadual

Cada UF tem a sua regra de tamanho, máscara e dígito verificador (DV) da
inscrição estadual (IE), então **a UF é obrigatória** e só vale por nome:

```python
from pybrdocs import inscricao_estadual as ie

ie.is_valid("110.042.490.114", uf="SP")  # True
ie.format("062307904 0081", uf="MG")  # '062.307.904/0081'
len(ie.SUPPORTED_UFS)  # 27: todas as UFs e o DF
```

Uma UF fora de `SUPPORTED_UFS` lança `ValueError`, inclusive em `is_valid`:
devolver `False` recusaria em silêncio inscrições válidas de outras UFs. Só o
`value` nunca faz `is_valid` lançar. O módulo não segue o contrato dos outros
documentos (o [ADR 0014](../adr/0014-inscricao-estadual-por-uf.md) explica por
quê), e o [ADR 0015](../adr/0015-inscricao-estadual-em-lotes.md) explica
as UFs com mais de um tamanho (BA, PE, RN, RO e TO) ou com prefixo
obrigatório (AC, AL, AP, GO, MA, MS, PA, RN e RR). Só
inscrições numéricas: a de produtor rural de SP (começa com `P`) não
é suportada.

As regras vêm dos "roteiros de crítica" das secretarias de fazenda, publicados
no Sintegra (`sintegra.gov.br/Cad_Estados/cad_UF.html`, troque `UF` pela
sigla; conferidos em 2026-12-16). Para o PR, também a
[página da Fazenda do Paraná](https://www.fazenda.pr.gov.br/Pagina/calculo-digito-verificador),
e para GO, o
[roteiro da Secretaria da Economia](https://goias.gov.br/economia/roteiro-de-critica-da-inscricao-estadual-de-goias/).

!!! warning "Lacunas nas fontes"
    - **RJ:** a página do Sintegra só traz a regra do resto. Os pesos
      `2 7 6 5 4 3 2` vêm de um site independente (Buscador NCM) que diz citar o
      roteiro, e a máscara também.
    - **MG:** o roteiro não diz o que fazer quando a soma do 1º DV já é múltipla
      de 10. Aqui o DV é 0.
    - **SP:** o roteiro tem um erro de digitação no exemplo do 2º DV (escreve
      118, mas a soma é 125); vale o cálculo, que bate com o número do exemplo.
    - **BA:** o roteiro só diz o que fazer com resto 0 (e 1, no módulo 11) no 2º
      DV; aqui o 1º DV segue a mesma regra. Não há exemplo de módulo 11 com 9
      dígitos.
    - **GO:** o Sintegra aceita os prefixos 10, 11 e 20 a 29 e dá DV 0 para
      resto 1; o roteiro da secretaria aceita 10, 11 e 15, dá DV 1 para resto 1
      entre 10103105 e 10119997 e aceita DV 0 ou 1 em 11094402. Aqui valem os
      dois juntos (ADR 0015).
    - **PE:** no formato antigo (CACEPE), o texto não diz o que fazer quando
      11 − resto passa de 9; aqui se subtrai 10, como no programa de exemplo da
      mesma página.
    - **AM:** o roteiro não traz exemplo, e a página tem o título "Estado do
      Acre" com o cabeçalho do Amazonas. Diz "soma menor que 11: DV = 11 −
      soma", o que dá o mesmo que a regra comum, salvo a base toda zero (DV 11,
      que não é dígito; aqui 0).
    - **MA:** a página também tem o título "Estado do Acre". O exemplo não tem
      pontuação, então `format` devolve os 9 dígitos juntos.
    - **MT:** o roteiro usa 10 dígitos e o DV, com zeros à esquerda
      (`0013000001-9`). Aqui só valem os 11 dígitos: complete com zeros antes
      uma inscrição antiga mais curta.
    - **DF:** a página do Sintegra só tem imagens que não consegui ler. Os pesos,
      a regra e a máscara vêm do Buscador NCM, que diz citar o roteiro (como no
      RJ). Nenhum prefixo é conferido.
    - **MS:** o roteiro não traz exemplo nem máscara; a máscara `00.000.000-0` é
      a de outras bibliotecas.
    - **PB:** a página traz o mesmo exemplo do CE (`06000001-5`).
    - **RN:** aceita 9 ou 10 dígitos; `generate` gera com 10, o formato que o
      roteiro chama de ampliado.
    - **TO:** o Sintegra só traz o formato antigo (11 dígitos, válido até 2003).
      O atual (9 dígitos, desde junho de 2002) vem da
      [página da Sefaz-TO](http://www2.sefaz.to.gov.br/Servicos/Sintegra/calinse.htm).
      Os dois são aceitos; `generate` gera o atual.
    - **RR:** a página não diz com todas as letras que o prefixo 24 é
      obrigatório, mas todos os exemplos começam com ele.
    - **AP:** a página não diz que parcela usar abaixo de 03000001; aqui vale a
      da primeira faixa.

## SP (12 dígitos, `000.000.000.000`)

O 9º e o 12º dígitos são DVs. O DV é o **algarismo mais à direita** do resto
da divisão por 11 (resto 10 vira 0).

- 1º DV: os 8 primeiros dígitos pelos pesos `1 3 4 5 6 7 8 10`.
- 2º DV: os 11 primeiros dígitos pelos pesos `3 2 10 9 8 7 6 5 4 3 2`.

Exemplo `110.042.490.114`: soma 164, 164 % 11 = 10, DV 0; soma 125,
125 % 11 = 4, DV 4.

## MG (13 dígitos, `000.000.000/0000`)

Município (3 dígitos), número (6), ordem (2) e 2 DVs.

- 1º DV: ponha um `0` depois do município (`062 0 307904 00`), multiplique os 12
  dígitos por 1 e 2 alternados, **some os algarismos** de cada produto e
  subtraia da dezena exata acima. Exemplo: soma 32, 40 − 32 = **8**.
- 2º DV: os 12 dígitos (sem o `0` inserido, com o 1º DV), da direita para a
  esquerda, pelos pesos 2, 3, ..., 11 (e de novo 2, 3). Exemplo: soma 219,
  resto 10, 11 − 10 = **1**. Resto 0 ou 1 dá DV 0.

Resultado: `062.307.904/0081`.

## RJ (8 dígitos, `00.000.00-0`)

Os 7 primeiros dígitos pelos pesos `2 7 6 5 4 3 2`. Resto 0 ou 1 dá DV 0; senão,
11 − resto. Exemplo `99.999.99-3`: soma 261, resto 8, DV 3.

## PR (10 dígitos, `000.00000-00`)

- 1º DV: os 8 primeiros dígitos pelos pesos `3 2 7 6 5 4 3 2`.
- 2º DV: os 9 primeiros dígitos pelos pesos `4 3 2 7 6 5 4 3 2`.

Resto 0 ou 1 dá DV 0; senão, 11 − resto. Exemplo `123.45678-50`: soma 138,
resto 6, DV 5; soma 166, resto 1, DV 0.

## RS (10 dígitos, `000/0000000`)

Os 9 primeiros dígitos pelos pesos `2 9 8 7 6 5 4 3 2`. O DV é 11 − resto; se
der 10 ou 11, é 0. Exemplo `224/3658792`: soma 207, resto 9, DV 2.

## BA (8 ou 9 dígitos, `000000-00` ou `0000000-00`)

Os dois últimos dígitos são DVs, mas o **2º é calculado antes**, e o 1º usa o
2º. O módulo depende de um dígito: o 1º (com 8 dígitos) ou o 2º (com 9). Se for
0, 1, 2, 3, 4, 5 ou 8, módulo 10; se for 6, 7 ou 9, módulo 11. O DV é o módulo
menos o resto; resto 0 (e 1, no módulo 11) dá DV 0. `generate` gera com 9
dígitos.

- 2º DV: a base (6 ou 7 dígitos) pelos pesos decrescentes que terminam em 2
  (`7 6 5 4 3 2` ou `8 7 6 5 4 3 2`).
- 1º DV: a base mais o 2º DV, pesos começando um acima.

Exemplos: `123456-63` (módulo 10: somas 77 e 104, DVs 3 e 6), `612345-57`
(módulo 11: somas 92 e 127, DVs 7 e 5) e `1000003-06` (somas 14 e 30, DVs 6 e
0).

## SC, CE, ES, AM, PA, MA, MS, PB, PI, SE e TO (9 dígitos)

Os 8 primeiros dígitos pelos pesos `9 8 7 6 5 4 3 2`. Resto 0 ou 1 dá DV 0;
senão, 11 − resto. Essas UFs usam a mesma regra; mudam a máscara e o
prefixo:

| UF | Máscara | Prefixo exigido | Exemplo do roteiro |
|---|---|---|---|
| SC | `000.000.000` | nenhum | `251.040.852` (soma 119, resto 9, DV 2) |
| CE | `00000000-0` | nenhum | `06000001-5` (soma 50, resto 6, DV 5) |
| ES | `00000000-0` | nenhum | `99999999-0` (soma 396, resto 0, DV 0) |
| AM | `00.000.000-0` | nenhum | sem exemplo |
| PA | `00000000-0` | 15, 75, 76, 77, 78 ou 79 | `15999999-5` (soma 292, DV 5) e `75000002-3` (soma 107, DV 3) |
| MA | `000000000` | 12 | `120000385` (soma 50, resto 6, DV 5) |
| MS | `00.000.000-0` (sem fonte) | 28 ou 50 | sem exemplo |
| PB | `00000000-0` | nenhum | `06000001-5` (o mesmo do CE) |
| PI | `000000000` | nenhum | `012345679` (soma 112, resto 2, DV 9) |
| SE | `00000000-0` | nenhum | `27123456-3` (soma 151, resto 8, DV 3) |
| TO | `00 000000 0` | nenhum | `29 022783 6` (soma 170, resto 5, DV 6) |

No TO antigo (11 dígitos, `00 00 000000 0`), o 3º e o 4º dígitos são o tipo de
empresa (01, 02, 03 ou 99), ficam fora da conta e são conferidos. Exemplo
`29 01 022783 6`: os mesmos 8 dígitos do atual.

## AL e RN ("soma vezes 10")

A soma ponderada (pesos decrescentes até 2) é multiplicada por 10 e dividida
por 11; o resto é o DV, e resto 10 dá DV 0. Na prática dá o mesmo DV da regra
comum acima.

- **AL** (9 dígitos, sem pontuação): começa com 24, e o 3º dígito é o tipo de
  empresa: 0 (normal), 3 (produtor rural), 5 (substituta), 7 (microempresa
  ambulante) ou 8 (microempresa). Exemplo `240000048`: soma 58, 580 % 11 = 8.
- **RN** (9 ou 10 dígitos, `00.000.000-0` ou `00.0.000.000-0`): começa com 20.
  Exemplos `20.040.040-1` (soma 54, 540 % 11 = 1) e `20.0.040.040-0` (soma 56,
  560 % 11 = 10, DV 0).

## GO (9 dígitos, `00.000.000-0`)

A mesma conta de SC, com três diferenças:

- Os dois primeiros dígitos têm que ser 10, 11, 15 ou de 20 a 29.
- Resto 1 dá DV **1** se os 8 primeiros dígitos estiverem entre 10103105 e
  10119997 (os dois limites incluídos); fora dessa faixa, DV 0.
- A inscrição 11094402 vale com DV 0 ou 1.

Exemplo `10.987.654-7`: soma 202, resto 4, DV 7.

## PE (9 ou 14 dígitos, `0000000-00` ou `00.0.000.0000000-0`)

- **e-Fisco** (atual, 9 dígitos): 1º DV com os 7 primeiros dígitos pelos pesos
  `8 7 6 5 4 3 2`; 2º DV com os 8 primeiros pelos pesos `9 8 7 6 5 4 3 2`.
  Resto 0 ou 1 dá DV 0. Exemplo `0321418-40`: soma 73, DV 4; soma 100, resto
  1, DV 0.
- **CACEPE** (antigo, 14 dígitos): os 13 primeiros dígitos pelos pesos
  `5 4 3 2 1 9 8 7 6 5 4 3 2`; o DV é 11 − resto e, se passar de 9, menos 10
  (resto 0 dá DV 1 e resto 1 dá DV 0). Exemplo `18.1.001.0000004-9`: soma 57,
  resto 2, DV 9.

`generate` gera no formato e-Fisco.

## MT (11 dígitos, `0000000000-0`)

Os 10 primeiros dígitos pelos pesos `3 2 9 8 7 6 5 4 3 2`. Resto 0 ou 1 dá DV
0; senão, 11 − resto. Exemplo `0013000001-9`: soma 35, resto 2, DV 9.

## AC e DF (13 dígitos)

AC (`00.000.000/000-00`, começa com 01) e DF (`00.000000.000-00`, fonte:
Buscador NCM, porque o roteiro do Sintegra é só imagem) usam a mesma conta. 1º
DV: os 11 primeiros
dígitos pelos pesos `4 3 2 9 8 7 6 5 4 3 2`; 2º DV: os 12 primeiros pelos pesos
`5 4 3 2 9 8 7 6 5 4 3 2`. Resto 0 ou 1 dá DV 0. Exemplo `07.300001.001-09`:
soma 34, resto 1, DV 0; soma 46, resto 2, DV 9. Exemplo do AC
`01.004.823/001-12`: soma 120, resto 10, DV 1; soma 141, resto 9, DV 2.

## RO (14 dígitos, `0000000000000-0`, ou 9 no antigo, `000.00000-0`)

O DV é 11 − resto; se der 10 ou 11, subtrai-se 10.

- **Atual** (desde 01/08/2000): os 13 primeiros dígitos pelos pesos
  `6 5 4 3 2 9 8 7 6 5 4 3 2`.
- **Antigo:** só os 5 dígitos da empresa (sem os 3 do município) pelos pesos
  `6 5 4 3 2`.

Exemplo: `101.62521-3` e `0000000062521-3` (soma 74, resto 8, DV 3).

## AP (9 dígitos, `000000000`, começa com 03)

Os 8 primeiros dígitos pelos pesos `9 8 7 6 5 4 3 2`, mais uma parcela `p`
que depende da faixa; o DV é 11 − resto, e 10 dá 0 e 11 dá `d`:

| Faixa (8 primeiros dígitos) | p | d |
|---|---|---|
| até 03017000 | 5 | 0 |
| 03017001 a 03019022 | 9 | 1 |
| 03019023 em diante | 0 | 0 |

Exemplo `030123459`: 5 + 74 = 79, resto 2, DV 9.

## RR (9 dígitos, `00000000-0`, começa com 24)

Os 8 primeiros dígitos pelos pesos `1 2 3 4 5 6 7 8`, **módulo 9**: o DV é o
próprio resto (de 0 a 8). Exemplo `24006153-6`: soma 105, 105 % 9 = 6.

## Conferência com outra biblioteca

Nem o `validate-docbr`, nem o `brutils`, nem o `python-stdnum` validam
inscrição estadual. A comparação foi feita com o `erpbrasil.base` 2.5.1
(`erpbrasil.base.fiscal.ie`), em 50 mil números gerados pelo `pybrdocs` e 50 mil
sequências aleatórias por UF (só números gerados, nunca dados reais):

- **SP, MG, RJ, PR, RS, BA, SC, CE, PA, MA, AM, ES, MT, MS, DF, PB, RN, PI, SE,
  RO, AC, AP e RR:** nenhuma divergência
  em números com o tamanho certo. O `erpbrasil.base` completa com zeros à
  esquerda os números curtos (por exemplo, um MT de 9 dígitos); o `pybrdocs` os
  recusa.
- **AL:** o `erpbrasil.base` não confere o 3º dígito (tipo de empresa); o
  `pybrdocs` recusa os que o roteiro não lista (1, 2, 4, 6 e 9).
- **TO:** o `erpbrasil.base` só aceita o formato atual (9 dígitos); o
  `pybrdocs` aceita também o antigo (11 dígitos).
- **GO:** o `erpbrasil.base` só aceita os prefixos 10, 11 e 20; o `pybrdocs`
  aceita também 15 (roteiro da secretaria) e 21 a 29 (Sintegra).
- **PE, formato CACEPE:** quando o resto é 1 (11 − 1 = 10), o `erpbrasil.base`
  calcula DV 10 e recusa o número; o `pybrdocs` subtrai 10 e aceita DV 0, como o
  programa de exemplo do Sintegra.
