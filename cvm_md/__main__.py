"""Linha de comando: python -m cvm_md coletar --tipo resolucao --de 1 --ate 260"""
import argparse
import sys
import time
from pathlib import Path

from . import cvm
from .comum import ler_frontmatter
from .converter import converter_norma, padronizar
from .extrair import docx_md, pdf_md


def coletar(args):
    saida = Path(args.saida)
    ok = sem_texto = faltando = erros = 0
    vazios_seguidos = 0
    for n in range(args.de, args.ate + 1):
        url = cvm.url_pagina(args.tipo, n)
        t0 = time.time()
        try:
            st, dados = cvm.get(url)
            if st == 404 or not dados:
                print(f"{args.tipo} {n}: sem página ({time.time() - t0:.1f}s)", flush=True)
                faltando += 1; vazios_seguidos += 1
                if args.parar_apos and vazios_seguidos >= args.parar_apos:
                    print(f"{args.parar_apos} números seguidos sem página; parando em {n}")
                    break
                continue
            vazios_seguidos = 0
            meta = cvm.ler_pagina(cvm.decodificar(dados), url)
            texto, texto_md, origem = "", "", ""
            if meta["url_html"]:
                st2, d2 = cvm.get(meta["url_html"])
                texto = cvm.decodificar(d2) if st2 == 200 else ""
                origem = "html"
            if not texto and meta["url_doc"].endswith(".docx"):
                st2, d2 = cvm.get(meta["url_doc"])
                try:
                    texto_md, origem = (docx_md(d2), "docx") if st2 == 200 else ("", "")
                except Exception as e:
                    print(f"  docx ilegível em {n}: {e}", flush=True)
            if not texto and not texto_md and meta["url_pdf"]:
                st2, d2 = cvm.get(meta["url_pdf"])
                texto_md, origem = (pdf_md(d2), "pdf") if st2 == 200 else ("", "")
            if not texto and not texto_md:
                sem_texto += 1
            caminho, md = converter_norma(args.tipo, n, meta, texto, url, texto_md, origem)
            destino = saida / caminho
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_text(md, encoding="utf-8")
            ok += 1
            print(f"{args.tipo} {n}: ok ({time.time() - t0:.1f}s, texto: {origem if (texto or texto_md) else 'nenhum'})", flush=True)
        except Exception as e:
            erros += 1
            print(f"ERRO {args.tipo} {n}: {e}", file=sys.stderr)
        time.sleep(args.pausa)
    print(f"convertidas: {ok} (sem texto: {sem_texto}), números sem página: {faltando}, erros: {erros}")
    return 1 if ok == 0 else 0


def normalizar(args):
    """Reescreve o frontmatter dos arquivos já gravados no formato comum, sem baixar nada."""
    from .markdown import frontmatter
    mudados = total = 0
    for arq in sorted(Path(args.saida).rglob("*.md")):
        texto = arq.read_text(encoding="utf-8")
        meta, corpo = ler_frontmatter(texto)
        if not meta:
            continue
        total += 1
        novo = frontmatter(padronizar(meta)) + corpo
        if novo != texto:
            arq.write_text(novo, encoding="utf-8")
            mudados += 1
    print(f"{total} arquivos, {mudados} atualizados")
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(prog="cvm_md")
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("coletar", help="baixa e converte normas de um tipo, por faixa de números")
    c.add_argument("--tipo", choices=sorted(cvm.TIPOS), default="resolucao")
    c.add_argument("--de", type=int, default=1); c.add_argument("--ate", type=int, default=999)
    c.add_argument("--saida", default="dados"); c.add_argument("--pausa", type=float, default=0.3)
    c.add_argument("--parar-apos", type=int, default=10, help="para depois de N números seguidos sem página (0 = nunca)")
    n = sub.add_parser("normalizar", help="leva o frontmatter dos arquivos existentes ao formato comum")
    n.add_argument("--saida", default="dados")
    a = p.parse_args(argv)
    return {"coletar": coletar, "normalizar": normalizar}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
