# Política de segurança

## Versões com suporte

Enquanto o projeto estiver na série `0.x`, só a versão mais recente recebe
correções.

## Como reportar uma vulnerabilidade

**Não abra uma issue pública.** Use o
[relato privado de vulnerabilidades do GitHub](https://docs.github.com/pt/code-security/security-advisories/guidance-on-reporting-and-writing-information-about-vulnerabilities/privately-reporting-a-security-vulnerability)
(aba *Security* do repositório, botão *Report a vulnerability*).

Inclua o que for preciso para reproduzir o problema, **sem dados pessoais
reais**: gere números de exemplo com `cpf.generate()` e `cnpj.generate()`.

Você deve receber uma resposta em até 7 dias. Se o problema for confirmado,
publicamos a correção e um aviso de segurança, com crédito a quem reportou
(se desejar).

## O que conta como vulnerabilidade aqui

- Uma entrada que faça `is_valid` lançar exceção ou travar (ex.: consumo
  excessivo de CPU ou memória).
- Um documento inválido aceito como válido, ou o contrário, de forma que
  possa ser explorada.
- Qualquer caminho pelo qual a biblioteca registre ou envie dados.

Os geradores (`generate`) usam `random` e **não** são criptograficamente
seguros. Isso é intencional: eles servem só para dados de teste.

## Medidas de segurança da biblioteca

- **Entrada estrita** ([ADR 0008](https://github.com/TheVini/pybrdocs/blob/main/docs/adr/0008-entrada-estrita.md)): só
  dígitos (e letras, no CNPJ), espaços, `.`, `-` e `/`, com no máximo 64
  caracteres. `"<b>158.813.998-03</b>"` ou `"158.813.998-03\n"` são
  inválidos, e uma entrada gigante é recusada antes de ser processada.
- **Sem ReDoS:** as expressões regulares são só classes de caracteres, de
  tempo linear.
- **Sem vazamento em logs:** mensagens de erro nunca repetem o valor recebido.
- **Sem I/O, rede ou estado:** nada é gravado ou enviado.
- **Zero dependências** em tempo de execução: nenhuma cadeia de terceiros.

**Boa prática para quem usa:** guarde o resultado de `format(...)`, não o texto
original digitado pelo usuário.

## Verificações automáticas no CI

- `ruff` com as regras de segurança do bandit (`S`).
- `pip-audit`: vulnerabilidades conhecidas nas ferramentas de desenvolvimento.
- `zizmor`: auditoria dos workflows do GitHub Actions.
- Actions fixadas por hash de commit, `persist-credentials: false` e
  permissões mínimas (`contents: read`).
- Dependabot com espera de 7 dias antes de propor versões novas.

## Para quem usa em empresas (registros de artefatos)

Empresas costumam colocar um registro interno (Artifactory, Nexus e similares)
na frente do PyPI e só liberam pacotes que passam por uma revisão. Os critérios
variam e **cada empresa decide os seus**; estes são os pontos comuns e o que o
`pybrdocs` oferece para cada um:

| Ponto comum | Situação |
| --- | --- |
| Licença clara e permissiva | MIT, em `LICENSE` e no metadado (`License-Expression: MIT`, `License-File`). |
| Poucas dependências | Zero dependências de execução (ADR 0002). |
| Sem vulnerabilidades conhecidas | `pip-audit` no CI para as ferramentas de desenvolvimento; o pacote não depende de nada. Relatos: seção acima. |
| Sinais de manutenção | `CHANGELOG.md`, esta política, canal privado de relato e [política de versionamento](https://github.com/TheVini/pybrdocs/blob/main/VERSIONAMENTO.md). |
| Origem confiável | Publicação por Trusted Publishing (OIDC), sem token salvo; o PyPI guarda atestados (*attestations*) de cada arquivo, que dá para conferir com a ferramenta de verificação do PyPI. |
| Versões fixas e hashes | Fixe a versão e use `pip install --require-hashes -r requirements.txt` com os `sha256` da página de arquivos do PyPI (não há dependências, então a lista tem uma linha). |
| SBOM | Cada release gera um SBOM CycloneDX no CI (artefato do workflow de publicação), fora do pacote. Como não há dependências, ele lista só o `pybrdocs`. |
| Idade e uso mínimos | Só o tempo resolve; o projeto está na série `0.x` (alfa). |

Exemplo de `requirements.txt` (troque pelos hashes da versão que você usa):

```text
pybrdocs==X.Y.Z \
    --hash=sha256:<hash do wheel> \
    --hash=sha256:<hash do sdist>
```

**Privacidade:** não envie dados pessoais reais em issues, relatos ou testes.
Use números gerados pela biblioteca (`generate`, com semente fixa).
