from pathlib import Path
from cvm_md import cvm
from cvm_md.converter import converter_norma

F = Path(__file__).parent / "fixtures"
URL = "https://conteudo.cvm.gov.br/legislacao/resolucoes/resol250.html"


def test_ler_pagina():
    meta = cvm.ler_pagina((F / "resol250.html").read_text(), URL)
    assert meta["titulo"] == "Resolução CVM 250"
    assert meta["data"] == "2026-11-05"
    assert meta["ementa"] == "Altera a Resolução CVM nº 19, de 25 de fevereiro de 2021."
    assert meta["data_dou"] == "2026-11-09"
    assert meta["url_html"] == "https://conteudo.cvm.gov.br/legislacao/resolucoes/anexos/200/resol250.htm"
    assert meta["url_pdf"].endswith("/anexos/200/resol250.pdf")
    assert meta["url_consolidada"] == ""


def test_converter_com_html_do_word():
    meta = cvm.ler_pagina((F / "resol250.html").read_text(), URL)
    texto = cvm.decodificar((F / "resol250.htm").read_bytes())
    caminho, md = converter_norma("resolucao", 250, meta, texto, URL)
    assert caminho == "resolucao/2026/resolucao-cvm-250.md"
    assert md.startswith('---\nid: "cvm:resolucao:250"\nfonte: "cvm"\ncategoria: "norma"\ntipo: "Resolução CVM"')
    assert 'data: "2026-11-05"' in md and 'situacao: "vigente"' in md
    assert 'data_assinatura: "2026-11-05"' in md
    assert 'data_publicacao_dou: "2026-11-09"' in md
    assert "**RESOLUÇÃO CVM Nº 250, DE 5 DE NOVEMBRO DE 2026**" in md
    assert "**Art. 1º** Fica alterado..." in md
    assert "lixo" not in md and "MsoNormal" not in md


def test_url_pagina():
    assert cvm.url_pagina("resolucao", 7) == "https://conteudo.cvm.gov.br/legislacao/resolucoes/resol007.html"
    assert cvm.url_pagina("deliberacao", 476) == "https://conteudo.cvm.gov.br/legislacao/deliberacoes/deli0400/deli476.html"


def test_datas():
    assert cvm.data_extenso("RESOLUÇÃO CVM Nº 1, DE 1º DE JANEIRO DE 2021") == "2021-01-01"
    assert cvm.data_java("Thu Nov 05 18:00:00 BRST 2026") == "2026-11-05"


def test_docx_md():
    import io, zipfile
    from cvm_md.extrair import docx_md
    w = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
    xml = (f'<w:document {w}><w:body>'
           '<w:p><w:r><w:rPr><w:b/></w:rPr><w:t>Art. 1º</w:t></w:r><w:r><w:t xml:space="preserve"> Fica aprovado.</w:t></w:r></w:p>'
           '<w:tbl><w:tr><w:tc><w:p><w:r><w:t>A</w:t></w:r></w:p></w:tc><w:tc><w:p><w:r><w:t>B</w:t></w:r></w:p></w:tc></w:tr>'
           '<w:tr><w:tc><w:p><w:r><w:t>1</w:t></w:r></w:p></w:tc><w:tc><w:p><w:r><w:t>2</w:t></w:r></w:p></w:tc></w:tr></w:tbl>'
           '</w:body></w:document>')
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("word/document.xml", xml)
    md = docx_md(buf.getvalue())
    assert "**Art. 1º** Fica aprovado." in md
    assert "| A | B |\n|---|---|\n| 1 | 2 |" in md


def test_pagina_antiga_com_br():
    html = ('<article class="contentTextoGeral"><h2>Resolução CVM 1</h2><section><p><b>Thu Aug 06 10:00:00 BRT 2020</b></p>'
            '<p>Estabelece a nomenclatura de atos.<br />\n<br />\n(Publicada no DOU de 07.08.2020)</p>'
            '<div class="contentVejaMais"></div></section></article>')
    meta = cvm.ler_pagina(html, URL)
    assert meta["ementa"] == "Estabelece a nomenclatura de atos."
    assert meta["data_dou"] == "2020-08-07"


