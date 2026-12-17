# 0031. Conferência periódica das tabelas de DDI e DDD, fora do pacote

- **Status:** Aceito
- **Data:** 2026-12-17

## Contexto

Os módulos `ddi` e `ddd` embutem tabelas (ADR 0017) conferidas com a UIT (lista
de 15/12/2016) e com o Plano Geral de Códigos Nacionais da Anatel (Resolução
749/2022). Nada avisa quando uma fonte muda, então as tabelas podem ficar
desatualizadas sem ninguém perceber. O pacote não pode buscar dados em tempo de
execução (ADR 0002, ADR 0017 e o não-objetivo "consultar serviços externos").

Investigação: os sites da UIT e da Anatel não oferecem a lista em formato de
máquina estável (a UIT publica PDF; o painel da Anatel é uma página dinâmica) e
não foram acessíveis do ambiente onde este ADR foi escrito, então nenhum leitor
automático deles foi escrito nem testado. O repositório do `libphonenumber`
(Google, Apache 2.0) acompanha os dois e é legível por HTTPS.

## Decisão

- Um script `tools/conferir_dados.py`, **fora de `src/`** (não vai no wheel nem
  no sdist), só com a biblioteca padrão. Ele baixa do `libphonenumber` a lista
  de códigos de país e os prefixos de DDD, e compara os **códigos** com
  `ddi.is_valid` e `ddd.is_valid` (API pública). Sai com 0 (igual), 1
  (diferenças) ou 2 (fonte ilegível ou com formato novo).
- Um workflow mensal do GitHub Actions (`conferir-dados.yml`) roda o script e,
  se houver diferença, abre uma issue com o relatório (sem duplicar issue
  aberta). Permissões mínimas e actions fixadas por hash.
- A fonte oficial continua sendo conferida **à mão**: o relatório sempre traz
  os links e a data da última conferência oficial, e o `CONTRIBUTING.md`
  descreve o procedimento.

## Consequências

- Códigos de país e DDDs novos ou removidos chamam a atenção sem ninguém
  lembrar de olhar. O pacote não muda e continua sem rede.
- **Limites:** a fonte é secundária e pode atrasar em relação à UIT e à Anatel;
  só códigos são comparados (não nomes de países nem as UFs de cada DDD, porque
  a geocodificação do `libphonenumber` tem homônimos que dariam alarme falso);
  se o `libphonenumber` mudar de formato, o script falha com código 2 em vez de
  mentir. O resultado "sem diferenças" não prova que a tabela bate com a fonte
  oficial.
- Se um dia a UIT ou a Anatel publicarem dados abertos estáveis, um leitor
  para eles entra no mesmo script (novo ADR se mudar o desenho).
