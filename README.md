# cvm.md

As normas da Comissão de Valores Mobiliários em Markdown, organizadas para serem lidas por IAs. Projeto irmão do
[dou.md](https://github.com/andre991/dou.md) e do [bcb.md](https://github.com/andre991/bcb.md), com o mesmo formato.

**Estado:** prova de conceito, começando pelas Resoluções CVM (numeração iniciada em 2021, que substituiu as
antigas Instruções).

## Fonte

O [portal de legislação da CVM](https://conteudo.cvm.gov.br/legislacao/index.html). Cada norma tem uma página
numerada em sequência (ex.: `/legislacao/resolucoes/resol250.html`) com título, data, ementa, data de publicação
no DOU e o texto em HTML, PDF e DOC. Convertemos o texto em HTML; quando ele não existe, a norma fica com os
metadados e o link do PDF. Normas com texto consolidado ganham o link para ele.

## Onde estão os dados

Pasta [`dados/`](dados/), em `<tipo>/<ano>/<tipo>-cvm-<número>.md`, por exemplo
`dados/resolucao/2026/resolucao-cvm-250.md`.

## Formato de cada norma

```markdown
---
id: "resolucao-cvm-250"
tipo: "Resolução CVM"
numero: "250"
titulo: "Resolução CVM 250"
data_assinatura: "2026-11-05"
data_publicacao_dou: "2026-11-09"
orgao: "Comissão de Valores Mobiliários"
ementa: "Altera a Resolução CVM nº 19, de 25 de fevereiro de 2021."
url: "https://conteudo.cvm.gov.br/legislacao/resolucoes/resol250.html"
url_pdf: "https://conteudo.cvm.gov.br/export/sites/cvm/legislacao/resolucoes/anexos/200/resol250.pdf"
fonte: "Comissão de Valores Mobiliários - Legislação"
---
# Resolução CVM 250

> **Ementa:** Altera a Resolução CVM nº 19, de 25 de fevereiro de 2021.

Texto da norma em Markdown.
```

## Rodando localmente

```bash
python -m cvm_md coletar --tipo resolucao --de 1 --ate 400 --saida dados
python -m pytest -q
```
