# Registros de decisão de arquitetura (ADRs)

Cada arquivo registra **uma** decisão: o contexto, o que foi decidido e as
consequências. ADRs não são apagados; se uma decisão mudar, crie um novo ADR
que "substitui" o anterior e marque o antigo como substituído.

Modelo: copie [`0000-modelo.md`](https://github.com/TheVini/pybrdocs/blob/main/docs/adr/0000-modelo.md).

| Nº | Decisão | Status |
|---|---|---|
| [0001](0001-registrar-decisoes.md) | Registrar decisões em ADRs | Aceito |
| [0002](0002-zero-dependencias.md) | Zero dependências em tempo de execução | Aceito |
| [0003](0003-modulo-por-documento.md) | Um módulo por documento, com contrato via Protocol | Aceito |
| [0004](0004-is-valid-nunca-lanca.md) | `is_valid` nunca lança; `format` lança | Aceito |
| [0005](0005-cnpj-algoritmo-unico.md) | Um só algoritmo para CNPJ numérico e alfanumérico | Aceito |
| [0006](0006-erros-sem-dados-pessoais.md) | Mensagens de erro sem o valor recebido (LGPD) | Aceito |
| [0007](0007-generate-reprodutivel.md) | `generate` com `random` e `rng` injetável | Aceito |
| [0008](0008-entrada-estrita.md) | Entrada estrita: só caracteres de máscara e no máximo 64 | Aceito |
| [0009](0009-python-minimo-3-10.md) | Python mínimo 3.10 | Aceito |
| [0010](0010-complexidade-big-o.md) | Documentar a complexidade (Big O) de todo código | Aceito |
| [0011](0011-site-de-documentacao.md) | Site de documentação com Zensical no GitHub Pages | Aceito |
| [0012](0012-validate-e-excecoes.md) | `validate` e exceções que explicam a invalidez | Aceito |
| [0013](0013-placa-de-veiculo.md) | Placa de veículo: um módulo para os dois padrões, com conversão | Aceito |
| [0014](0014-inscricao-estadual-por-uf.md) | Inscrição estadual: a UF é parâmetro obrigatório, e só algumas UFs | Aceito |
| [0015](0015-inscricao-estadual-em-lotes.md) | Inscrição estadual: UFs novas em lotes, com mais de um tamanho e prefixo | Aceito |
| [0017](0017-dados-de-referencia.md) | Dados de referência brasileiros, embutidos e sem rede | Aceito |
| [0018](0018-nomes-ficticios.md) | Nomes fictícios: um módulo fora do contrato de documento | Aceito |
| [0020](0020-feriados-por-regra.md) | Feriados nacionais calculados por regra, de 2003 a 9999 | Aceito |
| [0021](0021-importacao-preguicosa.md) | Importação preguiçosa dos módulos no `__init__` | Aceito |
| [0022](0022-telefone.md) | Telefone brasileiro: validar, formatar e gerar, com entrada própria | Aceito |
| [0023](0023-dias-uteis.md) | Dias úteis em módulo próprio, só com feriados legais | Aceito |
| [0024](0024-import-pybrdocs.md) | O nome do import passa a ser `pybrdocs` | Aceito |
| [0025](0025-linha-de-comando.md) | Linha de comando: `pybrdocs <documento> <comando>` | Aceito |
| [0026](0026-cli-bilingue.md) | Linha de comando bilíngue (português e inglês) | Aceito |
| [0027](0027-dias-uteis-pontos-facultativos.md) | Dias úteis: ponto facultativo opcional com `optional_days` | Aceito |
| [0028](0028-cli-inscricao-estadual.md) | Linha de comando: inscrição estadual com `--uf` | Aceito |
| [0029](0029-cli-dias-uteis.md) | Linha de comando: dias úteis como grupo de comandos | Aceito |
| [0030](0030-feriados-estaduais-com-aviso.md) | Feriados estaduais com aviso: Goiás e Santa Catarina | Aceito |
| [0031](0031-conferencia-de-dados-ddi-ddd.md) | Conferência periódica das tabelas de DDI e DDD, fora do pacote | Aceito |
| [0032](0032-sbom-no-ci.md) | SBOM CycloneDX gerado no CI de publicação, fora do pacote | Aceito |
| [0033](0033-mascaramento-de-documentos.md) | Mascaramento de CPF e CNPJ em módulo próprio | Aceito |
| [0034](0034-extracao-de-texto-livre.md) | Extração de CPF, CNPJ e CEP de texto livre, com limite de texto próprio | Aceito |
| [0035](0035-cli-mascara-e-extrair.md) | Linha de comando: `mascara mascarar` e `extrair achar` | Aceito |
| [0036](0036-boleto-valor-e-vencimento.md) | Boleto: ler banco, moeda, valor e vencimento com `parse` | Aceito |
| [0037](0037-pix-copia-e-cola.md) | Pix copia e cola: conferir formato e CRC16 num módulo fora do contrato | Aceito |
| [0038](0038-cli-boleto-e-pix.md) | Linha de comando: `boleto interpretar` e `pix_copia_e_cola validar` | Aceito |
| [0039](0039-boleto-de-arrecadacao.md) | Boleto de arrecadação num módulo próprio | Aceito |
| [0040](0040-readme-em-ingles.md) | README em inglês como tradução do README em português | Aceito |
| [0041](0041-pypi-bilingue.md) | Página do PyPI em português e inglês | Aceito |
| [0042](0042-cli-boleto-de-arrecadacao.md) | Linha de comando: `boleto_arrecadacao` (`validar`, `formatar`, `interpretar`) | Aceito |
| [0043](0043-site-em-ingles-guia-e-referencia.md) | Site: guia e referência em inglês | Aceito |
