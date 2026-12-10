"""Conversão do HTML das normas para Markdown e utilidades de frontmatter (mesmo padrão do dou.md)."""
import re
import unicodedata
from html.parser import HTMLParser


class HtmlParaMd(HTMLParser):
    """Conversor mínimo de HTML para Markdown: parágrafos, títulos, negrito, itálico, listas, links e tabelas."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.buf = [], []
        self.tabela = self.linha = self.cel = None
        self.pref, self.href, self.ignorar = "", None, 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("script", "style"):
            self.ignorar += 1
        elif tag == "table":
            self._flush(); self.tabela = []
        elif tag == "tr" and self.tabela is not None:
            self.linha = []
        elif tag in ("td", "th") and self.linha is not None:
            self.cel = []
        elif tag in ("b", "strong"):
            self._w("**")
        elif tag in ("i", "em"):
            self._w("_")
        elif tag == "br":
            self._w(" ")
        elif tag == "a" and a.get("href"):
            self.href = a["href"]; self._w("[")
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self._flush(); self.pref = "#" * min(6, int(tag[1]) + 1) + " "
        elif tag == "li":
            self._flush(); self.pref = "- "
        elif tag in ("p", "div", "blockquote"):
            self._flush()

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.ignorar = max(0, self.ignorar - 1)
        elif tag in ("td", "th") and self.cel is not None:
            self.linha.append(" ".join("".join(self.cel).split()).replace("|", "\\|")); self.cel = None
        elif tag == "tr" and self.linha is not None:
            self.tabela.append(self.linha); self.linha = None
        elif tag == "table" and self.tabela is not None:
            self.out.append(self._tab(self.tabela)); self.tabela = None
        elif tag in ("b", "strong"):
            self._w("**")
        elif tag in ("i", "em"):
            self._w("_")
        elif tag == "a" and self.href:
            self._w(f"]({self.href})"); self.href = None
        elif tag in ("p", "div", "li", "blockquote", "h1", "h2", "h3", "h4", "h5", "h6"):
            self._flush()

    def handle_data(self, d):
        if not self.ignorar:
            self._w(d)

    def _w(self, s):
        (self.cel if self.cel is not None else self.buf).append(s)

    def _flush(self):
        t = " ".join("".join(self.buf).split())
        t = t.replace("** **", " ").replace("****", "").replace("__", "")
        if t.strip("*_[]() "):
            self.out.append(self.pref + t)
        self.buf, self.pref = [], ""

    @staticmethod
    def _tab(rows):
        rows = [r for r in rows if any(c.strip() for c in r)]
        if not rows:
            return ""
        n = max(len(r) for r in rows)
        rows = [r + [""] * (n - len(r)) for r in rows]
        md = ["| " + " | ".join(rows[0]) + " |", "|" + "---|" * n]
        md += ["| " + " | ".join(r) + " |" for r in rows[1:]]
        return "\n".join(md)

    def resultado(self):
        self._flush()
        return "\n\n".join(x for x in self.out if x)


CONTROLE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f\u200b\ufeff]")


def html_md(html):
    p = HtmlParaMd(); p.feed(html or ""); p.close()
    return CONTROLE.sub("", p.resultado())


def slug(s, n=60):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:n].strip("-") or "norma"


def yaml_str(v):
    v = str(v if v is not None else "").replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ")
    return f'"{v}"'


def frontmatter(meta):
    linhas = ["---"]
    for k, v in meta.items():
        if v in (None, "", []):
            continue
        if isinstance(v, bool):
            linhas.append(f"{k}: {'true' if v else 'false'}")
        else:
            linhas.append(f"{k}: {yaml_str(v)}")
    return "\n".join(linhas + ["---", ""])
