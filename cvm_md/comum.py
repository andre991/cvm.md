"""Formato comum do frontmatter, igual em todas as fontes (dou.md, bcb.md, cvm.md e as próximas).

Primeiro vêm os campos comuns, sempre na mesma ordem; depois os campos próprios da categoria.
"""
import re

COMUNS = ["id", "fonte", "categoria", "tipo", "numero", "titulo", "data", "orgao",
          "resumo", "situacao", "url", "atualizado_em", "fonte_nome"]

RE_LINHA = re.compile(r'^([A-Za-z_][A-Za-z0-9_]*): (.*)$')


def _valor(v):
    v = v.strip()
    if v in ("true", "false"):
        return v == "true"
    if len(v) >= 2 and v[0] == v[-1] == '"':
        return v[1:-1].replace('\\"', '"').replace("\\\\", "\\")
    return v


def ler_frontmatter(texto):
    """Devolve (meta, corpo) de um .md com frontmatter no formato que estes repositórios gravam."""
    if not texto.startswith("---\n"):
        return {}, texto
    fim = texto.find("\n---\n", 4)
    if fim < 0:
        return {}, texto
    meta = {}
    for linha in texto[4:fim].splitlines():
        m = RE_LINHA.match(linha)
        if m:
            meta[m.group(1)] = _valor(m.group(2))
    return meta, texto[fim + 5:]


def ordenar(comuns, proprios):
    """Junta os campos comuns (na ordem de COMUNS) e os próprios da categoria."""
    saida = {k: comuns.get(k, "") for k in COMUNS}
    for k, v in proprios.items():
        if k not in saida:
            saida[k] = v
    return saida
