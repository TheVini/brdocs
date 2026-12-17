# 0032. SBOM CycloneDX gerado no CI de publicação, fora do pacote

- **Status:** Aceito
- **Data:** 2026-12-17

## Contexto

Registros de artefatos de empresas (Artifactory, Nexus e similares) e equipes
de segurança costumam pedir um SBOM (lista de componentes) por versão. Cada
empresa define seus critérios; o projeto só precisa tornar o pedido fácil de
atender. O pacote não tem dependências de execução (ADR 0002), então o SBOM é
curto, mas ter o arquivo evita que cada empresa o gere por conta própria.

O PyPI já guarda atestados (*attestations*) dos arquivos, porque o
`pypa/gh-action-pypi-publish` os gera por padrão com Trusted Publishing.

## Decisão

- O job `build` do `publish.yml` instala o wheel recém-construído num ambiente
  limpo e gera um SBOM CycloneDX (JSON) com `cyclonedx-bom`, **só no CI**.
- O SBOM sai como artefato do workflow (`sbom`), sem permissões extras. Não vai
  dentro do wheel nem do sdist e não é enviado ao PyPI.
- Nenhuma dependência nova de execução nem de desenvolvimento do projeto: a
  ferramenta é instalada no job, e a versão dela é fixada no workflow.

## Consequências

- Quem precisa do SBOM o baixa na execução do workflow da tag.
- Anexar o SBOM ao release do GitHub exigiria `contents: write`; fica fora até
  haver necessidade (a permissão maior pede novo ADR).
- A mudança no `publish.yml` precisa ser aplicada à mão (`.github/` não aceita
  escrita da sessão) e só vale a partir da próxima tag.
