# Mover para `.github/`

A sessão que criou este PR não consegue escrever em `.github/`. Mova à mão:

```bash
git mv mover_para_.github/workflows/conferir-dados.yml .github/workflows/conferir-dados.yml
git rm mover_para_.github/LEIA-ME.md
```

Depois confira com `zizmor --offline .github/` e rode o workflow uma vez em
Actions > "Conferir DDI e DDD (mensal)" > Run workflow. Ver ADR 0031.
