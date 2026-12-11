"""Converte uma norma da CVM (metadados da página + HTML do texto) em Markdown."""
import re
from .cvm import TIPOS, data_extenso
from .comum import ordenar
from .markdown import frontmatter, html_md

FONTE_NOME = "Comissão de Valores Mobiliários - Legislação"
CHAVE_DO_TIPO = {nome: chave for chave, (_, nome) in TIPOS.items()}


def padronizar(meta):
    """Leva os metadados de uma norma (formato antigo ou novo) para o formato comum."""
    tipo = meta.get("tipo", "")
    numero = str(meta.get("numero", ""))
    revogada = bool(meta.get("revogada"))
    data = meta.get("data_assinatura") or meta.get("data_publicacao_dou") or meta.get("data", "")
    ementa = meta.get("ementa") or meta.get("resumo", "")
    comuns = {
        "id": f"cvm:{CHAVE_DO_TIPO.get(tipo, tipo)}:{numero}",
        "fonte": "cvm",
        "categoria": "norma",
        "tipo": tipo,
        "numero": numero,
        "titulo": meta.get("titulo", ""),
        "data": data,
        "orgao": meta.get("orgao", "Comissão de Valores Mobiliários"),
        "resumo": ementa,
        "situacao": "revogada" if revogada else "vigente",
        "url": meta.get("url", ""),
        "atualizado_em": meta.get("atualizado_em", ""),
        "fonte_nome": FONTE_NOME,
    }
    proprios = {k: meta.get(k, "") for k in ("data_assinatura", "data_publicacao_dou", "ementa", "revogada",
                                              "url_pdf", "url_consolidada", "texto_extraido_de")}
    proprios["ementa"], proprios["revogada"] = ementa, revogada
    return ordenar(comuns, proprios)


def limpar_word(html):
    """Remove o que o HTML exportado do Word traz de lixo: comentários condicionais, estilos e tags Office."""
    html = re.sub(r"<!--.*?-->", "", html, flags=re.S)
    html = re.sub(r"<(style|xml|head)[^>]*>.*?</\1>", "", html, flags=re.S | re.I)
    html = re.sub(r"</?(o|v|w|m|st1):[^>]*>", "", html, flags=re.I)
    return html


def converter_norma(tipo, numero, meta, texto_html, url_pagina, texto_md="", origem="html"):
    """Devolve (caminho_relativo, texto_md). Sem HTML, aceita o texto já em Markdown (vindo do .docx ou PDF)."""
    nome = TIPOS[tipo][1]
    corpo_md = html_md(limpar_word(texto_html)) if texto_html else texto_md
    corpo_md = re.sub(r"\[([^\]]*)\]\(about:blank\)", r"\1", corpo_md)
    data = data_extenso(corpo_md[:600]) or meta.get("data", "")
    titulo = meta.get("titulo") or f"{nome} {numero}"
    fm = {
        "tipo": nome,
        "numero": str(numero),
        "titulo": titulo,
        "data_assinatura": data,
        "data_publicacao_dou": meta.get("data_dou", ""),
        "orgao": "Comissão de Valores Mobiliários",
        "ementa": meta.get("ementa", ""),
        "revogada": bool(meta.get("revogada")),
        "url": url_pagina,
        "url_pdf": meta.get("url_pdf", ""),
        "url_consolidada": meta.get("url_consolidada", ""),
        "texto_extraido_de": origem if corpo_md else "",
    }
    partes = [f"# {titulo}", ""]
    if fm["ementa"]:
        partes += [f"> **Ementa:** {fm['ementa']}", ""]
    if fm["revogada"]:
        partes += ["> **Situação:** revogada", ""]
    if fm["url_consolidada"]:
        partes += [f"> **Texto consolidado:** {fm['url_consolidada']}", ""]
    partes.append(corpo_md or f"_Texto não disponível na fonte. PDF: {fm['url_pdf'] or 'não encontrado'}_")
    ano = (data or "sem-data")[:4]
    caminho = f"{tipo}/{ano}/{tipo}-cvm-{int(numero):03d}.md"
    return caminho, frontmatter(padronizar(fm)) + "\n".join(partes).rstrip() + "\n"
