# Pix copia e cola (BR Code)

O "Pix copia e cola" é o texto do **BR Code**, o mesmo que vai dentro do QR Code
do Pix. `pybrdocs.pix_copia_e_cola` confere o **formato** dos campos e o **CRC16**.
Não é documento e fica fora do contrato dos documentos; também é a exceção ao
limite de 64 caracteres, com limite próprio de 512 (ver o
[ADR 0037](../adr/0037-pix-copia-e-cola.md)).

```python
from pybrdocs import pix_copia_e_cola

codigo = (
    "00020126580014br.gov.bcb.pix0136123e4567-e12b-12d1-a456-426655440000"
    "5204000053039865802BR5913Fulano de Tal6008BRASILIA62070503***63041D3D"
)
pix_copia_e_cola.is_valid(codigo)  # True
pix_copia_e_cola.is_valid(codigo[:-4] + "0000")  # False (CRC errado)
pix_copia_e_cola.validate(codigo[:-4] + "0000")  # InvalidChecksum
```

## Como é o código

Uma sequência de campos `IITT<valor>`: `II` é o número do campo, `TT` o tamanho
do valor (2 dígitos cada) e depois o valor. No exemplo acima, `000201` é o campo
00 (versão, sempre `01`), `26 58 ...` é a conta Pix (GUI `br.gov.bcb.pix` e a
chave), `5802BR` é o país e `63041D3D` é o CRC.

| Campo | O que é | Conferência |
|---|---|---|
| 00 | versão | `01`, e é o primeiro |
| 01 | método de iniciação (opcional) | `11` ou `12` |
| 26 a 51 | conta Pix | GUI `br.gov.bcb.pix`; chave (01, estático) **ou** URL (25, dinâmico) |
| 52 | categoria | 4 dígitos |
| 53 | moeda | `986` (real) |
| 54 | valor (opcional) | `123.45`, ponto decimal, até 13 caracteres |
| 58 | país | `BR` |
| 59 / 60 | nome e cidade do recebedor | até 25 e até 15 caracteres |
| 62 | dados adicionais | txid (05): 1 a 25 letras e dígitos, ou `***` |
| 63 | CRC16 | 4 dígitos hexadecimais, é o último |

## O CRC

CRC-16/CCITT-FALSE: polinômio `0x1021`, valor inicial `0xFFFF`, calculado sobre o
código inteiro **incluindo** o `6304` (campo 63 e tamanho 4), sem os 4 dígitos do
próprio CRC. Os exemplos do manual, `1D3D` (estático) e `64E4` (dinâmico), são
vetores de teste.

Fonte: [Manual de Padrões para Iniciação do Pix](https://www.bcb.gov.br/content/estabilidadefinanceira/pix/Regulamento_Pix/II_ManualdePadroesparaIniciacaodoPix.pdf),
versão 2.10.0, seções 2.5 a 2.7.

!!! warning "Escrito de memória"
    O Manual do BR Code (EMV) não foi lido. Vêm dele, de memória: o limite de 512
    caracteres, os máximos de 25 (nome) e 15 (cidade), o formato do valor e a
    regra de o campo 00 vir primeiro e o 63 por último. O CRC em minúsculas é
    aceito por escolha do projeto.

!!! warning "Só o formato e o CRC"
    Código válido não quer dizer cobrança real, chave existente ou pagamento
    feito. O módulo não confere o conteúdo da chave nem acessa a URL do código
    dinâmico, e não lê os campos (não tem `parse`).

Aceita só ASCII imprimível e ignora espaços e quebras de linha nas pontas. Acima
de 512 caracteres lança `InvalidLength` sem varrer o texto, e as mensagens de
erro nunca repetem o código recebido (ele traz a chave e o nome do recebedor).
