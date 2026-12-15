# 0006. Mensagens de erro sem o valor recebido (LGPD)

- **Status:** Aceito
- **Data:** 2026-12-15

## Contexto

Exceções costumam ir parar em logs, ferramentas de monitoramento e
relatórios de erro. CPF é dado pessoal pela LGPD.

## Decisão

Nenhuma mensagem de erro repete o valor recebido. Ela diz o que estava
errado ("CPF deve ter 11 dígitos, mas a entrada tem 3.") e, no `TypeError`,
só o nome do tipo.

## Consequências

Depuração um pouco menos direta. Há teste que garante que o valor não
aparece na mensagem.
