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

O frontmatter segue o formato comum dos repositórios de documentos oficiais (`dou.md`, `bcb.md`, `cvm.md`): primeiro os campos comuns, sempre com os mesmos nomes e na mesma ordem em todas as fontes; depois os campos próprios das normas da CVM.

```markdown
---
id: "cvm:resolucao:250"
fonte: "cvm"
categoria: "norma"
tipo: "Resolução CVM"
numero: "250"
titulo: "Resolução CVM 250"
data: "2026-11-05"
orgao: "Comissão de Valores Mobiliários"
resumo: "Altera a Resolução CVM nº 19, de 25 de fevereiro de 2021."
situacao: "vigente"
url: "https://conteudo.cvm.gov.br/legislacao/resolucoes/resol250.html"
fonte_nome: "Comissão de Valores Mobiliários - Legislação"
data_assinatura: "2026-11-05"
data_publicacao_dou: "2026-11-09"
ementa: "Altera a Resolução CVM nº 19, de 25 de fevereiro de 2021."
revogada: false
url_pdf: "https://conteudo.cvm.gov.br/export/sites/cvm/legislacao/resolucoes/anexos/200/resol250.pdf"
texto_extraido_de: "html"
---
# Resolução CVM 250

> **Ementa:** Altera a Resolução CVM nº 19, de 25 de fevereiro de 2021.

Texto da norma em Markdown.
```

| Campo comum | O que é |
|---|---|
| `id` | `fonte:tipo:número`, único entre todas as fontes |
| `fonte` | código curto da fonte (`dou`, `bcb`, `cvm`...) |
| `categoria` | `norma` aqui; outras fontes usam `ato`, `edital`, `decisao`, `proposicao` |
| `data` | data principal do documento (aqui, a de assinatura; sem ela, a de publicação no DOU), no formato AAAA-MM-DD |
| `resumo` | ementa ou resumo do documento |
| `situacao` | `vigente` ou `revogada` |
| `fonte_nome` | nome por extenso da fonte |

## Rodando localmente

```bash
python -m cvm_md coletar --tipo resolucao --de 1 --ate 400 --saida dados
python -m cvm_md normalizar                     # leva o frontmatter de dados/ ao formato comum
python -m pytest -q
```
