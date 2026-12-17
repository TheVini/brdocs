# 0014. Inscrição estadual: a UF é parâmetro obrigatório, e só algumas UFs

- **Status:** Aceito
- **Data:** 2026-12-16

## Contexto

Cada UF tem a sua regra de tamanho, máscara e dígito verificador para a
inscrição estadual (IE). O mesmo número pode ser válido numa UF e inválido em
outra, então `is_valid(value)` sozinho não responde nada. Os outros documentos
cumprem o contrato `pybrdocs.types.Document` (ADR 0003), em que `is_valid` e
`format` recebem só o valor. As regras vêm dos roteiros de crítica do
Sintegra (`sintegra.gov.br/Cad_Estados/cad_UF.html`), escritos pelas próprias
secretarias de fazenda; alguns têm lacunas ou erros de digitação, que o código
e o site sinalizam. Em 2026-12-16 o Vinicius escolheu começar por SP, MG, RJ,
PR e RS, e somar as outras UFs depois, em lotes.

## Decisão

- Um módulo, `pybrdocs.inscricao_estadual`, com `is_valid`, `validate`, `format` e
  `generate`, todas com a UF em um parâmetro **só por nome e obrigatório**:
  `is_valid(value, *, uf="SP")`. Não há UF padrão, porque um padrão faria
  números válidos de outra UF parecerem inválidos.
- O módulo **não cumpre** o protocolo `Document` (a assinatura é outra) e fica
  de fora de `DOCUMENTS` em `tests/test_api.py`, com testes próprios.
- `SUPPORTED_UFS` (tupla ordenada) faz parte da API pública. Uma UF fora dela,
  ou um `uf` que não seja `str`, é erro de **uso**, não de valor: lança
  `ValueError` (`TypeError` para não-`str`), inclusive em `is_valid`. O ADR 0004
  continua valendo para o `value`: nunca lança por causa dele. Devolver `False`
  para uma UF sem regra recusaria inscrições válidas em silêncio.
- Só entram IEs numéricas. A IE de produtor rural de SP (começa com `P`) fica
  de fora por ora.
- Cada UF nova entra em PR próprio e é uma versão minor (só cresce
  `SUPPORTED_UFS`). Regra sem fonte oficial ou com lacuna é sinalizada na
  docstring, no site e no CHANGELOG.

## Consequências

- Quem valida IE precisa saber a UF, o que é inevitável.
- A API do módulo é a única que foge do contrato comum; o custo é uma exceção
  documentada, e `tests/typing/` confere o uso.
- Uma UF sem regra recusa com erro claro, em vez de `False`: o código do
  usuário precisa tratar `ValueError` se a UF vem de dados externos.
- Cada UF nova pede vetores de teste da fonte oficial e conferência da regra.
