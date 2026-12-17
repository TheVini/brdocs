# Chave Pix aleatória

A chave Pix aleatória (também chamada EVP) é um **UUID** gerado pelo DICT, o
diretório de chaves do Banco Central: 32 dígitos hexadecimais em cinco grupos
separados por hífen (`8-4-4-4-12`), 36 caracteres no total.

O [Manual Operacional do DICT](https://www.bcb.gov.br/content/estabilidadefinanceira/pix/Regulamento_Pix/versoes_futuras/X_ManualOperacionaldoDICT-versao8-5.pdf)
(versão 8.5, seção "Chaves Pix") define o formato
`XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX` como "UUID gerado pelo DICT, conforme
formato especificado na RFC4122". O
[Manual de Padrões para Iniciação do Pix](https://www.bcb.gov.br/content/estabilidadefinanceira/pix/Regulamento_Pix/II_ManualdePadroesparaIniciacaodoPix.pdf)
(versão 2.10.0, seção 2.5.1) traz o exemplo
`123e4567-e12b-12d1-a456-426655440000`.

!!! note "O que o `pybrdocs` aceita"
    O manual **não exige a versão 4** do UUID (o exemplo dele é versão 1) e não
    diz se as letras são minúsculas ou maiúsculas. Por isso `is_valid` aceita
    qualquer UUID bem formado, em qualquer caixa, com ou sem hífens. `format`
    devolve sempre minúsculas, como pede a RFC 4122, e `generate` produz UUIDs da
    versão 4.

!!! warning "Só o formato"
    O módulo não diz se a chave existe, a quem pertence nem se está ativa: isso
    só o DICT sabe, e consultá-lo não é objetivo do projeto. Também só cobre
    esta chave. CPF e CNPJ têm módulo próprio, e telefone e e-mail não têm regra
    única.

```python
from pybrdocs import pix_aleatoria

pix_aleatoria.is_valid("123E4567-E12B-12D1-A456-426655440000")  # True
pix_aleatoria.format("123E4567E12B12D1A456426655440000")
# '123e4567-e12b-12d1-a456-426655440000'
pix_aleatoria.validate("123e4567-e12b-12d1-a456-426655440000")
# '123e4567e12b12d1a456426655440000' (a forma que se guarda)
```
