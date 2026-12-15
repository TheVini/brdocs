# 0005. Um só algoritmo para CNPJ numérico e alfanumérico

- **Status:** Aceito
- **Data:** 2026-12-15

## Contexto

A IN RFB 2.229/2024 permite letras nos 12 primeiros caracteres do CNPJ a
partir de julho de 2026. A Receita e o Serpro definem o valor de cada
caractere como `ASCII - 48`, o que dá `0-9` para dígitos e `17-42` para `A-Z`.
Fontes: [RFB](https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/perguntas-e-respostas/cnpj/cnpj-alfanumerico.pdf),
[Serpro](https://serpro.gov.br/menu/noticias/videos/calculodvcnpjalfanaumerico.pdf).

## Decisão

Um único `_check_digit` com `ord(c) - 48` atende aos dois formatos. Não há
flag nem função separada para o formato antigo. Letras minúsculas são aceitas
na entrada e convertidas para maiúsculas.

## Consequências

Código menor e sem ramos. Se a Receita mudar a regra, há um só lugar para
mudar, protegido por `tests/test_official_vectors.py`.
