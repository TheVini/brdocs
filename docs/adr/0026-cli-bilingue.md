# 0026. Linha de comando bilíngue (português e inglês)

- **Status:** Aceito
- **Data:** 2026-12-17

## Contexto

A CLI do ADR 0025 só fala português (comandos, `--help` e mensagens). Quem
não lê português consegue usá-la, mas a ajuda e os erros ficam opacos. O
pedido é que `--help` e as mensagens existam também em inglês, sem mudar nada
para quem já usa.

Conferido contra as regras do projeto, o pedido **não contradiz** nenhuma:

- não é um não-objetivo de `docs/arquitetura.md`;
- zero dependências (ADR 0002): um dicionário de textos no próprio `_cli.py`,
  sem `gettext` externo nem arquivos de tradução;
- `VERSIONAMENTO.md`: só acrescenta opções e apelidos; nomes, opções,
  códigos de saída e o formato `válido` / `inválido: ...` não mudam por
  padrão;
- ADR 0006: nenhuma mensagem nova repete o valor recebido.

## Decisão

1. **Escolha do idioma**, nesta ordem: `--lang pt|en`, a variável de ambiente
   `PYBRDOCS_LANG` (`pt` ou `en`, sem diferenciar maiúsculas; vazia vale como
   não definida) e, por fim, o padrão **português**.
2. **Nunca inferir pelo idioma do sistema** (`LANG`, `LC_ALL`, `locale`).
   Quem já usa a CLI em scripts leu `válido` e `inválido: ...`; se a saída
   passasse a depender do locale da máquina ou do CI, o mesmo script mudaria de
   comportamento sem ninguém ter pedido. Inglês é sempre escolha explícita.
3. **Valor desconhecido** em `--lang` ou em `PYBRDOCS_LANG` é erro de uso
   (código 2), sem repetir o valor. A mensagem é bilíngue, porque o idioma
   ainda não está decidido. Ignorar o valor em silêncio esconderia o erro de
   digitação.
4. **Apelidos em inglês**, além dos nomes atuais (que continuam valendo e
   continuam sendo os da documentação): `validate`, `format`, `generate` para
   os comandos e `--quiet`, `--mask`, `--seed`, `--count`, `--alphanumeric`
   para as opções (`-q` e `-n` não mudam). Os nomes dos documentos (`cpf`,
   `titulo_eleitor`...) são os mesmos nos dois idiomas.
5. **O que muda com `--lang en`:** a ajuda, os erros de uso, `valid` /
   `invalid: <motivo>` e `value N: <motivo>`. Códigos de saída e estrutura da
   saída são idênticos nos dois idiomas.
6. **O motivo da invalidez em inglês é só a categoria**, pelo tipo da exceção:
   `wrong length` (`InvalidLength`), `wrong check digit` (`InvalidChecksum`) e
   `invalid format` (`InvalidFormat`). Em português continua a mensagem da
   biblioteca, que é em português. Isso mantém o texto da exceção fora do
   contrato público (`VERSIONAMENTO.md`, seção 2) e não toca em nenhum módulo
   de documento.
7. **Identificação do idioma sem custo:** `--lang` é lido por um pré-parser
   mínimo antes de montar o parser principal, para que `--help` já saia no
   idioma certo, e continua declarado no parser principal para aparecer na
   ajuda.
8. **Contrato público:** o `--lang`, a variável `PYBRDOCS_LANG`, os apelidos
   acima e o formato `valid` / `invalid: ...` em inglês. O texto da ajuda e o
   texto do motivo (nos dois idiomas) não são API.

## Alternativas descartadas

- **Só inglês:** quebraria a saída existente (`válido`) e contraria a
  documentação, que é em português.
- **Inferir o idioma pelo locale:** descartado no item 2; é o risco que mais
  pesa, porque a mudança seria silenciosa.
- **`gettext` / arquivos `.po`:** pede arquivos de dados no pacote e
  ferramentas de compilação; dois idiomas cabem em um dicionário legível
  (princípio da simplicidade).
- **Traduzir as mensagens de erro da biblioteca** (o motivo completo em
  inglês): tocaria uns 15 módulos e dobraria os textos que precisam de
  conferência. Fica como possível ADR futuro, se houver pedido; o item 6 já dá
  uma saída útil em inglês.
- **Traduzir também os nomes dos documentos** (`voter-id`...): API maior sem
  pedido, e quebraria a regra de um nome por módulo (ADR 0003).
- **`--lang` inválido cai no português em silêncio:** esconde erro de uso.

## Consequências

- Texto novo da CLI precisa entrar nos dois idiomas em `_TEXT`; um teste
  confere que as chaves são as mesmas.
- As mensagens do próprio `argparse` (como "invalid choice") continuam em
  inglês nos dois idiomas, como já eram; o prefixo `erro:` / `error:` segue o
  idioma. Os títulos `positional arguments` e `options` da ajuda também
  continuam do `argparse`.
- Em inglês, o motivo perde o detalhe da regra (por exemplo, "todos os dígitos
  são iguais" vira `invalid format`). Quem precisa do detalhe usa `--lang pt`
  ou a biblioteca.
- Complexidade: O(a) em tempo e O(1) em espaço para escolher o idioma, com a =
  número de argumentos; o restante da CLI não muda (ADR 0010).
