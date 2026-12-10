"""Extração de texto quando a norma não tem versão HTML: .docx (estrutura preservada) ou PDF (pdftotext)."""
import io
import re
import shutil
import subprocess
import tempfile
import zipfile
from xml.etree import ElementTree as ET

from .markdown import CONTROLE

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def _runs(p):
    partes = []
    for r in p.iter(W + "r"):
        t = "".join(x.text or "" for x in r.iter(W + "t"))
        if not t:
            continue
        rpr = r.find(W + "rPr")
        negrito = rpr is not None and rpr.find(W + "b") is not None and rpr.find(W + "b").get(W + "val") not in ("0", "false")
        partes.append(f"**{t.strip()}** " if negrito and t.strip() else t)
    texto = " ".join("".join(partes).split())
    return texto.replace("** **", " ").replace("****", "")


def docx_md(dados):
    """Converte um .docx em Markdown: parágrafos, negrito, títulos e tabelas."""
    with zipfile.ZipFile(io.BytesIO(dados)) as z:
        raiz = ET.fromstring(z.read("word/document.xml"))
    corpo = raiz.find(W + "body")
    saida = []
    for el in corpo:
        if el.tag == W + "p":
            t = _runs(el)
            if not t:
                continue
            estilo = el.find(f"{W}pPr/{W}pStyle")
            nome = (estilo.get(W + "val") if estilo is not None else "") or ""
            m = re.match(r"(?i)(heading|t[ií]tulo)\s*(\d)", nome)
            saida.append(("#" * min(6, int(m.group(2)) + 1) + " " + t.replace("**", "")) if m else t)
        elif el.tag == W + "tbl":
            linhas = []
            for tr in el.iter(W + "tr"):
                linhas.append([" ".join(_runs(p) for p in tc.iter(W + "p")).replace("|", "\\|") for tc in tr.iter(W + "tc")])
            linhas = [l for l in linhas if any(c.strip() for c in l)]
            if linhas:
                n = max(len(l) for l in linhas)
                linhas = [l + [""] * (n - len(l)) for l in linhas]
                md = ["| " + " | ".join(linhas[0]) + " |", "|" + "---|" * n] + ["| " + " | ".join(l) + " |" for l in linhas[1:]]
                saida.append("\n".join(md))
    return CONTROLE.sub("", "\n\n".join(saida))


def pdf_md(dados):
    """Texto do PDF via pdftotext (poppler), juntando as linhas de cada parágrafo."""
    if not shutil.which("pdftotext"):
        return ""
    with tempfile.NamedTemporaryFile(suffix=".pdf") as f:
        f.write(dados); f.flush()
        r = subprocess.run(["pdftotext", "-enc", "UTF-8", f.name, "-"], capture_output=True, timeout=120)
    texto = r.stdout.decode("utf-8", "replace").replace("\f", "\n\n")
    paragrafos = [" ".join(b.split()) for b in re.split(r"\n\s*\n", texto)]
    return limpar_pdf(paragrafos)


def limpar_pdf(paragrafos):
    """Tira cabeçalhos e rodapés repetidos em todas as páginas e números de página soltos."""
    from collections import Counter
    vezes = Counter(p for p in paragrafos if p)
    paginas = max(1, sum(1 for p in paragrafos if re.fullmatch(r"\d{1,4}", p or "")))
    repetidos = {p for p, n in vezes.items() if n >= 3 and n >= paginas * 0.5 and len(p) < 600}
    paragrafos = [p for p in paragrafos if p and p not in repetidos and not re.fullmatch(r"\d{1,4}", p)]
    return CONTROLE.sub("", "\n\n".join(p for p in paragrafos if p))
