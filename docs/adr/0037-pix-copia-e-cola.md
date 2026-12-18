# 0037. Pix copia e cola: conferir formato e CRC16 num módulo fora do contrato

- **Status:** Aceito
- **Data:** 2026-12-18

## Contexto

O Vinicius pediu (2026-12-18) o item "chave e código Pix (copia e cola): validar
o formato e o CRC". A **chave Pix aleatória** já existe (`pybrdocs.pix_aleatoria`,
ADR 0003) e o **PIS/NIT** também (`pybrdocs.pis`), então só falta o **Pix copia e
cola**: o texto do BR Code, o mesmo do QR Code do Pix.

Isso conflita com o ADR 0008 (entrada estrita): o código tem até 512 caracteres,
com letras, espaços e símbolos (nome e cidade do recebedor), e o limite dos
documentos é 64 caracteres com só dígitos, letras, espaço, `.`, `-` e `/`. O
Vinicius confirmou, numa decisão explícita, o módulo próprio com este ADR. Conferido
contra `docs/arquitetura.md` e `VERSIONAMENTO.md`: validar o código não consulta
serviço externo nem diz se a chave ou a cobrança existe (não-objetivos), e a
API nova é só adição (minor).

## Decisão

1. Criar o módulo `pybrdocs.pix_copia_e_cola`, **fora** de `DOCUMENTS` e do contrato
   `Document` (como `extrair` e `mascara`): não tem `format` nem `generate`. Os
   módulos dos documentos e o limite de 64 caracteres deles **não mudam**.
2. API: `is_valid(value) -> bool` (nunca lança), `validate(value) -> str` (devolve
   o código sem os espaços das pontas, ou lança `InvalidLength`, `InvalidFormat` ou
   `InvalidChecksum`; `TypeError` para não-`str`) e `MAX_PAYLOAD_LENGTH = 512`.
3. Entrada própria: até 512 caracteres, só ASCII imprimível (espaço a `~`; sem
   quebra de linha, caractere de controle ou acento). Espaços e quebras de linha
   **nas pontas** são ignorados, porque quem copia e cola costuma trazê-los.
   Acima do limite, `InvalidLength` antes de qualquer varredura, sem repetir o
   código (ADR 0006).
4. O que se confere (Manual de Padrões para Iniciação do Pix 2.10.0, seções 2.5 a
   2.7): os campos `IITT<valor>` sem sobra e sem repetição; campo 00 primeiro e
   igual a `01`; campo 01 (se houver) `11` ou `12`; um campo 26 a 51 com o GUI
   `br.gov.bcb.pix` (sem diferenciar maiúsculas) e, dentro dele, a chave (01) **ou**
   a URL (25), e só uma; 52 com 4 dígitos; 53 igual a `986`; 54 (se houver) como
   `123.45`; 58 igual a `BR`; 59 e 60 preenchidos, com até 25 e 15 caracteres; 62
   presente, com o txid (05) de 1 a 25 letras e dígitos ou `***`; campo 63 por
   último, com 4 dígitos hexadecimais que batem com o CRC.
5. **CRC:** CRC-16/CCITT-FALSE (polinômio 0x1021, início 0xFFFF) sobre o código
   inteiro até o `6304`, em hexadecimal maiúsculo (manual, seção 2.6.3, nota 28).
   Os exemplos do manual (`1D3D`, estático, e `64E4`, dinâmico) são vetores de
   teste. O CRC lido em minúsculas também é aceito.
6. **O que não é conferido:** o conteúdo da chave (CPF, e-mail, telefone ou UUID),
   a URL do código dinâmico, a existência ou o pagamento da cobrança, e os campos
   de outros arranjos (só precisam estar bem formados no nível dos campos).
7. **De memória, sem fonte lida:** o Manual do BR Code (EMV) não foi lido. Vêm
   dele, de memória: o limite de 512 caracteres do código, os máximos de 25 (nome)
   e 15 (cidade), o formato do valor do campo 54 e o campo 00 primeiro e o 63
   por último. Aceitar o CRC em minúsculas também é escolha do projeto. Se a EMV
   disser outra coisa, o módulo muda numa minor ou major, conforme o caso.
8. Complexidade (ADR 0010): tempo e espaço O(n), com n limitado a 512 e checado
   por `len` antes de varrer; ou seja, O(1) na prática. Os campos são lidos por
   índice, sem regex sobre o texto inteiro (só classes de caracteres simples,
   sem ReDoS). Documentada na `Note:` e em `docs/arquitetura.md`.
9. Fora deste PR (uma mudança por PR): `parse` dos campos (chave, valor, nome),
   `generate` do código, as outras chaves Pix (CPF, CNPJ, telefone e e-mail) e a
   linha de comando.

## Consequências

- Segunda exceção documentada ao ADR 0008 (a primeira é o `extrair`, ADR 0034),
  restrita a este módulo e limitada por `MAX_PAYLOAD_LENGTH`.
- O que é aceito e recusado passa a ser contrato: ampliar é minor, restringir é
  **QUEBRA**.
- Código válido não é cobrança real: o formato e o CRC só dizem que o texto não
  foi digitado ou copiado errado. Quem precisa da certeza consulta o PSP.
- O código traz nome e cidade do recebedor e a chave, que são dados pessoais. A
  biblioteca não registra nem envia nada; os testes só usam o exemplo do manual
  (nome fictício) e chaves geradas com semente fixa.
