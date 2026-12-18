# 0034. Extração de CPF, CNPJ e CEP de texto livre, com limite de texto próprio

- **Status:** Aceito
- **Data:** 2026-12-18

## Contexto

Quem limpa dados (planilhas, campos de observação, e-mails, logs) precisa achar
CPF, CNPJ e CEP **dentro** de um texto, não só validar um número isolado.
Hoje cada projeto escreve a regex à mão, e os erros são sempre os mesmos:
achar documento dentro de um número maior, aceitar número com dígito verificador
errado e não ter limite de tamanho.

Isso conflita com duas regras. O ADR 0008 limita toda entrada a 64 caracteres, e
o ADR 0010 pede um ADR novo para quem remove esse limite ou piora a ordem de
complexidade (hoje toda a API pública é O(1)). Varrer um texto é O(n). O
Vinicius confirmou o desenho abaixo numa decisão explícita.

## Decisão

1. Criar o módulo `pybrdocs.extrair`, **fora** de `DOCUMENTS` e do contrato
   `Document` (como `nome` e `mascara`). Os módulos dos documentos e o limite
   de 64 caracteres deles **não mudam**.
2. Uma função, `find(text)`, que devolve uma tupla de `Match(kind, value, start,
   end)` em ordem de posição. `kind` é `"cpf"`, `"cnpj"` ou `"cep"`; `value` é o
   trecho como está no texto; `start` e `end` são índices em `text`.
3. O que conta como documento:
   - CPF: com pontuação ou 11 dígitos, com os dígitos verificadores corretos.
   - CNPJ: com pontuação ou 14 caracteres, numérico ou alfanumérico, com os
     dígitos verificadores corretos. Sem pontuação, só letras maiúsculas (o
     padrão oficial), para não tratar palavras como CNPJ.
   - CEP: **só com hífen** (`01001-000`) e diferente de `00000-000`. Sem dígito
     verificador, qualquer número de 8 dígitos seria candidato.
4. Falsos positivos: o candidato não pode ter letra ou dígito ASCII colado antes
   ou depois, nem fazer parte de uma sequência maior ligada por `.`, `-` ou `/`
   (`1.158.813.998-03` e `91234-5678` não dão documento). Candidato que não
   passa em `is_valid` do documento é descartado.
5. Limite de texto próprio: `MAX_TEXT_LENGTH = 1_000_000` caracteres. Acima disso,
   `InvalidLength` (um `ValueError`), antes de qualquer varredura e sem repetir o
   texto (ADR 0006). `TypeError` para não-`str`. Quem tem texto maior lê em
   pedaços (por linha, por exemplo).
6. Regex só com classes de caracteres simples e lookarounds de largura fixa, sem
   grupos aninhados com `*` ou `+` (ReDoS). Complexidade: tempo O(n) e espaço
   O(m), com n limitado a `MAX_TEXT_LENGTH` e m = documentos achados; cada
   candidato custa O(1). Documentado na `Note:` e em `docs/arquitetura.md`.
7. Só acha: **não mascara nem remove** o trecho do texto (ver o não-objetivo de
   mascarar texto livre em `docs/arquitetura.md`, ADR 0033). Quem quiser
   esconder usa as posições com `mascara.mask`.
8. A linha de comando fica para outro PR (uma mudança por PR).

## Consequências

- Primeira função pública com tempo linear na entrada; é a exceção documentada
  ao ADR 0008, restrita a este módulo e limitada por `MAX_TEXT_LENGTH`.
- O formato aceito (e o que fica de fora, como CEP sem hífen e CNPJ
  alfanumérico em minúsculas sem pontuação) passa a ser contrato: ampliar é
  minor, restringir é **QUEBRA**.
- Achar não é confirmar: o número é bem formado, mas não se sabe se existe ou é
  de alguém (mesma ressalva dos documentos). Um número de 11 dígitos de outra
  origem (matrícula, protocolo) pode passar nos dígitos verificadores por acaso
  (cerca de 1 em 100 para o CPF).
- Os valores achados são dado pessoal: a biblioteca não registra nem envia nada;
  o cuidado com eles é de quem chama.
