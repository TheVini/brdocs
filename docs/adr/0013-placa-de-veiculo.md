# 0013. Placa de veículo: um módulo para os dois padrões, com conversão

- **Status:** Aceito
- **Data:** 2026-12-16

## Contexto

A placa de veículo existe em dois padrões que convivem: o antigo
(`ABC-1234`) e o Mercosul (`ABC1C34`). A Resolução Contran 969/2022 define os
dois (Art. 2º, § 3º e Anexo I, item 1.2) e, no Anexo II, a tabela que converte
a placa antiga na Mercosul. Ao contrário dos outros documentos, a placa não
tem dígito verificador e tem letras, e o mesmo veículo aparece com placas
diferentes em sistemas diferentes.

## Decisão

- Um módulo, `pybrdocs.placa`, valida os dois padrões. `format` põe hífen na
  antiga e deixa a Mercosul sem separador, como na resolução; não converte.
- O módulo ganha duas funções além da API comum (ADR 0003 e 0012):
  `to_mercosul` e `to_old`, porque a conversão tem regra oficial e é o
  problema prático de quem cruza bases antigas e novas. As duas devolvem a
  placa compacta e deixam passar, sem mudança, a placa que já está no padrão
  pedido. `to_old` lança `InvalidFormat` se o 5º caractere for de K a Z,
  porque o Anexo II reserva A a J para a conversão.
- `generate(masked=False, rng=None, *, mercosul=True)`: gera no padrão
  Mercosul, o único emitido hoje. O parâmetro novo é só por nome
  (`VERSIONAMENTO.md`).
- `is_valid` aceita qualquer letra no 5º caractere: as placas de A a J são as
  convertidas, que circulam.
- O nome do módulo segue o nome do documento em português, como `cpf` e
  `cnpj`.

## Consequências

- Fica fácil comparar placas de bases diferentes (`to_mercosul` nas duas).
- A API da placa é maior que a dos outros documentos. Outro documento só
  deve ganhar função extra com regra oficial e um uso tão claro quanto este.
- Não há `InvalidChecksum` para a placa: os erros são de tamanho ou formato.
