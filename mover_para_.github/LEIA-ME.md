# Mover para `.github/`

A sessão que criou este PR não consegue escrever em `.github/`. Mova à mão:

```bash
git mv mover_para_.github/workflows/conferir-dados.yml .github/workflows/conferir-dados.yml
git rm mover_para_.github/LEIA-ME.md
```

Depois confira com `zizmor --offline .github/` e rode o workflow uma vez em
Actions > "Conferir DDI e DDD (mensal)" > Run workflow. Ver ADR 0031.

## Publicação com SBOM (ADR 0032)

`workflows/publish.yml` desta pasta é o `.github/workflows/publish.yml` atual
mais um passo que gera o SBOM CycloneDX e o guarda como artefato `sbom`. Para
aplicar (só vale a partir da próxima tag):

```bash
git mv -f mover_para_.github/workflows/publish.yml .github/workflows/publish.yml
```

Os atestados do PyPI já são gerados pelo `pypa/gh-action-pypi-publish`; nada a
mudar. Confira com `zizmor --offline .github/` (sem achados nesta versão).
Quando tudo estiver movido, apague a pasta `mover_para_.github/`.