def test_arquivos_na_caixa_veja_mais():
    html = ('<article class="contentTextoGeral"><h2>Resolução CVM 1</h2><p><b>Thu Aug 06 10:00:00 BRT 2020</b></p>'
            '<p>Ementa.</p><div class="contentVejaMais"><table><tr><td>'
            '<a href="/export/sites/cvm/legislacao/resolucoes/anexos/001/resol001.pdf">Resolução CVM 1</a></td>'
            '<td><a href="/export/sites/cvm/legislacao/resolucoes/anexos/001/resol001.doc">[DOC]</a></td></tr></table></div></article>')
    meta = cvm.ler_pagina(html, "https://conteudo.cvm.gov.br/legislacao/resolucoes/resol001.html")
    assert meta["url_pdf"].endswith("/anexos/001/resol001.pdf")
    assert meta["url_doc"].endswith("/anexos/001/resol001.doc")
    assert meta["ementa"] == "Ementa."


def test_limpar_pdf():
    from cvm_md.extrair import limpar_pdf
    cab = "COMISSÃO DE VALORES MOBILIÁRIOS Rua Sete de Setembro, 111"
    pars = [cab, "Art. 1º Texto.", "1", cab, "Art. 2º Mais texto.", "2", cab, "Art. 3º Fim.", "3"]
    assert limpar_pdf(pars) == "Art. 1º Texto.\n\nArt. 2º Mais texto.\n\nArt. 3º Fim."


def test_revogada_e_dou_com_ano_curto():
    html = ('<article class="contentTextoGeral"><h2>Instrução CVM 610 (Revogada)</h2><p><b>Mon Aug 05 00:00:00 BRT 2019</b></p>'
            '<p>Altera a Instrução 497. (Publicada no DOU de 6.8.19)</p></article>')
    meta = cvm.ler_pagina(html, "https://conteudo.cvm.gov.br/legislacao/instrucoes/inst610.html")
    assert meta["titulo"] == "Instrução CVM 610" and meta["revogada"] is True
    assert meta["data_dou"] == "2019-08-06"
    assert meta["ementa"] == "Altera a Instrução 497."
    _, md = converter_norma("instrucao", 610, meta, "", "u", "texto", "pdf")
    assert "revogada: true" in md and "> **Situação:** revogada" in md
    meta2 = cvm.ler_pagina(html.replace("de 6.8.19", "02.05.2019").replace(" (Revogada)", ""), "u/inst610.html")
    assert meta2["data_dou"] == "2019-05-02" and meta2["revogada"] is False


def test_normalizar_formato_antigo(tmp_path):
    from cvm_md.__main__ import main
    antigo = (
        '---\nid: "deliberacao-cvm-172"\ntipo: "Deliberação CVM"\nnumero: "172"\ntitulo: "Deliberação CVM 172"\n'
        'data_assinatura: "1994-12-07"\norgao: "Comissão de Valores Mobiliários"\nementa: "Dispõe sobre x"\n'
        'revogada: true\nurl: "https://x"\ntexto_extraido_de: "pdf"\nfonte: "Comissão de Valores Mobiliários - Legislação"\n---\n# D\n'
    )
    arq = tmp_path / "deliberacao" / "1994" / "deliberacao-cvm-172.md"
    arq.parent.mkdir(parents=True)
    arq.write_text(antigo, encoding="utf-8")
    assert main(["normalizar", "--saida", str(tmp_path)]) == 0
    novo = arq.read_text(encoding="utf-8")
    assert novo.startswith('---\nid: "cvm:deliberacao:172"\nfonte: "cvm"\ncategoria: "norma"')
    assert 'data: "1994-12-07"' in novo and 'situacao: "revogada"' in novo and 'texto_extraido_de: "pdf"' in novo
    assert novo.endswith("---\n# D\n")
    main(["normalizar", "--saida", str(tmp_path)])
    assert arq.read_text(encoding="utf-8") == novo
