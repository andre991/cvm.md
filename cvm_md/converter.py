"""Converte uma norma da CVM (metadados da página + HTML do texto) em Markdown."""
import re
from .cvm import TIPOS, data_extenso
from .markdown import frontmatter, html_md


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
        "id": f"{tipo}-cvm-{numero}",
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
        "fonte": "Comissão de Valores Mobiliários - Legislação",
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
    return caminho, frontmatter(fm) + "\n".join(partes).rstrip() + "\n"
