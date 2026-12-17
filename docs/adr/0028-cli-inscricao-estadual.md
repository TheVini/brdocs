# 0028. Linha de comando: inscrição estadual com `--uf`

- **Status:** Aceito
- **Data:** 2026-12-17

## Contexto

O ADR 0025 deixou a inscrição estadual (IE) fora da CLI porque ela exige a UF
(ADR 0014) e disse que entraria "depois, se houver pedido". O pedido veio.

Conferido contra as regras do projeto, ele **não contradiz** nenhuma:

- o ADR 0025 previu a inclusão; nada em `docs/arquitetura.md` a proíbe;
- reaproveita `inscricao_estadual.validate`, `format` e `generate`: a entrada
  segue estrita (ADR 0008) e as mensagens não repetem o valor (ADR 0006);
- `VERSIONAMENTO.md`: só acrescenta um documento e uma opção; comandos,
  opções, códigos de saída e o formato da saída não mudam para quem já usa;
- zero dependências (ADR 0002) e sem I/O novo fora de `_cli.py`.

## Decisão

1. **Documento `inscricao_estadual`** (também `inscricao-estadual`, como
   `titulo-eleitor`), com `validar`, `formatar` e `gerar` e as mesmas opções dos
   outros (`--mascara`, `--semente`, `-n`, `-q`, entrada padrão). Fica numa lista
   própria (`_IE`), fora de `_DOCUMENTS`, porque não cumpre o protocolo
   `Document`.
2. **`--uf` (apelido `--state`)**, obrigatória na IE, em maiúsculas ou
   minúsculas (espaços nas pontas são ignorados). Sem ela, ou com ela em outro
   documento, é uso incorreto (código 2). UF fora de `SUPPORTED_UFS` (as 27) também
   é código 2, e a mensagem lista as UFs suportadas **sem repetir o que foi
   digitado**. Não há UF padrão (ADR 0014). A UF é conferida na CLI antes de
   chamar a biblioteca, para o erro de uso sair no formato da CLI.
3. **Idioma:** textos novos nos dois idiomas em `_TEXT` (ADR 0026). O nome do
   documento é o mesmo em pt e en, como os outros; `--state` é o apelido de
   `--uf`. O motivo em inglês continua só a categoria.
4. **Aviso das fontes:** a biblioteca só expõe as lacunas das regras na
   documentação (docstring e site), não em tempo de execução. A CLI não
   acrescenta aviso à saída (mudaria o formato `válido` / `inválido`); a ajuda de
   `--uf` cita que em algumas UFs (como RJ e DF) a regra tem lacunas na fonte
   oficial e aponta a página da IE no site.
5. **Contrato público:** o documento, `--uf` / `--state` e os códigos de saída
   acima. O texto da ajuda e das mensagens não é API.

## Alternativas descartadas

- **UF dentro do valor** (`SP:110042490114`) ou **um documento por UF**
  (`ie-sp`): inventa sintaxe nova e mistura valor com opção; o `--uf` espelha o
  `uf=` da biblioteca.
- **UF padrão ou lida de variável de ambiente:** um padrão faria números de
  outra UF parecerem inválidos (ADR 0014).
- **Apelido curto `ie` para o documento:** API maior sem pedido; o ADR 0026 manda
  um nome por documento.
- **Aviso na saída** para UFs com fonte incompleta: quebraria o formato da saída
  e o `-q`, e a lista de UFs ressalvadas mudaria com a biblioteca.

## Consequências

- Nova opção `--uf` aparece na ajuda de todos os documentos, mas só vale na IE.
- `pybrdocs.inscricao_estadual` passa a ser importado pela CLI (só para
  `SUPPORTED_UFS`); a importação preguiçosa do `__init__` (ADR 0021) não muda.
- Cada UF nova na biblioteca já funciona na CLI, sem mudar `_cli.py`.
- Complexidade: a conferência da UF é O(u) em tempo e O(1) em espaço, com u = 27
  UFs (fixo); o resto não muda (ADR 0010 e 0025).
