# Changelog

Todas as mudanças que afetam quem **usa** o `pybrdocs` ficam registradas aqui,
da mais recente para a mais antiga. Mudanças internas (CI, ferramentas,
refatorações sem efeito visível) não entram.

O formato segue o [Keep a Changelog 1.1.0](https://keepachangelog.com/pt-BR/1.1.0/)
e as versões seguem o [Versionamento Semântico](https://semver.org/lang/pt-BR/),
conforme a [política de versionamento](https://github.com/TheVini/pybrdocs/blob/main/VERSIONAMENTO.md).

Cada versão usa só estas seções, nesta ordem: **Adicionado**, **Alterado**,
**Descontinuado**, **Removido**, **Corrigido** e **Segurança**. Toda entrada
em **Alterado** ou **Removido** que possa quebrar código existente começa com
**QUEBRA:** e diz como migrar. O teste `tests/test_changelog.py` confere este
formato.

> As versões 0.1.0 e 0.2.0 nunca foram publicadas no PyPI; a primeira
> publicação é a 0.3.0.

## [Não lançado]

## [0.7.0] - 2026-12-18

### Adicionado

- Linha de comando: o documento `boleto_arrecadacao` (também `boleto-arrecadacao`)
  com `validar`, `formatar` e `interpretar` (apelido `parse`), para a linha
  digitável de 48 dígitos e o código de barras de 44 do boleto de arrecadação.
  `interpretar` escreve `segmento`, `identificador` e `valor` separados por
  tabulação, ou um objeto JSON por linha (`segment`, `value_id`, `amount`) com
  `--json`; não lê vencimento e `--referencia` não vale nele (ADR 0042). Não tem
  `gerar`.

### Alterado

- O site ganhou uma parte em inglês (seção English): início, guia de uso e um
  índice da API, que remete à referência em português (ADR 0043). O resto do site
  continua só em português.
- A página do PyPI (`PYPI.md`) ganhou uma versão em inglês na mesma página, depois
  do texto em português, que continua a referência (ADR 0041).

## [0.6.0] - 2026-12-18

### Adicionado

- Módulo `pybrdocs.boleto_arrecadacao` para o boleto de arrecadação (contas de
  consumo e tributos, que começam com 8): `is_valid` (nunca lança), `validate`
  (lança `InvalidFormat`, `InvalidLength` ou `InvalidChecksum`), `format` (a
  linha digitável de 48 dígitos em 4 blocos `00000000000-0`; o código de barras
  de 44 volta só com os dígitos) e `parse(valor)`, que devolve
  `ArrecadacaoInfo(segment, value_id, amount)`. Confere o produto 8, o
  identificador de valor (6 e 7 usam o módulo 10; 8 e 9, o módulo 11), o DV
  geral e o DV de cada bloco da linha. `amount` é `Decimal` em reais só quando o
  valor é efetivo (6 ou 8) e não é zero. Não lê o vencimento nem a empresa (estão
  no campo livre), não confere o segmento e não diz se o boleto existe ou foi
  pago. Regras do layout público da Febraban (versão 8); **aviso:** o único
  exemplo completo conferido é o de outra biblioteca, porque o layout não traz
  um. `pybrdocs.boleto` segue recusando o boleto de arrecadação, como antes
  (ADR 0039).
- Módulo `pybrdocs.pix_copia_e_cola` para o Pix copia e cola (BR Code, o texto
  do QR Code do Pix): `is_valid` (nunca lança), `validate` (lança
  `InvalidFormat`, `InvalidLength` ou `InvalidChecksum`, e devolve o código sem
  os espaços das pontas) e `MAX_PAYLOAD_LENGTH` (512). Confere os campos
  `IITT<valor>` (GUI `br.gov.bcb.pix`, chave ou URL, moeda `986`, país `BR`,
  nome, cidade, txid) e o CRC16 (CCITT-FALSE, 0x1021, início 0xFFFF), com os
  exemplos do Manual de Padrões para Iniciação do Pix (CRC `1D3D` e `64E4`)
  como vetores de teste. Não é documento: não tem `format` nem `generate` e é
  exceção ao limite de 64 caracteres, com limite próprio de 512 e só ASCII
  imprimível. **Aviso:** o limite de 512, os máximos de nome (25) e cidade (15)
  e o formato do valor foram escritos de memória (Manual do BR Code, da EMV,
  não lido). Não confirma se a chave ou a cobrança existe e não lê os campos.
  Nada que já existe muda (ADR 0037).
- `pybrdocs.boleto.parse(valor, *, reference)`: confere o boleto de cobrança (44
  ou 47 dígitos) como `validate` e devolve `BoletoInfo(bank, currency, amount,
  due_date)`: banco, moeda, valor (`Decimal`, ou `None` se o campo é zero) e
  vencimento (`date`, ou `None` se o fator é `0000`). O fator de vencimento
  conta dias desde 07/10/1997 e voltou a 1000 em 22/02/2025, então o mesmo
  fator é mais de uma data: `reference` (só por nome, obrigatório) escolhe o
  ciclo mais próximo, sem ler o relógio. **Aviso:** essa regra de escolha é do
  projeto, sem fonte oficial pública. Arrecadação (começa com 8) fica em
  `boleto_arrecadacao` e nada que já existe muda (ADR 0036).
- Linha de comando: `pybrdocs boleto interpretar [valores]` (apelido `parse`)
  lê banco, moeda, valor e vencimento de linhas digitáveis ou códigos de barras
  (`boleto.parse`), em colunas separadas por tabulação ou, com `--json`, um
  objeto JSON por linha (`bank`, `currency`, `amount` em texto, `due_date`).
  `--referencia AAAA-MM-DD` (`--reference`) escolhe o ciclo do fator de
  vencimento; **sem ela vale a data de hoje**. `pybrdocs pix_copia_e_cola
  validar` (apelido `validate`) confere o Pix copia e cola (formato e CRC16),
  com limite de 512 caracteres por código, e só aceita esse comando. Valor
  recusado sai com código 1 e uso incorreto com 2, sem repetir o valor. Nada que
  já existe muda (ADR 0038).
- Linha de comando: `pybrdocs mascara mascarar <valores>` (apelido `mask`) esconde
  parte de CPF e CNPJ, e `pybrdocs extrair achar [texto]` (apelido `find`) acha
  CPF, CNPJ e CEP num texto vindo dos argumentos, de `--arquivo` (`--file`) ou da
  entrada padrão (até 1.000.000 de caracteres). A saída de `achar` são colunas
  `tipo`, `valor`, `início` e `fim` separadas por tabulação, ou uma lista JSON
  com `--json`; `--mascara` mascara os CPF e CNPJ achados. `achar` sai com 1 se
  não achar nada e com 2 se o texto for longo demais ou o arquivo ilegível. Nada
  que já existe muda (ADR 0035).
- `pybrdocs.extrair.find`: acha CPF, CNPJ (numérico e alfanumérico) e CEP
  dentro de um texto livre, para limpeza de dados, e devolve `Match(kind, value,
  start, end)` em ordem de posição. Só devolve candidatos com os dígitos
  verificadores corretos (o CEP, só com hífen) e que não estejam colados em
  outros caracteres nem dentro de um número maior. Aceita textos de até
  `MAX_TEXT_LENGTH` (1.000.000) caracteres, exceção ao limite de 64 das funções
  dos documentos, que continua valendo; acima disso lança `InvalidLength`. Só
  acha, não altera o texto. Não é documento: fica fora do contrato `Document`
  (ADR 0034).
- `pybrdocs.mascara.mask`: esconde parte de um CPF ou CNPJ (numérico ou
  alfanumérico) para logs e relatórios. `mask("158.813.998-03")` devolve
  `'***.813.998-**'` e `mask("12.ABC.345/01DE-35")` devolve
  `'**.***.345/01DE-**'`. Não confere os dígitos verificadores e **não
  anonimiza**; o padrão de máscara não tem fonte oficial (ADR 0033). Não é
  documento: fica fora do contrato `Document`.

## [0.5.0] - 2026-12-17

### Adicionado

- `feriados`: `uf="GO"` (26 de julho e 28 de outubro, art. 269, II, da Lei
  20.756/2020, desde 2020) e `uf="SC"` (Data Magna: o 11 de agosto vai para o
  domingo seguinte, Lei 17.335/2017, desde 2018). **Avisos:** em Goiás o
  governador transfere os dois feriados por decreto todo ano (em 2026, o de
  julho foi para 20/7) e o módulo **não** modela isso; o texto da lei de SC não
  foi baixado, a regra vem do calendário anual do governo, que a cita (ADR
  0030). Vale também para `dias_uteis` e para a linha de comando (`--uf`). AL,
  AP, MT, PR, RR e TO seguem de fora, sem data estadual confirmada.
- `feriados`: `uf="PE"` (6 de março, Data Magna, art. 49 da Lei 16.241/2017,
  desde 2018). Vale também para `dias_uteis` e para a linha de comando
  (`--uf PE`). AL, AP, GO, MT, PR, RR, SC e TO seguem de fora, sem lei
  confirmada em fonte oficial; o motivo de cada um está em
  `docs/algoritmos/feriados.md`.
- `dias_uteis`: parâmetro `optional_days=False`, só por nome, em
  `is_business_day`, `next_business_day`, `add_business_days` e
  `count_business_days`. Com `True`, a segunda e a terça de Carnaval e o Corpus
  Christi (pontos facultativos, calculados pela Páscoa) deixam de ser dias
  úteis; a Quarta-feira de Cinzas continua útil. O padrão não muda o
  resultado de antes, e `feriados` segue só com feriados (ADR 0027).
- Linha de comando: `pybrdocs <documento> <comando> [valores]` e `python -m pybrdocs`,
  com `validar`, `formatar` e `gerar`, leitura da entrada padrão e códigos de
  saída 0 (certo), 1 (algum inválido) e 2 (uso incorreto). Sem dependências
  novas; a saída nunca repete o valor recebido (ADR 0025).
- Linha de comando bilíngue: `--lang pt|en` (ou a variável `PYBRDOCS_LANG`) troca a
  ajuda e as mensagens para inglês. O padrão continua português e não depende do
  idioma do sistema, então a saída atual (`válido`, `inválido: ...`) não muda.
  Também valem os comandos `validate`, `format` e `generate` e as opções
  `--quiet`, `--mask`, `--seed`, `--count` e `--alphanumeric`. Em inglês, o
  motivo da invalidez mostra só a categoria (`wrong length`, `wrong check
  digit`, `invalid format`). Códigos de saída iguais nos dois idiomas (ADR 0026).

- Linha de comando: documento `inscricao_estadual` (também `inscricao-estadual`) com
  `validar`, `formatar` e `gerar`, e a opção `--uf` (apelido `--state`),
  obrigatória nele, em maiúsculas ou minúsculas. UF ausente ou fora das 27
  suportadas dá erro de uso (saída 2), sem repetir o que foi digitado; a ajuda
  avisa que algumas UFs têm lacunas na fonte oficial. Nada muda para os outros
  documentos (ADR 0028).

- Linha de comando: grupo `dias_uteis` com `verificar` (`check`), `proximo`
  (`next`), `somar --dias N` (`add --days N`, de -10000 a 10000) e `contar`
  (`count`), com datas `AAAA-MM-DD`, `--uf` opcional (as UFs com feriados
  estaduais) e `--facultativos` (`--optional-days`), que liga `optional_days`.
  `verificar` sai com 1 se alguma data não for dia útil; data inválida ou fora
  de 2003 a 9999 sai com 2, sem repetir o valor. Nada muda para os outros
  documentos (ADR 0029).

## [0.4.0] - 2026-12-17

### Alterado

- **QUEBRA:** o import passa de `brdocs` para `pybrdocs`, o mesmo nome do
  pacote no PyPI (ADR 0024). Não há alias nem aviso: troque `from brdocs
  import cpf` por `from pybrdocs import cpf` (e `import brdocs` por `import
  pybrdocs`) em todo o seu código.
- **QUEBRA:** `cnpj.format` com letras nos 2 últimos caracteres (os dígitos
  verificadores) agora lança `InvalidFormat` (`ValueError`), como anunciado
  na 0.3.0. Antes só emitia `DeprecationWarning`. Valide com `cnpj.is_valid`
  antes de formatar.
- A página do PyPI ganha uma descrição própria (`PYPI.md`, em vez do README
  do repositório) e um resumo mais completo, com links absolutos. Só
  metadados: o código não muda. Aparece no PyPI a partir da próxima
  versão publicada.

## [0.3.0] - 2026-12-17

### Adicionado

- `feriados`: `uf="RJ"` (20 de novembro, Lei 4.007/2002; 23 de abril, Lei
  5.198/2008, desde 2008; e a terça-feira de Carnaval, Lei 5.243/2008, desde
  2009). Os números das leis vêm de notícias do STF; os textos não foram
  conferidos. PR, RR, SC, TO, AL, AP, GO, MT e PE ainda não entram. Vale
  também para `dias_uteis`.
- `feriados`: `uf="AC"` (20/1, 23/1, 8/3, 15/6, 5/9 e 17/11, nas datas fixas
  das leis; o adiamento da Lei 2.126/2009 **não** é modelado), `uf="RN"` (3 de
  outubro, desde 2007) e `uf="RO"` (4 de janeiro). Os textos das leis não
  foram conferidos: os feriados vêm dos decretos anuais de cada estado. PR, RJ,
  RR, SC, TO, AL, AP, GO, MT e PE ainda não entram. Vale também para
  `dias_uteis`.
- `feriados`: `uf="DF"` (30 de novembro, Dia do Evangélico, Lei distrital
  963/1995) e `uf="MS"` (11 de outubro, Criação do Estado). Os textos das leis
  não foram conferidos: a do DF só por nota do TJDFT, e a do MS só pelo
  decreto anual, sem achar a lei. Acre, Amapá e Mato Grosso ainda não entram.
  Vale também para `dias_uteis`.
- `feriados`: `uf="MA"` (28 de julho, Lei 2.457/1964), `uf="PI"` (19 de
  outubro, Lei 176/1937) e `uf="SE"` (8 de julho, Constituição de Sergipe,
  art. 269), com as antecipações de 2020 (MA, PI, SE) e de 2021 (MA). Os
  textos originais das leis do MA e do PI não foram baixados (só citados por
  atos oficiais) e a antecipação do PI em 2020 vem de notícia. Pernambuco
  ainda não entra. Vale também para `dias_uteis`.
- `feriados`: `uf="AM"` (5 de setembro, Lei 25/1977, e 20 de novembro, Lei
  84/2010, desde 2010), `uf="CE"` (25 de março, Emenda Constitucional 73/2011,
  desde 2012) e `uf="ES"` (Nossa Senhora da Penha, a segunda-feira 8 dias
  depois da Páscoa, Lei 11.010/2019, desde 2020). No ES o texto da lei foi
  conferido só por notícias; as demais, nos textos oficiais. Goiás e Alagoas
  ainda não entram. Vale também para `dias_uteis`.
- Módulo `pybrdocs.dias_uteis`: `is_business_day`, `next_business_day`,
  `add_business_days` (anda de -10.000 a 10.000 dias úteis) e
  `count_business_days` (de `start` incluído a `end` excluído), com `uf=` só
  por nome para somar os feriados estaduais (as UFs de
  `feriados.SUPPORTED_UFS`). Dia útil é de segunda a sexta fora dos feriados
  de `pybrdocs.feriados`; Carnaval e Corpus Christi não entram (ADR 0023).
  Anos de 2003 a 9999.
- Módulo `pybrdocs.telefone`: `is_valid`, `validate`, `format`, `to_e164` e
  `generate` para telefone brasileiro (celular de 9 dígitos começando em 9 e
  fixo de 8 começando de 2 a 6, com DDD de `pybrdocs.ddd`; `+55` opcional).
  Aceita `(`, `)` e `+` na entrada, só neste módulo (ADR 0022). Não cobre
  outros países, `0800`, `4004` nem códigos curtos. As regras de numeração
  foram conferidas com a Resolução 749/2022 da Anatel (arts. 11 e 12); o
  celular aceita só o 9, embora a norma também reserve 7 e 8.
- `feriados`: `uf="PA"` (15 de agosto, Lei estadual 37/1947) e `uf="PB"`
  (5 de agosto, Lei estadual 10.601/2015, desde 2016).
- Módulo `pybrdocs.ddi`: `countries("55")` diz a que países e territórios
  pertence um código de país (tupla, porque o `+1`, o `+7` e outros são
  compartilhados), e `is_valid` e `validate` conferem se é um dos 206 códigos
  de país. Códigos de serviços globais (800, 870, 881...) são recusados. Os
  nomes em português vêm do Unicode CLDR, e a relação de códigos do
  `libphonenumber`; os códigos foram conferidos com a lista da UIT de
  dezembro de 2016 (mudanças posteriores não foram conferidas).
- Módulo `pybrdocs.ddd`: `ufs("61")` diz em que UFs um DDD é usado (tupla,
  porque o 61 cobre o DF e o entorno goiano), e `is_valid` e `validate`
  conferem se o código está entre os 67 do plano da Anatel. Não lista os
  municípios. A tabela foi escrita de memória e conferida, município por
  município, com o Plano Geral de Códigos Nacionais da Resolução Anatel
  749/2022 (veja "Corrigido"); mudanças posteriores a 2022 não foram
  conferidas.
- Módulo `pybrdocs.meses`, primeiro dado de referência (não é documento):
  `name` traduz o nome do mês entre português e inglês, `abbreviation` dá a
  abreviação de três letras (`jan`, `Sep`) ou a da ABNT NBR 6023 com
  `abnt=True` (`jan.`, `maio`, `Sept.`), `number` dá o número de 1 a 12 e
  `is_valid` diz se o valor é um mês. Todas aceitam número, nome ou
  abreviação, em português ou inglês, sem diferenciar maiúsculas e com ou sem
  acento. Mês não reconhecido lança `InvalidFormat` (um `ValueError`).

- Módulo `pybrdocs.feriados` com os feriados nacionais de qualquer ano de 2003
  a 9999, calculados por regra (sem tabela): `holidays(ano)` devolve a lista
  de `Holiday(date, name)` em ordem, `is_holiday(dia)` diz se o dia é
  feriado e `easter(ano)` dá o domingo de Páscoa. Fontes: Lei 662/1949
  (redação da Lei 10.607/2002), Lei 6.802/1980, Lei 9.093/1995 (Sexta-feira
  da Paixão) e Lei 14.759/2023 (20 de novembro, desde 2024); nomes da
  Portaria MGI 11.460/2025. Anos futuros assumem a lei de hoje: se ela mudar,
  uma versão minor muda a resposta. Pontos facultativos (Carnaval, Corpus
  Christi) e feriados municipais não entram; anos fora do intervalo lançam
  `ValueError`.
- `feriados.holidays(ano, *, uf=None)` e `feriados.is_holiday(dia, *, uf=None)`:
  com `uf`, somam os feriados estaduais, por ora de BA (2 de julho), MG (21 de
  abril), RS (20 de setembro) e SP (9 de julho), com as antecipações de 2020
  na BA e em SP. `feriados.SUPPORTED_UFS` lista as UFs; outra UF lança
  `ValueError`. Sem `uf`, nada muda.
- Site de documentação em <https://thevini.github.io/pybrdocs/>, com guia de
  uso, exemplos, o passo a passo de cada algoritmo e a referência da API.
- `cnpj.is_valid(valor, *, alphanumeric=True)`: com `alphanumeric=False`,
  recusa CNPJs com letras. Serve para sistemas que ainda guardam o CNPJ como
  número durante a migração para o formato alfanumérico. O padrão aceita os
  dois formatos, como antes.
- `cpf.validate`, `cnpj.validate` e `cep.validate`: devolvem o número sem
  máscara ou lançam `InvalidLength`, `InvalidFormat` ou `InvalidChecksum`
  (novo módulo `pybrdocs.exceptions`, todas subclasses de `ValueError`), para
  mostrar o motivo da invalidez. As mensagens nunca repetem o valor recebido.
- Seção do guia sobre documentos que perderam o zero à esquerda (planilhas e
  pandas leem a coluna como número): como evitar e como recuperar com `zfill`.
- Módulo `pybrdocs.pis` para PIS, PASEP, NIS e NIT (o mesmo número de 11
  dígitos): `is_valid`, `validate`, `format` (`000.00000.00-0`) e `generate`. A regra do
  dígito verificador não tem fonte oficial encontrada: foi conferida contra o
  `validate-docbr` e o `brutils`. Números com todos os dígitos iguais são
  recusados.
- Módulo `pybrdocs.placa` para placas de veículo, no padrão antigo (`ABC-1234`)
  e no Mercosul (`ABC1D23`), conforme a Resolução Contran 969/2022:
  `is_valid`, `validate`, `format` (hífen só na antiga) e
  `generate(mercosul=True)`. `to_mercosul` e `to_old` convertem entre os
  padrões pela tabela oficial (o 5º caractere: 0 vira A, ..., 9 vira J). Só
  confere o formato: a placa não tem dígito verificador.
- Módulo `pybrdocs.renavam` para o código RENAVAM de 11 dígitos: `is_valid`,
  `validate`, `format` (os 11 dígitos juntos, porque não há máscara oficial) e
  `generate`. Regra da Portaria Denatran 27/2013 (módulo 11, peso 9); o
  tratamento dos restos 0 e 1 não está na portaria e foi conferido contra o
  `validate-docbr` e o `brutils`. Códigos antigos, de 9 dígitos, precisam dos
  zeros à esquerda (`zfill(11)`). `00000000000` é recusado.
- Módulo `pybrdocs.cnh` para o número de registro da CNH (11 dígitos):
  `is_valid`, `validate`, `format` (os 11 dígitos juntos, porque não há
  máscara oficial) e `generate`. A Resolução Contran 886/2021 define o
  tamanho e o módulo 11, mas não os pesos; o cálculo segue o `validate-docbr`,
  inclusive o "desconto" do 2º dígito verificador, que não tem fonte oficial.
  Números com todos os dígitos iguais são recusados.
- Módulo `pybrdocs.cns` para o Cartão Nacional de Saúde (15 dígitos):
  `is_valid`, `validate`, `format` (`000 0000 0000 0000`) e `generate`.
  Aceita o CNS definitivo (começa com 1 ou 2, baseado no PIS) e o provisório
  (7, 8 ou 9). O cálculo vem do documento da ANS "Algoritmos Aplicativo de
  carga SIB-XML"; a regra do primeiro dígito e a máscara não têm fonte oficial
  e seguem o `validate-docbr`.
- Módulo `pybrdocs.titulo_eleitor` para o número de inscrição do título de
  eleitor (12 dígitos): `is_valid`, `validate`, `format` (`0000 0000 0000`) e
  `generate`. A Resolução TSE 23.659/2021 define as partes (8 sequenciais, 2 da
  UF, de 01 a 28, e 2 dígitos verificadores pelo módulo 11), mas não os pesos.
  O cálculo segue o `brutils`, inclusive a exceção de SP e MG (resto 0 vira
  DV 1), que não tem fonte oficial e que o `validate-docbr` não aplica.
- Módulo `pybrdocs.certidao` para a matrícula de 32 dígitos das certidões do
  Registro Civil (nascimento, casamento, óbito e as demais): `is_valid`,
  `validate`, `format` (`000000.00.00.0000.0.00000.000.0000000-00`) e
  `generate`. A estrutura é a do Provimento CNJ 149/2023, Art. 473 (o código
  do serviço deve ser 55 e o tipo do livro, de 1 a 7). O cálculo dos dígitos
  verificadores não tem fonte oficial: segue o `validate-docbr` e não foi
  conferido com uma segunda biblioteca nem com uma certidão real.
- Módulo `pybrdocs.boleto` para o boleto de cobrança: `is_valid`, `validate` e
  `format` para a linha digitável (47 dígitos, com máscara) e o código de
  barras (44 dígitos). Só confere tamanho e dígitos verificadores (módulo 10
  nos três primeiros campos e módulo 11 no dígito geral), não o valor, o
  vencimento nem se o boleto existe. A Febraban só publica o padrão para
  associados: as regras vêm da especificação de cobrança da Caixa, que diz
  segui-lo. Não tem `generate`, e os boletos de arrecadação (que começam com 8)
  não são suportados.
- Módulo `pybrdocs.pix_aleatoria` para a chave Pix aleatória (UUID do DICT):
  `is_valid`, `validate`, `format` (`8-4-4-4-12`, minúsculas) e `generate`
  (UUID versão 4). Segue o formato do Manual Operacional do DICT do Banco
  Central; aceita qualquer versão de UUID e qualquer caixa, porque o manual não
  exige versão nem caixa. Só confere o formato, não se a chave existe. As
  outras chaves Pix (CPF, CNPJ, telefone e e-mail) não entram: CPF e CNPJ já
  têm módulo, e telefone e e-mail não têm regra única.
- Módulo `pybrdocs.inscricao_estadual` para a inscrição estadual de **SP, MG,
  RJ, PR e RS** (as outras UFs entram aos poucos): `is_valid`, `validate`,
  `format` e `generate`, todas com a UF obrigatória e só por nome
  (`is_valid(valor, uf="SP")`), e `SUPPORTED_UFS`. Uma UF sem regra lança
  `ValueError`, inclusive em `is_valid`. Regras dos roteiros do Sintegra; no
  RJ os pesos vêm de um site independente (a página oficial só traz a regra do
  resto), e em MG o roteiro não diz o que fazer quando a soma do 1º dígito é
  múltipla de 10 (aqui, dígito 0). Só inscrições numéricas: a de produtor
  rural de SP não é suportada. Este é o único documento que não cumpre o
  protocolo `Document` (ver o ADR 0014).
- Inscrição estadual de **BA, SC, GO, PE e CE** em `pybrdocs.inscricao_estadual`.
  A BA aceita 8 ou 9 dígitos, e PE aceita o e-Fisco (9 dígitos) e o formato
  antigo CACEPE (14); `generate` gera no formato atual (9 dígitos nas duas). Em
  GO, `is_valid` também confere o prefixo, e `validate` lança `InvalidFormat`
  quando ele não é aceito. Lacunas das fontes: na BA o roteiro só diz o que
  fazer com resto 0 (ou 1) no 2º dígito (aqui o 1º segue a mesma regra); em GO
  o Sintegra e o roteiro da secretaria divergem nos prefixos e na exceção do
  resto 1, e aqui valem os dois juntos (ADR 0015); no CACEPE de PE, a regra de
  subtrair 10 quando o dígito passa de 9 vem do programa de exemplo do Sintegra.
- Inscrição estadual de **PA, MA, AM, ES e MT** em `pybrdocs.inscricao_estadual`.
  PA e MA também conferem o prefixo (PA: 15 ou 75 a 79; MA: 12). O MT exige os
  11 dígitos (complete com zeros à esquerda as inscrições antigas mais curtas),
  e o `format` do MA devolve os dígitos sem pontuação, como no exemplo do
  roteiro. Lacunas das fontes: o roteiro do AM não traz exemplo.
- Inscrição estadual de **MS, DF, PB, RN, AL e PI** em
  `pybrdocs.inscricao_estadual`. O RN aceita 9 ou 10 dígitos (`generate` gera
  com 10). MS (28 ou 50), RN (20) e AL (24 e o tipo de empresa no 3º dígito: 0,
  3, 5, 7 ou 8) conferem o prefixo. AL e PI formatam sem pontuação, como nos
  exemplos dos roteiros. Lacunas das fontes: o roteiro do DF no Sintegra é só
  imagem, então os pesos e a máscara vêm de um site independente (Buscador
  NCM), como no RJ; o do MS não traz exemplo nem máscara.
- Inscrição estadual de **SE, RO, TO, AC, AP e RR** em
  `pybrdocs.inscricao_estadual`, que passa a cobrir as 27 UFs. RO aceita o
  formato atual (14 dígitos) e o antigo (9); TO, o atual (9) e o antigo (11,
  com o tipo de empresa conferido); `generate` gera o atual. AC (01), AP (03) e
  RR (24) conferem o prefixo. Lacunas das fontes: o formato atual do TO vem da
  página da Sefaz-TO (o Sintegra só traz o antigo), e o roteiro de RR não diz
  com todas as letras que o prefixo 24 é obrigatório.
- Módulo `pybrdocs.nome` para nomes fictícios em dados de teste:
  `first_name(sex=None)`, `last_name(particles=True)` e
  `full_name(first_names=1, surnames=2, sex=None, particles=True)`, todos só
  por nome e com `rng` para resultados reproduzíveis. Escolha de 1 a 200 nomes
  e de 1 a 200 sobrenomes, sem repetição. Sorteio uniforme entre os 200 nomes
  femininos, os 200 masculinos e 200 sobrenomes mais frequentes do Censo
  Demográfico 2022 do IBGE ("Nomes no Brasil"). Os acentos e as partículas
  ("dos Santos") foram postos de memória, porque o IBGE os ignora. Nome não é
  documento: o módulo não valida nem formata (ver o ADR 0018).

- Módulo `pybrdocs.uf`, o primeiro dado de referência (não é um documento):
  as 27 UFs com sigla, nome, código do IBGE e região (`uf.get`, que aceita
  sigla, nome com ou sem acento ou código), as UFs que fazem divisa com cada
  uma (`uf.neighbors`), `uf.is_valid` para siglas e a tupla
  `uf.ABBREVIATIONS`. Dados do IBGE (API de localidades e malha territorial),
  embutidos e sem rede.

### Alterado

- O nome de instalação no PyPI é `pybrdocs` (`pip install pybrdocs`), porque o
  PyPI recusou `pybrdocs` por ser parecido com o projeto `br-docs`. O `import`
  continua `pybrdocs`. O repositório e o site também passaram a se chamar
  `pybrdocs`. Como nenhuma versão foi publicada antes, ninguém precisa
  migrar.
- `import pybrdocs` não carrega mais todos os módulos: cada um é importado no
  primeiro uso (`pybrdocs.cpf`, `from pybrdocs import cpf`), o que poupa tempo e
  memória de quem usa poucos documentos. O uso não muda (ADR 0021).
- `format` (e a checagem de entrada) agora lança `InvalidLength` ou
  `InvalidFormat`, subclasses de `ValueError`. Quem captura `ValueError`
  continua funcionando e as mensagens são as mesmas.

### Descontinuado

- `cnpj.format` com letras nos 2 últimos caracteres (os dígitos verificadores,
  que são sempre numéricos): hoje devolve um texto com cara de CNPJ que nunca
  pode existir. Passa a emitir `DeprecationWarning` e, na 0.4.0, lançará
  `ValueError`. **Como migrar:** confira com `cnpj.is_valid` antes de formatar.

### Removido

- **QUEBRA:** suporte ao Python 3.9, que deixou de receber correções de
  segurança em outubro de 2025. A versão mínima passa a ser o Python 3.10.
  **Como migrar:** use Python 3.10 ou mais novo. Como nenhuma versão foi
  publicada no PyPI, ninguém instalou o `pybrdocs` no 3.9 ainda.

### Corrigido

- `ddd.ufs`: o 42 passa a devolver `('PR', 'SC')` (Porto União, SC, usa o 42),
  o 47 `('PR', 'SC')` (Rio Negro, PR) e o 49 `('PR', 'SC')` (Barracão, PR),
  como no Plano Geral de Códigos Nacionais da Resolução Anatel 749/2022. Antes
  cada um devolvia só uma UF. A tabela de 67 códigos foi conferida, município
  por município, com esse plano.

## [0.2.0] - 2026-12-15

### Adicionado

- Módulo `pybrdocs.types` com os protocolos `Document` e `GeneratableDocument`:
  o contrato que todo documento cumpre, útil para escrever código genérico e
  tipado (`def normalizar(doc: Document, valor: str)`).
- Docstrings com exemplos executáveis em todas as funções públicas.
- Pasta `examples/` com 7 exemplos: formulário, planilha CSV, dados de teste,
  CNPJ alfanumérico, pandas e Pydantic.
- Política de versionamento e de descontinuação em `VERSIONAMENTO.md`.

### Alterado

- **QUEBRA:** entrada estrita. `is_valid` retorna `False` e `format` lança
  `ValueError` quando a entrada tem caracteres além de dígitos (e letras, no
  CNPJ), espaços, `.`, `-` e `/`, ou mais de 64 caracteres. Antes,
  `"CPF: 158.813.998-03"` era aceito. **Como migrar:** remova rótulos e
  outros textos antes de validar. Ver a seção Segurança.
- Mensagens de erro de `format` explicam o problema ("CPF deve ter 11
  dígitos, mas a entrada tem 3.") e nunca repetem o valor recebido.
- `format` lança `TypeError` com mensagem clara quando a entrada não é `str`
  (antes era um erro interno do módulo `re`).
- `is_valid` declara `value: object` em vez de `str`, refletindo que aceita
  qualquer entrada. Compatível com o código existente.

### Corrigido

- `is_valid` não lança mais exceção quando a entrada não é `str` (ex.: `None`
  ou `int`); agora retorna `False`, como documentado.
- Dígitos de outros alfabetos (ex.: `"٣"`) não são mais aceitos como dígitos.

### Segurança

- Entradas como `"<b>158.813.998-03</b>"` ou `"158.813.998-03\n"` eram
  válidas. Quem guardasse o texto original, em vez do resultado de `format`,
  podia guardar HTML (XSS) ou quebras de linha (injeção em logs). Agora são
  recusadas.
- Entradas gigantes (megabytes) eram processadas inteiras; agora são
  recusadas antes de qualquer processamento.

## [0.1.0] - 2026-12-15

### Adicionado

- Primeira versão: CPF, CNPJ (numérico e alfanumérico) e CEP, com
  `is_valid`, `format` e `generate`.

<!--
Links de comparação: ative quando o repositório estiver no GitHub,
trocando <usuario> pelo seu usuário.
[Não lançado]: https://github.com/TheVini/pybrdocs/compare/v0.7.0...HEAD
[0.7.0]: https://github.com/TheVini/pybrdocs/compare/v0.6.0...v0.7.0
[0.6.0]: https://github.com/TheVini/pybrdocs/compare/v0.5.0...v0.6.0
[0.5.0]: https://github.com/TheVini/pybrdocs/compare/v0.4.0...v0.5.0
[0.4.0]: https://github.com/TheVini/pybrdocs/compare/v0.3.0...v0.4.0
[0.3.0]: https://github.com/TheVini/pybrdocs/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/TheVini/pybrdocs/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/TheVini/pybrdocs/releases/tag/v0.1.0
-->
