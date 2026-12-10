"""Acesso às normas da CVM no portal de legislação (https://conteudo.cvm.gov.br/legislacao/).

Cada norma tem uma página própria, numerada em sequência (ex.: /legislacao/resolucoes/resol250.html),
com título, data, ementa, data de publicação no DOU e links para o texto em HTML, PDF e DOC.
O texto em HTML (exportado do Word) é o que convertemos; sem ele, a norma fica só com os metadados.
"""
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from html import unescape

BASE = "https://conteudo.cvm.gov.br"
CABECALHOS = {"User-Agent": "cvm.md/0.1", "Accept": "*/*"}

# tipo -> (caminho da página, prefixo do arquivo, dígitos no número)
TIPOS = {
    "resolucao": ("/legislacao/resolucoes/resol{n:03d}.html", "Resolução CVM"),
    "instrucao": ("/legislacao/instrucoes/inst{n:03d}.html", "Instrução CVM"),
    "deliberacao": ("/legislacao/deliberacoes/deli{c:04d}/deli{n:03d}.html", "Deliberação CVM"),
}

MESES = {m: i + 1 for i, m in enumerate(
    ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto",
     "setembro", "outubro", "novembro", "dezembro"])}
MESES_EN = {m: i + 1 for i, m in enumerate(
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])}


def get(url, tentativas=3, timeout=30):
    """Devolve (status, bytes). 404 devolve (404, b'')."""
    erro = None
    for i in range(tentativas):
        try:
            req = urllib.request.Request(url, headers=CABECALHOS)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            if e.code in (404, 410):
                return 404, b""
            erro = e
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            erro = e
        print(f"  tentativa {i + 1} falhou em {url}: {erro}", flush=True)
        time.sleep(2 ** i * 2)
    raise RuntimeError(f"falha ao acessar {url}: {erro}")


def decodificar(dados):
    """Decodifica HTML respeitando o charset declarado (os .htm do Word costumam vir em windows-1252)."""
    m = re.search(rb'charset\s*=\s*["\']?([A-Za-z0-9_-]+)', dados[:4000])
    for cs in ([m.group(1).decode()] if m else []) + ["utf-8", "windows-1252"]:
        try:
            return dados.decode(cs)
        except (LookupError, UnicodeDecodeError):
            continue
    return dados.decode("utf-8", "replace")


def url_pagina(tipo, n):
    caminho = TIPOS[tipo][0].format(n=n, c=(n // 100) * 100)
    return BASE + caminho


def _texto(html):
    t = " ".join(unescape(re.sub(r"<[^>]+>", " ", html)).replace("\xa0", " ").split())
    return re.sub(r"\s+([,.;:)])", r"\1", t)


def data_extenso(s):
    """'DE 5 DE NOVEMBRO DE 2026' -> '2026-11-05'."""
    m = re.search(r"(\d{1,2})º?\s+DE\s+([A-Za-zçÇ]+)\s+DE\s+(\d{4})", s or "", re.I)
    if m and m.group(2).lower() in MESES:
        return f"{m.group(3)}-{MESES[m.group(2).lower()]:02d}-{int(m.group(1)):02d}"
    return ""


def data_java(s):
    """'Thu Nov 05 18:00:00 BRST 2026' -> '2026-11-05'."""
    m = re.search(r"\w{3} (\w{3}) (\d{2}) [\d:]+ \w+ (\d{4})", s or "")
    if m and m.group(1) in MESES_EN:
        return f"{m.group(3)}-{MESES_EN[m.group(1)]:02d}-{m.group(2)}"
    return ""


def ler_pagina(html, url):
    """Extrai os metadados e os links de texto da página da norma."""
    m = re.search(r'<article class="contentTextoGeral">(.*?)</article>', html, re.S)
    artigo = m.group(1) if m else html
    # Metadados ficam antes da caixa "veja mais"; os arquivos (PDF, DOC) podem estar nela.
    corpo = artigo.split('<div class="contentVejaMais', 1)[0]
    radical = url.rsplit("/", 1)[-1].split(".")[0].lower()  # ex.: resol001
    titulo = _texto((re.search(r"<h2>(.*?)</h2>", corpo, re.S) or [None, ""])[1])
    data = data_java(_texto((re.search(r"<p>\s*<b>(.*?)</b>", corpo, re.S) or [None, ""])[1]))
    antes_hr = corpo.split("<hr", 1)[0]
    paragrafos = [_texto(x) for p in re.findall(r"<p>(.*?)</p>", antes_hr, re.S)
                  for x in re.split(r"<br\s*/?>", p)]
    paragrafos = [p for p in paragrafos if p and not data_java(p)]
    dou = ""
    ementa = []
    for p in paragrafos:
        md = re.search(r"\(?\s*Publicad[ao] no DOU(?: de)? (\d{1,2})\.(\d{1,2})\.(\d{4}|\d{2})\b\s*\)?", p, re.I)
        if md:
            ano = md.group(3)
            if len(ano) == 2:
                ano = ("19" if int(ano) >= 70 else "20") + ano
            dou = dou or f"{ano}-{int(md.group(2)):02d}-{int(md.group(1)):02d}"
            p = (p[:md.start()] + p[md.end():]).strip()
        if p:
            ementa.append(p)
    links = [urllib.parse.urljoin(url, unescape(h)) for h in re.findall(r'href="([^"]+)"', artigo)]
    def achar(ext, consolidado=False):
        for l in links:
            nome = l.rsplit("/", 1)[-1].lower()
            if (nome.endswith(ext) and ("consolid" in nome) == consolidado and "/anexos/" in l
                    and nome.startswith(radical)):
                return l
        return ""
    revogada = bool(re.search(r"\(\s*revogad[ao]\s*\)", titulo, re.I))
    titulo = re.sub(r"\s*\(\s*revogad[ao]\s*\)", "", titulo, flags=re.I).strip()
    return {
        "titulo": titulo,
        "revogada": revogada,
        "data": data,
        "ementa": " ".join(ementa),
        "data_dou": dou,
        "url_html": achar(".htm"),
        "url_pdf": achar(".pdf"),
        "url_doc": achar(".docx") or achar(".doc"),
        "url_consolidada": achar(".htm", True) or achar(".docx", True) or achar(".pdf", True),
    }
